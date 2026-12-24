"""Daily email: the next 5 deadlines to work on, plus everything else closing within 30 days.
Run by .github/workflows/reminder.yml. Env: GMAIL_USER, GMAIL_APP_PASSWORD, REMINDER_TO, DASHBOARD_URL (optional).
`python -m backend.remind --dry-run` prints the email instead of sending it."""
import os
import re
import smtplib
import sys
from datetime import date
from email.message import EmailMessage
from html import escape

from backend.core import load, next_up, days_left, lang_hint, slow_docs, status

TYPE = {"erasmus": "Master's (Erasmus Mundus)", "masters": "Master's", "research": "Research / PhD",
        "internship": "Summer internship / school", "other": "Other funding"}
SOON_DAYS = 30
MAX_SOON = 15
# badge colours: (text, background)
RED, AMBER, GREEN, GREY = ("#9b2c1a", "#fbe4dc"), ("#7a4f00", "#fbefd2"), ("#1f5c45", "#dcf0e6"), ("#55504a", "#ecebe7")


def when(d):
    return "today" if d == 0 else "tomorrow" if d == 1 else f"in {d} days"


def short(text, n=48):
    return text if len(text) <= n else text[:n].rsplit(" ", 1)[0] + "…"


def docs_line(s):
    """One line: the documents that take longest to arrange, without the long explanations."""
    docs = []
    for d in slow_docs(s):
        d = re.sub(r"\s*\(.*?\)", "", d).strip(" .;")
        if d and d not in docs:
            docs.append(d)
    return ", ".join(docs[:4])


def score(v, test=""):
    """First real score in the text; CEFR levels like 'B2' are not scores. New-scale TOEFL (1-6) gets '/6'."""
    m = re.search(r"(?<![A-Za-z\d.])\d+(\.\d+)?", str(v or ""))
    if not m:
        return None
    return m.group() + "/6" if test == "toefl" and float(m.group()) <= 6 else m.group()


def english(s):
    """(text, colour): minimum scores + when the proof is due. Red = a test score is needed by the deadline."""
    L = s.get("language") or {}
    if L.get("taught_in") or L.get("required") == "no":
        return lang_hint(s), GREEN
    scores = [f"{k} {score(L.get(f), f)}" for k, f in (("IELTS", "ielts"), ("TOEFL", "toefl"), ("Duolingo", "duolingo"))
              if score(L.get(f), f)]
    hint = lang_hint(s)
    if scores:  # the scores already name the tests; keep only the timing / MOI part of the hint
        hint = re.sub(r"Duolingo [\d.]+(, )?", "", hint).strip(", ")
        hint = "timing not stated" if not hint or hint.endswith(" required") else hint
    text = " · ".join(scores + [hint])
    if L.get("moi_accepted") is True:
        return text, GREEN
    if L.get("when") == "after_selection":
        return text, AMBER
    # red only when the official page says the score is due with the application
    return text, RED if L.get("when") == "at_application" and L.get("required") in ("yes", "waivable") else GREY


def fee(s):
    f = s.get("application_fee") or {}
    if f.get("required") is False:
        return "Free to apply", GREEN
    if f.get("required"):
        amount = re.split(r"[;(]", f.get("amount") or "")[0].strip()
        return f"Application fee: {amount or 'yes (amount not stated)'}", AMBER
    return "Application fee: not stated", GREY


def key_dates(s):
    note = (s.get("deadline_note") or "").split(". ")[0].strip(" .")
    opens = f"Opens {date.fromisoformat(s['opens']).strftime('%d %b %Y')}. " if s.get("opens") else ""
    return short(opens + note, 170) if opens or note else ""


def due(s):
    text = date.fromisoformat(s["deadline"]).strftime("%a %d %b %Y")
    p = s.get("deadline_precision")
    if p == "estimated":
        text = "~" + text + " (estimated from last year)"
    elif p == "month":
        text += " (month only)"
    return text + ("" if s.get("verified") else " [unconfirmed]")


def badge(text, colour):
    fg, bg = colour
    return (f'<span style="display:inline-block;margin:4px 4px 0 0;padding:2px 8px;border-radius:10px;'
            f'font-size:12px;color:{fg};background:{bg}">{escape(text)}</span>')


def closing_soon(all_items, top, today):
    """Every other live deadline within SOON_DAYS days. High fit first, so the MAX_SOON cut never hides them;
    the kept items are then shown in date order."""
    ids = {s["id"] for s in top}
    live = [s for s in all_items
            if s["id"] not in ids and not s.get("same_application_as") and s.get("fit") in ("high", "medium")
            and status(s, today) in ("open", "closing", "upcoming", "estimated")
            and days_left(s, today) <= SOON_DAYS]
    live.sort(key=lambda s: (s["fit"] != "high", s["deadline"]))
    return sorted(live[:MAX_SOON], key=lambda s: s["deadline"]) + live[MAX_SOON:]


def short_due(s):
    text = ("~" if s.get("deadline_precision") == "estimated" else "") + date.fromisoformat(s["deadline"]).strftime("%d %b")
    return text + ("" if s.get("verified") else " [unconfirmed]")


def build(items, url, today=None, soon=()):
    today = today or date.today()
    if items:
        first = items[0]
        more = f" + {len(items) - 1} more" if len(items) > 1 else ""
        subject = f"Next deadline: {short(first['name'], 60)} ({when(days_left(first, today))}){more}"
    else:
        subject = "No upcoming scholarship deadlines"
    lines, rows, prep_txt, prep_html = [], [], [], []
    for i, s in enumerate(items, 1):
        d = days_left(s, today)
        kind, country = TYPE.get(s["category"], ""), s.get("country", "")
        (eng, eng_c), (fee_t, fee_c), kd = english(s), fee(s), key_dates(s)
        lines.append(f"{i}. {s['name']}\n   {kind} · {country}\n   Deadline: {due(s)}, {when(d)}\n"
                     + (f"   Key dates: {kd}\n" if kd else "")
                     + f"   {fee_t}\n   English: {eng}\n   {s['official_url']}")
        color = "#b4432b" if d <= 7 else "#a66b00" if d <= 30 else "#2f5d50"
        rows.append(
            '<tr><td style="padding:12px 0;border-bottom:1px solid #e7e2d8">'
            f'<div style="font-size:12px;color:#6b6557;text-transform:uppercase;letter-spacing:.04em">'
            f'{escape(kind)} &middot; {escape(country)}</div>'
            f'<a href="{escape(s["official_url"])}" style="font-size:16px;color:#1d2a3a;font-weight:600;text-decoration:none">'
            f'{escape(s["name"])}</a>'
            f'<div style="font-size:13px;color:#1d2a3a;margin-top:3px"><b>Deadline:</b> {escape(due(s))}</div>'
            + (f'<div style="font-size:12px;color:#4a463e;margin-top:2px">{escape(kd)}</div>' if kd else "")
            + f'<div>{badge(fee_t, fee_c)}{badge("English: " + eng, eng_c)}</div></td>'
            '<td style="padding:12px 0 12px 16px;border-bottom:1px solid #e7e2d8;text-align:right;white-space:nowrap;vertical-align:top">'
            f'<div style="font-size:20px;font-weight:700;color:{color}">{d}d</div></td></tr>')
        if docs_line(s):
            prep_txt.append(f"- {short(s['name'], 72)}: {docs_line(s)}")
            prep_html.append(f'<li style="margin:4px 0"><b>{escape(short(s["name"], 72))}</b>: {escape(docs_line(s))}</li>')

    soon = list(soon)
    soon_txt = [f"- {short_due(s)} · {short(s['name'], 60)} ({s.get('country', '')})"
                f" · {fee(s)[0]} · English: {english(s)[0]}" for s in soon[:MAX_SOON]]
    soon_html = [f'<li style="margin:6px 0"><b>{escape(short_due(s))}</b> &middot; '
                 f'<a href="{escape(s["official_url"])}" style="color:#1d2a3a">{escape(short(s["name"], 60))}</a> '
                 f'<span style="color:#6b6557">({escape(s.get("country", ""))})</span><br>'
                 f'{badge(fee(s)[0], fee(s)[1])}{badge("English: " + english(s)[0], english(s)[1])}</li>' for s in soon[:MAX_SOON]]
    extra = len(soon) - MAX_SOON
    if extra > 0:
        soon_txt.append(f"- … and {extra} more on the dashboard")
        soon_html.append(f'<li style="margin:6px 0;color:#6b6557">… and {extra} more on the dashboard</li>')

    text = ("Good morning! Here is what to work on next:\n\n" + "\n\n".join(lines)
            + (f"\n\nAlso closing in the next {SOON_DAYS} days:\n" + "\n".join(soon_txt) if soon_txt else "")
            + ("\n\nStart these documents early (they take the longest):\n" + "\n".join(prep_txt) if prep_txt else "")
            + (f"\n\nDashboard: {url}\n" if url else "\n"))
    soon_block = (f'<p style="font-size:14px;font-weight:600;margin:22px 0 6px">Also closing in the next {SOON_DAYS} days</p>'
                  f'<ul style="font-size:13px;padding-left:18px;margin:0">{"".join(soon_html)}</ul>') if soon_html else ""
    prep_block = ('<p style="font-size:14px;font-weight:600;margin:22px 0 6px">Start these documents early</p>'
                  f'<ul style="font-size:13px;color:#4a463e;padding-left:18px;margin:0">{"".join(prep_html)}</ul>') if prep_html else ""
    link = f'<a href="{escape(url)}" style="color:#2f5d50">Open the dashboard</a> for eligibility and the full checklist. ' if url else ""
    legend = ('Badges: <span style="color:#9b2c1a">red</span> = test score needed by the deadline, '
              '<span style="color:#7a4f00">amber</span> = fee to pay or test can follow the offer, '
              '<span style="color:#1f5c45">green</span> = free / no test / English-medium letter accepted, grey = not stated on the official page. ')
    html = ('<div style="font-family:Georgia,serif;max-width:600px;margin:auto;color:#1d2a3a">'
            '<p style="font-size:15px">Good morning! Here is what to work on next:</p>'
            f'<table style="width:100%;border-collapse:collapse;font-family:Arial,sans-serif">{"".join(rows)}</table>'
            f'<div style="font-family:Arial,sans-serif">{soon_block}{prep_block}</div>'
            f'<p style="font-family:Arial,sans-serif;font-size:12px;color:#6b6557;margin-top:20px">{legend}{link}'
            'Dates come from official sites; ones marked [unconfirmed] or ~ could not be confirmed there yet. '
            'Always check the official page before you submit.</p></div>')
    return subject, text, html


def main():
    url = os.environ.get("DASHBOARD_URL", "")
    items = load()
    top = next_up(items)
    subject, text, html = build(top, url, soon=closing_soon(items, top, date.today()))
    if "--dry-run" in sys.argv:
        print(subject + "\n\n" + text)
        return
    user, pwd, to = os.environ["GMAIL_USER"], os.environ["GMAIL_APP_PASSWORD"], os.environ["REMINDER_TO"]
    msg = EmailMessage()
    msg["Subject"], msg["From"], msg["To"] = subject, f"Scholarship Tracker <{user}>", to
    msg.set_content(text)
    msg.add_alternative(html, subtype="html")
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
        smtp.login(user, pwd)
        smtp.send_message(msg)
    print("sent:", subject)


if __name__ == "__main__":
    main()

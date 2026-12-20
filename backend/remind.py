"""Daily email: the next 5 deadlines to work on. Run by .github/workflows/reminder.yml.
Env: GMAIL_USER, GMAIL_APP_PASSWORD, REMINDER_TO, DASHBOARD_URL (optional).
`python -m backend.remind --dry-run` prints the email instead of sending it."""
import os
import re
import smtplib
import sys
from datetime import date
from email.message import EmailMessage
from html import escape

from backend.core import load, next_up, days_left, lang_hint, slow_docs

TYPE = {"erasmus": "Master's (Erasmus Mundus)", "masters": "Master's", "research": "Research / PhD",
        "internship": "Summer internship / school", "other": "Other funding"}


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


def build(items, url, today=None):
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
        due = date.fromisoformat(s["deadline"]).strftime("%a %d %b %Y")
        approx = {"month": " (month only)", "estimated": " (estimated from last year)"}.get(s.get("deadline_precision"), "")
        if s.get("deadline_precision") == "estimated":
            due = "~" + due
        if not s.get("verified"):
            approx += " [unconfirmed]"
        kind, country = TYPE.get(s["category"], ""), s.get("country", "")
        lines.append(f"{i}. {s['name']}\n   {kind} · {country}\n   Deadline: {due}{approx}, {when(d)}\n"
                     f"   English: {lang_hint(s)}\n   {s['official_url']}")
        color = "#b4432b" if d <= 7 else "#a66b00" if d <= 30 else "#2f5d50"
        rows.append(
            '<tr><td style="padding:12px 0;border-bottom:1px solid #e7e2d8">'
            f'<div style="font-size:12px;color:#6b6557;text-transform:uppercase;letter-spacing:.04em">'
            f'{escape(kind)} &middot; {escape(country)}</div>'
            f'<a href="{escape(s["official_url"])}" style="font-size:16px;color:#1d2a3a;font-weight:600;text-decoration:none">'
            f'{escape(s["name"])}</a>'
            f'<div style="font-size:13px;color:#4a463e;margin-top:3px">Deadline: {due}{approx}</div>'
            f'<div style="font-size:12px;color:#6b6557;margin-top:2px">English: {escape(lang_hint(s))}</div></td>'
            '<td style="padding:12px 0 12px 16px;border-bottom:1px solid #e7e2d8;text-align:right;white-space:nowrap;vertical-align:top">'
            f'<div style="font-size:20px;font-weight:700;color:{color}">{d}d</div></td></tr>')
        if docs_line(s):
            prep_txt.append(f"- {short(s['name'], 72)}: {docs_line(s)}")
            prep_html.append(f'<li style="margin:4px 0"><b>{escape(short(s["name"], 72))}</b>: {escape(docs_line(s))}</li>')
    prep = ("\n\nStart these documents early (they take the longest):\n" + "\n".join(prep_txt)) if prep_txt else ""
    text = ("Good morning! Here is what to work on next:\n\n" + "\n\n".join(lines) + prep
            + (f"\n\nDashboard: {url}\n" if url else "\n"))
    prep_block = ('<p style="font-size:14px;font-weight:600;margin:22px 0 6px">Start these documents early</p>'
                  f'<ul style="font-size:13px;color:#4a463e;padding-left:18px;margin:0">{"".join(prep_html)}</ul>') if prep_html else ""
    link = f'<a href="{escape(url)}" style="color:#2f5d50">Open the dashboard</a> for eligibility and the full checklist. ' if url else ""
    html = ('<div style="font-family:Georgia,serif;max-width:600px;margin:auto;color:#1d2a3a">'
            '<p style="font-size:15px">Good morning! Here is what to work on next:</p>'
            f'<table style="width:100%;border-collapse:collapse;font-family:Arial,sans-serif">{"".join(rows)}</table>'
            f'<div style="font-family:Arial,sans-serif">{prep_block}</div>'
            f'<p style="font-family:Arial,sans-serif;font-size:12px;color:#6b6557;margin-top:20px">{link}'
            'Dates come from official sites; ones marked [unconfirmed] or ~ could not be confirmed there yet. '
            'Always check the official page before you submit.</p></div>')
    return subject, text, html


def main():
    url = os.environ.get("DASHBOARD_URL", "")
    subject, text, html = build(next_up(load()), url)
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

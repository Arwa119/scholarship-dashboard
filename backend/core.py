"""Shared logic: load data, compute status, pick the daily 'work on these next' list.
Mirrors frontend/src/logic.js — keep the two in sync."""
import re
import json
from datetime import date
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "scholarships.json"
FIT_RANK = {"high": 0, "medium": 1, "low": 2}
NEAR_ESTIMATE_DAYS = 120  # an estimated date this close is probably this cycle's, not next year's


def load(path=DATA):
    return json.loads(Path(path).read_text(encoding="utf-8"))["scholarships"]


def days_left(s, today=None):
    if not s.get("deadline"):
        return None
    return (date.fromisoformat(s["deadline"]) - (today or date.today())).days


def status(s, today=None):
    today = today or date.today()
    d = days_left(s, today)
    if d is None:
        return "rolling" if s.get("deadline_precision") == "rolling" else "unknown"
    if d < 0:
        return "closed"
    if s.get("deadline_precision") == "estimated":
        return "estimated" if d <= NEAR_ESTIMATE_DAYS else "expected"
    if s.get("opens") and date.fromisoformat(s["opens"]) > today:
        return "upcoming"
    return "closing" if d <= 30 else "open"


def next_up(items, n=5, today=None):
    """Soonest live deadlines: high fit first, topped up with medium; one entry per application."""
    today = today or date.today()
    live = [s for s in items
            if status(s, today) in ("open", "closing", "upcoming", "estimated")
            and not s.get("same_application_as")]
    live.sort(key=lambda s: s["deadline"])
    high = [s for s in live if s.get("fit") == "high"][:n]
    rest = [s for s in live if s.get("fit") == "medium"][:n - len(high)]
    return sorted(high + rest, key=lambda s: s["deadline"])


# Language-test filters and one-line hint. Mirrors frontend/src/logic.js (LANG_FILTERS, langMatch, langHint).
LANG_FILTERS = {
    "none": "No English test needed",
    "moi": "English-medium (MOI) letter accepted",
    "duolingo": "Duolingo accepted",
    "later": "Test can follow the offer",
    "strict": "Only IELTS / TOEFL",
    "unknown": "Not stated",
}


def lang_match(s, key):
    L = s.get("language") or {}
    tests = set(L.get("tests") or [])
    return {
        "none": L.get("required") == "no" and not L.get("taught_in"),
        "moi": L.get("moi_accepted") is True,
        "duolingo": "Duolingo" in tests,
        "later": L.get("when") == "after_selection",
        "strict": L.get("required") == "yes" and bool(tests) and tests <= {"IELTS", "TOEFL"}
                  and L.get("moi_accepted") is not True,
        "unknown": not L or L.get("required") in (None, "unknown"),
    }.get(key, True)


def lang_hint(s):
    L = s.get("language") or {}
    tests = L.get("tests") or []
    if L.get("taught_in"):
        return f"Taught in {L['taught_in']}: {L['taught_in']} proof needed, no English test"
    if L.get("required") == "no":
        return "No English test required (scores optional)" if tests else "No English test needed"
    bits = []
    if L.get("moi_accepted") is True:
        bits.append("English-medium letter accepted")
    if L.get("duolingo"):
        m = re.search(r"\d+", str(L["duolingo"]))
        bits.append(f"Duolingo {m.group() if m else L['duolingo']}")
    if L.get("when") == "after_selection":
        bits.append("test can follow the offer")
    elif L.get("when") == "at_application" and L.get("moi_accepted") is not True:
        bits.append("test score needed by the deadline")
    if not bits and tests:
        named = sorted(tests, key=lambda t: not L.get(t.lower()))  # tests with a stated score first
        bits.append(" / ".join(named[:2]) + " required")
    return ", ".join(bits) or "Language rules: check the official page"


# Application-fee filter. Mirrors frontend/src/logic.js (FEE_FILTERS, feeMatch).
FEE_FILTERS = {"free": "No application fee", "paid": "Fee required", "unknown": "Fee not stated"}


def fee_match(s, key):
    f = s.get("application_fee") or {}
    return {
        "free": f.get("required") is False,
        "paid": f.get("required") is True,
        "unknown": f.get("required") is None,
    }.get(key, True)


# Documents that take weeks to arrange, most important first, for the email.
SLOW_DOCS = (
    r"referee|reference|recommendation",
    r"\bielts\b|\btoefl\b|english (test|language|proficiency)|duolingo|language certificate|\bgre\b|\bgmat\b",
    r"transcript|degree certificate|attest|\bhec\b|apostille|legali[sz]|translation",
    r"research proposal|nomination|portfolio|writing sample|medical|police",
)


def slow_docs(s):
    L = s.get("language") or {}
    # no need to rush a test when a UET English-medium letter works or the score can follow the offer
    no_test = L.get("moi_accepted") is True or L.get("when") == "after_selection" or L.get("required") == "no"
    out = []
    for i, pat in enumerate(SLOW_DOCS):
        if i == 1 and no_test:
            continue
        out += [d for d in s.get("documents") or [] if re.search(pat, d, re.I) and d not in out]
    return out

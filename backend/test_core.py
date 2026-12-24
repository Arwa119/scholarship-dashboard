"""Self-check for status/digest/email logic. Run: python -m backend.test_core"""
from datetime import date

from backend.core import status, next_up, days_left, lang_match, lang_hint, fee_match, slow_docs
from backend.remind import build

T = date(2026, 12, 19)


def mk(**k):
    return {"name": k.get("id", "x"), "official_url": "https://x", "category": "masters", "fit": "high", **k}


assert status(mk(deadline="2026-12-01", deadline_precision="exact"), T) == "closed"
assert status(mk(deadline="2027-01-10", deadline_precision="exact"), T) == "closing"
assert status(mk(deadline="2027-03-10", deadline_precision="exact"), T) == "open"
assert status(mk(deadline="2027-03-10", deadline_precision="exact", opens="2027-01-05"), T) == "upcoming"
assert status(mk(deadline="2027-02-20", deadline_precision="estimated"), T) == "estimated"
assert status(mk(deadline="2027-10-31", deadline_precision="estimated"), T) == "expected"
assert status(mk(deadline=None, deadline_precision="rolling"), T) == "rolling"
assert days_left(mk(deadline="2026-12-19"), T) == 0

items = [mk(id="late", deadline="2027-03-01", deadline_precision="exact"),
         mk(id="soon", deadline="2027-01-05", deadline_precision="exact"),
         mk(id="twin", deadline="2027-01-05", deadline_precision="exact", same_application_as="soon"),
         mk(id="med", deadline="2027-01-02", deadline_precision="exact", fit="medium"),
         mk(id="low", deadline="2027-01-01", deadline_precision="exact", fit="low"),
         mk(id="past", deadline="2026-12-01", deadline_precision="exact"),
         mk(id="est", deadline="2027-02-01", deadline_precision="estimated"),
         mk(id="far", deadline="2027-10-01", deadline_precision="estimated")]
assert [s["id"] for s in next_up(items, 5, T)] == ["med", "soon", "est", "late"]
assert [s["id"] for s in next_up(items, 2, T)] == ["soon", "est"]  # high fit wins over a sooner medium
subject, text, html = build(next_up(items, 5, T), "https://example.org", T)
assert "Next deadline: med" in subject and "+ 3 more" in subject and "https://example.org" in text
assert "Master's · " in text
assert "~" in text  # estimated date marked
strict = mk(language={"required": "yes", "when": "at_application", "tests": ["IELTS", "TOEFL"], "moi_accepted": False})
det = mk(language={"required": "yes", "when": "after_selection", "tests": ["IELTS", "Duolingo"], "duolingo": "110"})
assert lang_match(strict, "strict") and not lang_match(det, "strict") and lang_match(det, "duolingo")
assert lang_match(mk(), "unknown") and not lang_match(strict, "later")
assert lang_hint(det) == "Duolingo 110, test can follow the offer"
assert lang_hint(strict) == "test score needed by the deadline"
assert not lang_match(mk(language={"required": "no", "taught_in": "French"}), "none")
assert lang_hint(mk(language={"required": "yes", "when": "unknown", "tests": ["IELTS", "TOEFL", "PTE"]})) == "IELTS / TOEFL required"
assert lang_hint(mk(language={"required": "yes", "tests": ["Duolingo"], "duolingo": "125 (115 each)"})) == "Duolingo 125"
assert fee_match(mk(application_fee={"required": False}), "free") and fee_match(mk(), "unknown")
assert fee_match(mk(application_fee={"required": True, "waiver": "x"}), "paid")
assert slow_docs(mk(documents=["CV", "IELTS/TOEFL", "Signed agreement", "Degree certificate", "2 reference letters", "Passport"])) == ["2 reference letters", "IELTS/TOEFL", "Degree certificate"]
assert slow_docs(mk(documents=["IELTS", "Transcript"], language={"moi_accepted": True})) == ["Transcript"]
from backend.remind import docs_line
assert docs_line(mk(documents=["CV", "IELTS", "3 reference letters (academic)", "3 reference letters"])) == "3 reference letters, IELTS"
from backend.remind import english, fee, closing_soon, RED, GREEN, AMBER
e = mk(language={"required": "yes", "when": "at_application", "tests": ["IELTS", "TOEFL", "Duolingo"],
                 "ielts": "6.5 overall (6.0 each)", "toefl": "90 iBT", "duolingo": "120", "moi_accepted": False})
assert english(e) == ("IELTS 6.5 · TOEFL 90 · Duolingo 120 · test score needed by the deadline", RED)
assert english(mk(language={"required": "yes", "when": "unknown", "tests": ["IELTS"], "ielts": "7.5"}))[0] == "IELTS 7.5 · timing not stated"
assert english(mk(language={"required": "waivable", "moi_accepted": True}))[1] == GREEN
assert fee(mk(application_fee={"required": True, "amount": "CAD 125 (online); CAD 150 paper"})) == ("Application fee: CAD 125", AMBER)
assert fee(mk(application_fee={"required": False})) == ("Free to apply", GREEN)
soon = closing_soon(items, next_up(items, 2, T), T)
assert [s["id"] for s in soon] == ["med"]  # live, within 30 days, not low fit, not a twin, not already in top
from backend.remind import score, short_due, GREY
assert score("B2") is None and score("6.5 overall (6.0 each)") == "6.5" and score("4.5 new scale", "toefl") == "4.5/6" and score("90 iBT", "toefl") == "90"
assert english(mk(language={"required": "yes", "when": "unknown", "tests": ["IELTS"], "ielts": "7.5"}))[1] == GREY
assert short_due(mk(deadline="2027-01-20", deadline_precision="estimated", verified=False)) == "~20 Jan [unconfirmed]"
many = [mk(id=f"m{i}", deadline=f"2027-01-{i + 1:02d}", deadline_precision="exact", fit="medium") for i in range(20)] +        [mk(id="hi", deadline="2027-01-18", deadline_precision="exact", fit="high")]
assert "hi" in [s["id"] for s in closing_soon(many, [], T)[:15]]  # high fit is never cut off
assert lang_hint(mk(language={"required": "yes", "when": "unknown", "tests": ["IELTS", "Cambridge", "TOEFL"], "ielts": "7.5", "toefl": "110"})) == "IELTS / TOEFL required"
print("ok")

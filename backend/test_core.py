"""Self-check for status/digest/email logic. Run: python -m backend.test_core"""
from datetime import date

from backend.core import status, next_up, days_left, lang_match, lang_hint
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
print("ok")

"""Self-check for status/digest/email logic. Run: python -m backend.test_core"""
from datetime import date

from backend.core import status, next_up, days_left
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
print("ok")

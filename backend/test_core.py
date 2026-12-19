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
assert status(mk(deadline="2027-10-31", deadline_precision="estimated"), T) == "expected"
assert status(mk(deadline=None, deadline_precision="rolling"), T) == "rolling"
assert days_left(mk(deadline="2026-12-19"), T) == 0

items = [mk(id="late", deadline="2027-03-01", deadline_precision="exact"),
         mk(id="soon", deadline="2027-01-05", deadline_precision="exact"),
         mk(id="low", deadline="2027-01-01", deadline_precision="exact", fit="low"),
         mk(id="past", deadline="2026-12-01", deadline_precision="exact"),
         mk(id="est", deadline="2027-02-01", deadline_precision="estimated")]
assert [s["id"] for s in next_up(items, 5, T)] == ["soon", "late"]
subject, text, html = build(next_up(items, 5, T), "https://example.org", T)
assert "soon" in subject and "in 17 days" in subject and "https://example.org" in text
print("ok")

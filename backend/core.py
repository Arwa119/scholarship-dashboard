"""Shared logic: load data, compute status, pick the daily 'work on these next' list.
Mirrors frontend/src/logic.js — keep the two in sync."""
import json
from datetime import date
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "scholarships.json"
FIT_RANK = {"high": 0, "medium": 1, "low": 2}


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
        return "expected"  # next cycle not announced yet
    if s.get("opens") and date.fromisoformat(s["opens"]) > today:
        return "upcoming"
    return "closing" if d <= 30 else "open"


def next_up(items, n=5, today=None):
    """Deadlines still ahead with a confirmed date, ignoring low-fit ones, soonest first (fit breaks ties)."""
    today = today or date.today()
    live = [s for s in items
            if status(s, today) in ("open", "closing", "upcoming") and s.get("fit") != "low"]
    live.sort(key=lambda s: (s["deadline"], FIT_RANK.get(s.get("fit"), 3)))
    return live[:n]

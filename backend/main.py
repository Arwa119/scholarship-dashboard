"""Local API: `uvicorn backend.main:app --reload` from the project root, then open http://127.0.0.1:8000
GitHub Pages can't run Python, so the deployed site reads data/scholarships.json directly."""
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles

from backend.core import load, status, days_left, next_up

app = FastAPI(title="Scholarship Tracker API")


def enrich(s):
    return {**s, "status": status(s), "days_left": days_left(s)}


@app.get("/api/scholarships")
def scholarships(category: str | None = None, status_: str | None = None, fit: str | None = None,
                 q: str | None = None, sort: str = "deadline", order: str = "asc"):
    items = [enrich(s) for s in load()]
    if category:
        items = [s for s in items if s["category"] == category]
    if status_:
        items = [s for s in items if s["status"] == status_]
    if fit:
        items = [s for s in items if s.get("fit") == fit]
    if q:
        ql = q.lower()
        items = [s for s in items if ql in (s["name"] + s.get("provider", "") + s.get("country", "")).lower()]
    if sort not in ("deadline", "name"):
        raise HTTPException(400, "sort must be deadline or name")
    dated = sorted((s for s in items if s[sort]), key=lambda s: s[sort].lower(), reverse=(order == "desc"))
    return dated + [s for s in items if not s[sort]]  # undated always last


@app.get("/api/scholarships/{sid}")
def one(sid: str):
    for s in load():
        if s["id"] == sid:
            return enrich(s)
    raise HTTPException(404, "not found")


@app.get("/api/digest")
def digest(n: int = 5):
    return [enrich(s) for s in next_up(load(), n)]


dist = Path(__file__).resolve().parent.parent / "frontend" / "dist"
if dist.exists():
    app.mount("/", StaticFiles(directory=dist, html=True), name="site")

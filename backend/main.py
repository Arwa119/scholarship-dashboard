"""Local API: `uvicorn backend.main:app --reload` from the project root, then open http://127.0.0.1:8000
GitHub Pages can't run Python, so the deployed site reads data/scholarships.json directly."""
from pathlib import Path
from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles

from backend.core import load, status, days_left, next_up, lang_match, LANG_FILTERS, fee_match, FEE_FILTERS

app = FastAPI(title="Scholarship Tracker API")


def enrich(s):
    return {**s, "status": status(s), "days_left": days_left(s)}


@app.get("/api/scholarships")
def scholarships(category: str | None = None, status_: str | None = Query(None, alias="status"), fit: str | None = None,
                 q: str | None = None, lang: str | None = None, fee: str | None = None, sort: str = "deadline", order: str = "asc"):
    items = [enrich(s) for s in load()]
    if lang:
        if lang not in LANG_FILTERS:
            raise HTTPException(400, f"lang must be one of {', '.join(LANG_FILTERS)}")
        items = [s for s in items if lang_match(s, lang)]
    if fee:
        if fee not in FEE_FILTERS:
            raise HTTPException(400, f"fee must be one of {', '.join(FEE_FILTERS)}")
        items = [s for s in items if fee_match(s, fee)]
    if category:
        items = [s for s in items if s["category"] == category]
    if status_:
        items = [s for s in items if s["status"] == status_]
    if fit:
        items = [s for s in items if s.get("fit") == fit]
    if q:
        ql = q.lower()
        items = [s for s in items if ql in (s["name"] + s.get("provider", "") + s.get("country", "")).lower()]
    if sort not in ("deadline", "name", "fit"):
        raise HTTPException(400, "sort must be deadline, name or fit")
    rank = {"high": 0, "medium": 1, "low": 2}
    key = {"deadline": lambda s: s["deadline"] or "", "name": lambda s: s["name"].lower(),
           "fit": lambda s: rank.get(s.get("fit"), 3)}[sort]
    items.sort(key=lambda s: s["deadline"] or "9")  # fit ties stay in deadline order
    items.sort(key=key, reverse=(order == "desc"))
    if sort != "name":  # same as the UI: closed rows, then undated rows, go last
        items.sort(key=lambda s: (s["status"] == "closed") + (0 if s["deadline"] else 2))
    return items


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

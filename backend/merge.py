"""Merge the research agents' raw files into data/scholarships.json (+ a copy for the frontend).
Run from project root: python -m backend.merge"""
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
CATS = {"erasmus", "masters", "research", "other"}
PREC = {"exact", "month", "estimated", "rolling", "unknown"}
FITS = {"high", "medium", "low"}


def norm(name):
    return re.sub(r"[^a-z0-9]", "", name.lower())


def check(s, src):
    errs = []
    for k in ("id", "name", "category", "official_url"):
        if not s.get(k):
            errs.append(f"missing {k}")
    if s.get("category") not in CATS:
        errs.append(f"bad category {s.get('category')}")
    if s.get("deadline_precision") not in PREC:
        errs.append(f"bad precision {s.get('deadline_precision')}")
    if s.get("fit") not in FITS:
        errs.append(f"bad fit {s.get('fit')}")
    for k in ("deadline", "opens"):
        if s.get(k):
            try:
                date.fromisoformat(s[k])
            except ValueError:
                errs.append(f"bad {k} {s[k]}")
    if not str(s.get("official_url", "")).startswith("http"):
        errs.append("official_url not a URL")
    if errs:
        print(f"  ! {src}:{s.get('id')}: {', '.join(errs)}")
    return not errs


def main():
    out, index = [], {}  # id or normalised name -> position in out
    for f in sorted(RAW.glob("*.json")):
        rows = json.loads(f.read_text(encoding="utf-8"))
        kept = 0
        for s in rows:
            s.setdefault("documents", [])
            s.setdefault("tags", [])
            s.setdefault("source_urls", [])
            if not check(s, f.name):
                continue
            s["source_file"] = f.stem
            # one clean value per country for the filter; "UK (University of Oxford)" -> "United Kingdom"
            c = s.get("country") or "Unknown"
            s["country"] = ("Europe (multi-country)" if s["category"] == "erasmus"
                            else "Multiple countries" if c.startswith(("Multiple", "Varies", "UK, USA"))
                            else c.split(" (")[0].strip())
            pos = index.get(s["id"], index.get(norm(s["name"])))
            if pos is not None:
                # two agents covered the same programme: keep the verified copy
                if s.get("verified") and not out[pos].get("verified"):
                    out[pos] = s
                print(f"  ~ duplicate merged: {f.name}:{s['id']} (kept {out[pos]['source_file']})")
                continue
            index[s["id"]] = index[norm(s["name"])] = len(out)
            out.append(s)
            kept += 1
        print(f"{f.name}: {kept}/{len(rows)} kept")
    overrides = json.loads((ROOT / "data" / "overrides.json").read_text(encoding="utf-8"))
    by_id = {s["id"]: s for s in out}
    for sid, fields in overrides.items():
        if sid.startswith("_"):
            continue
        if sid not in by_id:
            print(f"  ! override for unknown id {sid}")
            continue
        fields = {k: v for k, v in fields.items() if k != "_why"}
        if "deadline_note_prefix" in fields:
            by_id[sid]["deadline_note"] = fields.pop("deadline_note_prefix") + by_id[sid].get("deadline_note", "")
        by_id[sid].update(fields)
    doc = {"generated": date.today().isoformat(), "count": len(out), "scholarships": out}
    text = json.dumps(doc, ensure_ascii=False, indent=1)
    (ROOT / "data" / "scholarships.json").write_text(text, encoding="utf-8")
    (ROOT / "frontend" / "public" / "scholarships.json").write_text(text, encoding="utf-8")
    print(f"total {len(out)}")


if __name__ == "__main__":
    main()

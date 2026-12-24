"""Merge the research agents' raw files into data/scholarships.json (+ a copy for the frontend).
Run from project root: python -m backend.merge"""
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
CATS = {"erasmus", "masters", "research", "internship", "other"}
LANG_REQ = {"yes", "no", "waivable", "unknown"}
LANG_WHEN = {"at_application", "after_selection", "not_required", "unknown"}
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
    L = s.get("language")
    if L is not None and (L.get("required") not in LANG_REQ or L.get("when") not in LANG_WHEN):
        errs.append(f"bad language block {L.get('required')}/{L.get('when')}")
    fee = s.get("application_fee")
    if fee is not None and fee.get("required") not in (True, False, None):
        errs.append(f"bad application_fee.required {fee.get('required')}")
    if errs:
        print(f"  ! {src}:{s.get('id')}: {', '.join(errs)}")
    return not errs


def main():
    out, index = [], {}  # id or normalised name -> position in out
    # records: every raw file except _inputs and lang_*/fee_* (per-id patches, applied below)
    for f in sorted(p for p in RAW.glob("*.json") if not p.name.startswith(("_", "lang_", "fee_"))):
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
            s["country"] = {"Turkey": "Türkiye", "Turkiye": "Türkiye"}.get(s["country"], s["country"])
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
    by_id = {s["id"]: s for s in out}
    for f in sorted([*RAW.glob("lang_*.json"), *RAW.glob("fee_*.json")]):
        for sid, fields in json.loads(f.read_text(encoding="utf-8")).items():
            if sid not in by_id:
                print(f"  ! {f.name}: unknown id {sid}")
            elif check({**by_id[sid], **fields}, f.name):
                by_id[sid].update(fields)
    for block in ("language", "application_fee"):
        missing = [s["id"] for s in out if not s.get(block)]
        if missing:
            print(f"  ! {len(missing)} records without {block}: {', '.join(missing[:8])}...")
    overrides = json.loads((ROOT / "data" / "overrides.json").read_text(encoding="utf-8"))
    for sid, fields in overrides.items():
        if sid.startswith("_"):
            continue
        if "duplicate_of" in fields:  # same programme found by two agents: drop this copy
            if sid in by_id and fields["duplicate_of"] in by_id:
                out.remove(by_id.pop(sid))
            else:
                print(f"  ! duplicate_of: {sid} -> {fields['duplicate_of']} not found")
            continue
        if sid not in by_id:
            print(f"  ! override for unknown id {sid}")
            continue
        fields = {k: v for k, v in fields.items() if k != "_why"}
        for block in ("language", "application_fee"):  # patch individual keys, keep the rest
            if block in fields:
                fields[block] = {**(by_id[sid].get(block) or {}), **fields[block]}
        if "deadline_note_prefix" in fields:
            by_id[sid]["deadline_note"] = fields.pop("deadline_note_prefix") + by_id[sid].get("deadline_note", "")
        by_id[sid].update(fields)
    for s in out:  # "MOI" in tests only when an English-medium letter is confirmed for Pakistan
        L = s.get("language") or {}
        if L.get("moi_accepted") is not True and "MOI" in (L.get("tests") or []):
            L["tests"] = [x for x in L["tests"] if x != "MOI"]
    doc = {"generated": date.today().isoformat(), "count": len(out), "scholarships": out}
    text = json.dumps(doc, ensure_ascii=False, indent=1)
    (ROOT / "data" / "scholarships.json").write_text(text, encoding="utf-8")
    (ROOT / "frontend" / "public" / "scholarships.json").write_text(text, encoding="utf-8")
    countries = ROOT / "data" / "countries.json"  # the cold-email guide page reads this
    if countries.exists():
        (ROOT / "frontend" / "public" / "countries.json").write_text(countries.read_text(encoding="utf-8"), encoding="utf-8")
    print(f"total {len(out)}")


if __name__ == "__main__":
    main()

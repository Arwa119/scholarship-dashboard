"""Fold a re-verification result (data/raw/_verify_*_out.json) into data/overrides.json.
Run: python -m backend.apply_verify data/raw/_verify_2_out.json"""
import json
import sys
from pathlib import Path

OVR = Path(__file__).resolve().parent.parent / "data" / "overrides.json"


def apply(result, overrides):
    n = 0
    for sid, r in result.items():
        changes = r.get("changes") or {}
        if not changes:
            continue
        cur = overrides.setdefault(sid, {})
        for k, v in changes.items():
            # language / application_fee patches merge key by key with what an earlier review set
            cur[k] = {**cur[k], **v} if isinstance(v, dict) and isinstance(cur.get(k), dict) else v
        why = f"re-verify {changes.get('last_checked', '')}: {r.get('status')} - {r.get('evidence', '')}"[:300]
        cur["_why"] = (cur.get("_why", "") + " | " if cur.get("_why") else "") + why
        n += 1
    return n


if __name__ == "__main__":
    o = json.loads(OVR.read_text(encoding="utf-8"))
    n = apply(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")), o)
    OVR.write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"applied {n} records from {sys.argv[1]}")

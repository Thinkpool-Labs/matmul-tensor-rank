"""The pool's check: every scheme is proved correct, and at least one beats the record.

    python checker/check_all.py

Exit 0 when every file in schemes/ is VALID and at least one has a lower rank than RECORDS.json
holds for its format (any order of n, m, p), (a shape RECORDS.json lacks is refused, not a record). Thinkpool runs
this without and with a contribution's diff: a new record fails before and passes after.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "checker"))

from hygiene import problems  # noqa: E402
from verify import canonical, check  # noqa: E402

MAX_SCHEMES = 100


def main() -> int:
    bad = problems(ROOT, "schemes")
    if bad:
        print(json.dumps({"summary": "the tree is not the pool\'s", "problems": bad[:20]}))
        return 1
    recs = {}
    for r in json.loads((ROOT / "RECORDS.json").read_text(encoding="utf-8"))["records"]:
        # A rank someone has already claimed in public (the catalogue lists it) is not a new record
        # here even if our proved table is higher: copying a published scheme earns "reproduced".
        recs[r["format"]] = min(r["rank"], r.get("catalogue_claims") or r["rank"])
    files = sorted((ROOT / "schemes").glob("*.json"))
    if len(files) > MAX_SCHEMES:
        print(json.dumps({"summary": "too many scheme files", "limit": MAX_SCHEMES}))
        return 1
    ok, new = True, []
    for f in files:
        try:
            if f.is_symlink() or not f.is_file():
                raise ValueError("not a regular file")
            out = check(json.loads(f.read_text(encoding="utf-8")))
        except Exception as e:
            out = {"verdict": "MALFORMED", "reason": str(e)}
        out["file"] = f.name
        print(json.dumps(out))
        if out["verdict"] != "VALID":
            ok = False
            continue
        key = canonical(out["format"])
        if key not in recs:
            ok = False
            print(json.dumps({"file": f.name, "reason": f"shape {key} is not in RECORDS.json; ask the host to add it"}))
            continue
        if out["rank"] < recs[key]:
            new.append({"file": f.name, "format": key, "rank": out["rank"], "record": recs[key]})
    print(json.dumps({"summary": "ok" if ok and new else "no new record" if ok else "a scheme is not valid", "new": new}))
    return 0 if ok and new else 1


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Correction 005 (rules V-R1 ... V-R3): compare a fresh recomputation with the committed Correction 004 evidence.

usage: verify005.py ROSTER COMMITTED_DIR FRESH_DIR [REPORT_JSON]
ROSTER is rosters/full.json or rosters/quick.json. The committed folder must hold exactly the full roster
(read from the roster file's sibling full.json); the fresh folder must hold exactly ROSTER, and only the four files.
Every line must be a JSON object with the fields its file requires; every key appears once.
Comparison: C and AST records exactly (result objects; AST rows whole); M-PY records with phase times removed and
phase names kept. Last line: VERIFY005=SAME | DIFFERENT | INVALID. Exit status 0 only for SAME.
"""
import json, sys
from pathlib import Path

FILES = ("c004.jsonl", "c004-ce1-noenum.jsonl", "py004.jsonl", "pvnp_ast.jsonl")
NEED = {"c004.jsonl": ("id", "method", "measured", "result"), "c004-ce1-noenum.jsonl": ("id", "method", "variant", "measured", "result"),
        "py004.jsonl": ("id", "method", "measured", "result"), "pvnp_ast.jsonl": ("base", "b", "model_unit_ast", "model_log_ast")}


def key(name, r):
    if name == "pvnp_ast.jsonl":
        return (r["base"], r["b"])
    if name == "c004-ce1-noenum.jsonl":
        return (r["id"], r["method"], r["variant"])
    return (r["id"], r["method"])


def load(path, name, invalid, where):
    recs = {}
    if not path.is_file():
        invalid.append({"where": where, "file": name, "breach": "missing file"}); return None
    for i, line in enumerate(path.read_text().splitlines(), 1):
        if not line.strip():
            invalid.append({"where": where, "file": name, "line": i, "breach": "blank line"}); continue
        try:
            r = json.loads(line)
        except ValueError as e:
            invalid.append({"where": where, "file": name, "line": i, "breach": f"not JSON: {e}"}); continue
        if not isinstance(r, dict):
            invalid.append({"where": where, "file": name, "line": i, "breach": "not an object"}); continue
        miss = [f for f in NEED[name] if f not in r]
        if name != "pvnp_ast.jsonl" and "measured" in r and not (isinstance(r["measured"], dict) and "class" in r["measured"]):
            miss.append("measured.class")
        if miss:
            invalid.append({"where": where, "file": name, "line": i, "breach": f"missing fields {miss}"}); continue
        k = key(name, r)
        if k in recs:
            invalid.append({"where": where, "file": name, "line": i, "breach": f"duplicate key {list(k)}"}); continue
        recs[k] = r
    return recs


def roster_check(recs, want, name, where, invalid):
    if recs is None:
        return
    have = set(recs); want = {tuple(k) for k in want}
    for k in sorted(want - have, key=str)[:20]:
        invalid.append({"where": where, "file": name, "breach": f"missing record {list(k)}"})
    for k in sorted(have - want, key=str)[:20]:
        invalid.append({"where": where, "file": name, "breach": f"unexpected record {list(k)}"})
    if want - have or have - want:
        invalid.append({"where": where, "file": name, "breach": f"roster: {len(want - have)} missing, {len(have - want)} unexpected"})


def comparable(name, r):
    if name == "pvnp_ast.jsonl":
        return r
    x = dict(r["result"] or {}) if isinstance(r["result"], dict) or r["result"] is None else {"_result": r["result"]}
    if name == "py004.jsonl" and isinstance(x.get("phases"), dict):
        x["phases"] = sorted(x["phases"])                    # V-R3: names kept, times removed
    return {"exit0": r["measured"]["class"] == "EXIT_0", "result": x}


def main(argv):
    roster_p, A, B = Path(argv[1]), Path(argv[2]), Path(argv[3])
    rep = Path(argv[4]) if len(argv) > 4 else None
    invalid, diff = [], []
    try:
        roster = json.loads(roster_p.read_text()); full = json.loads((roster_p.parent / "full.json").read_text())
        assert roster["roster"] in ("full", "quick") and set(roster["files"]) == set(FILES) and set(full["files"]) == set(FILES)
    except Exception as e:                                  # an unreadable roster is itself a breach
        invalid.append({"where": "roster", "breach": f"unreadable roster: {e}"}); roster = full = None
    if roster:
        extra = sorted(p.name for p in B.iterdir()) if B.is_dir() else None
        if extra is None:
            invalid.append({"where": "fresh", "breach": "fresh folder missing"})
        else:
            for n in extra:
                if n not in FILES:
                    invalid.append({"where": "fresh", "file": n, "breach": "unexpected file"})
        for name in FILES:
            a = load(A / name, name, invalid, "committed"); b = load(B / name, name, invalid, "fresh")
            roster_check(a, full["files"][name], name, "committed", invalid)
            roster_check(b, roster["files"][name], name, "fresh", invalid)
            if a is None or b is None:
                continue
            for k in sorted(set(a) & set(b), key=str):
                x, y = comparable(name, a[k]), comparable(name, b[k])
                if x != y:
                    rx, ry = x.get("result", x), y.get("result", y)
                    diff.append({"file": name, "key": list(k), "fields": sorted(f for f in set(rx) | set(ry) if rx.get(f) != ry.get(f)) or ["exit class"]})
    verdict = "INVALID" if invalid else ("DIFFERENT" if diff else "SAME")
    out = {"roster": roster and roster["roster"], "n_invalid": len(invalid), "invalid": invalid[:50], "n_different": len(diff), "different": diff[:50],
           "VERIFY005": verdict}
    if rep:
        rep.write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "VERIFY005"})[:4000])
    print("VERIFY005=" + verdict)
    return 0 if verdict == "SAME" else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))

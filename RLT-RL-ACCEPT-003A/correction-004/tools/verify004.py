#!/usr/bin/env python3
"""Correction 004: compare a fresh recomputation with the committed Correction 004 evidence.

usage: verify004.py COMMITTED_DIR FRESH_DIR
C records (c004*.jsonl): result objects must be equal exactly, run by run, for every run present in FRESH.
M-PY records (py004.jsonl): result objects must be equal with the measured phase times removed.
AST records (pvnp_ast.jsonl): equal exactly. Last line: VERIFY004=SAME | DIFFERENT.
"""
import json, sys
from pathlib import Path
A, B = Path(sys.argv[1]), Path(sys.argv[2])
load = lambda p: {(r.get("id", r.get("base")), r.get("method", r.get("b")), r.get("variant", "")): r for r in map(json.loads, open(p))}
bad, seen = [], {}
for name in ("c004.jsonl", "c004-ce1-noenum.jsonl", "py004.jsonl", "pvnp_ast.jsonl"):
    if not (B / name).exists():
        continue
    a, b = load(A / name), load(B / name); seen[name] = len(b)
    for k, rb in b.items():
        ra = a.get(k)
        if ra is None:
            bad.append((name, k, "absent from committed")); continue
        if name == "pvnp_ast.jsonl":
            x, y = ra, rb
        else:
            x, y = dict(ra.get("result") or {}), dict(rb.get("result") or {})
            if name == "py004.jsonl":
                x.pop("phases", None); y.pop("phases", None)
            if (ra["measured"]["class"] == "EXIT_0") != (rb["measured"]["class"] == "EXIT_0"):
                bad.append((name, k, "class")); continue
        if x != y:
            bad.append((name, k, sorted(f for f in set(x) | set(y) if x.get(f) != y.get(f))))
print(json.dumps({"compared": seen, "different": bad[:20], "n_different": len(bad)}))
print("VERIFY004=" + ("SAME" if not bad and seen else "DIFFERENT"))

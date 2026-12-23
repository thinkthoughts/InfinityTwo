"""Compare a fresh run with the recorded evidence on fields that do not depend on the machine.
    python3 -I compare_stable.py KIND RECORDED FRESH      KIND: replay | mutants | cost | explore | tseitin | lean"""
import json, sys
kind, a, b = sys.argv[1:4]
L = lambda p: [json.loads(l) for l in open(p)] if p.endswith(".jsonl") else json.load(open(p))
A, B = L(a), L(b); bad = []
if kind == "replay":
    for p, r in A["programs"].items():
        s = B["programs"].get(p, {})
        if (r["verdict"], r["rule"] is not None, r["first_difference"] and r["first_difference"]["line"]) != (s.get("verdict"), s.get("rule") is not None, s.get("first_difference") and s["first_difference"]["line"]): bad.append(p)
elif kind == "mutants":
    for k, r in A.items():
        if (B.get(k) or {}).get("outcome") != r["outcome"]: bad.append(k)
elif kind == "cost":
    keep = ("stage", "family", "order", "m", "n", "clauses", "status", "assertion_acts", "regions", "held", "stored_bits", "descent_calls", "barred_calls", "at_residual_calls", "unit_ops", "bit_ops", "models", "exact_disjoint_cover", "expansion", "floor", "product_rule", "bdd", "decide_witness")
    if len(A) != len(B): bad.append(f"rows {len(A)} vs {len(B)}")
    for i, (x, y) in enumerate(zip(A, B)):
        if {k: x.get(k) for k in keep} != {k: y.get(k) for k in keep}: bad.append(i)
else:
    if A != B: bad.append("content")
print(json.dumps(dict(kind=kind, differences=bad[:20], same=not bad))); sys.exit(bool(bad))

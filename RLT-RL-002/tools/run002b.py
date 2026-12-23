"""Run the registered 002B measurements; writes one JSON object per line. python3 -I run002b.py COMPOSITION_DIR OUT.jsonl"""
import json, math, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); import cost, compare
C, OUT = sys.argv[1], open(sys.argv[2], "w")
def emit(d): OUT.write(json.dumps(d) + "\n"); OUT.flush(); print({k: d[k] for k in d if k not in ("order_used",)}, flush=True)
def sub(fam, order, m, prof=True, limit=600):
    r = subprocess.run([sys.executable, "-I", str(Path(__file__).parent / "cost.py"), C, fam, order, str(m)] + ([] if prof else ["--no-profile"]), capture_output=True, text=True, timeout=limit + 120)
    return json.loads(r.stdout) if r.returncode == 0 else dict(family=fam, order=order, m=m, status="ERROR", stderr=r.stderr[-300:])

# B-1, B-8: registered family, natural order, profiled to m = 6; m = 7, 8 unprofiled (stop rule m <= 8)
for m in range(1, 9): emit(dict(stage="B-1", **sub("disjoint", "natural", m, prof=m <= 6)))
# B-3 floor and B-4: other orders
for m in range(1, 7):
    for o in ("closing", "reversed", "interleaved", "perm:1", "perm:2", "perm:3"): emit(dict(stage="B-4", floor=math.ceil((7 / 4) ** m), **sub("disjoint", o, m)))
# B-5, B-6, B-7: other methods on the registered family
for m in list(range(1, 9)) + [16, 32, 64]:
    n, cls = cost.disjoint(m); b = compare.BDD(list(range(n))); f = b.build(cls); build_ops = b.ops; cnt, cu, cb = b.count(f)
    pr, pu, pb = compare.product_rule(cls); ok, du = compare.decide_by_witness(n, cls)
    emit(dict(stage="B-5/6/7", m=m, n=n, models=cnt, product_rule=dict(count=pr, unit_ops=pu, bit_ops=pb), decide_witness=dict(sat=ok, unit_ops=du),
              bdd=dict(nodes=b.size(f), predicted_nodes=3 * m + 2, build_unit_ops=build_ops, count_unit_ops=cu, count_bit_ops=cb),
              enumeration_output_symbols=cnt * n, output_bits_floor=cnt * n))
# B-10: other families
for fam in ("signed:0", "signed:1", "chain"):
    for m in range(1, 7): emit(dict(stage="B-10", **sub(fam, "natural", m)))
for d in ("1.0", "2.0", "3.0", "4.26", "6.0"):
    for s in range(3): emit(dict(stage="B-10", **sub(f"random:{d}:{s}", "natural", 20)))
# B-9: Tseitin; e(G) computed exactly per graph; stop rule 600 CPU seconds
for kind, Vs in (("mobius", (6, 8, 10, 12, 14, 16, 18, 20)), ("prism", (6, 8, 10, 12, 14, 16, 18, 20)), ("random", (8, 10, 12, 14, 16, 18, 20))):
    for V in Vs:
        for seed in ((0,) if kind != "random" else (0, 1)):
            E = cost.graph(kind, V, seed); e = cost.edge_expansion(V, E)
            r = sub(f"tseitin:{kind}:{V}:{seed}", "natural", V, prof=True)
            leaves_floor = 2 ** (e - 3) / 2 if e and e > 3 else None
            emit(dict(stage="B-9", graph=kind, V=V, seed=seed, edges=len(E), expansion=e, leaf_floor=leaves_floor, **r))
            if r.get("status") == "TIMEOUT": break

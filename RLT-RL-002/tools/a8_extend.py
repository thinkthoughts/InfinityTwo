"""RLT-RL-002 Amendment 002 §3: the A-8 refutation sizes at every even V from 6 to 200, each refutation checked step by
step. Two families:
  archive      the `tseitin` function of 3SAT's S_lighthouse.py, compiled from its source alone, eliminated rung by rung as
               in archive_tseitin.py (the family of A-8);
  independent  the Möbius ladders and prisms of cost.py, eliminated by explore.ladder_order (the family of exploration.json).
Measurements only: an upper bound at each V measured, no bound proved for all V.
    python3 -I a8_extend.py S_LIGHTHOUSE.py OUT.json"""
import ast, json, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); import cost, explore


def fit(rows):
    """The least V0 from which the size is exactly a + bV, from the measurements alone."""
    for i in range(len(rows) - 2):
        (v0, s0), (v1, s1) = (rows[i]["V"], rows[i]["resolution_steps"]), (rows[i + 1]["V"], rows[i + 1]["resolution_steps"])
        b = (s1 - s0) // (v1 - v0); a = s0 - b * v0
        if all(r["resolution_steps"] == a + b * r["V"] for r in rows[i:]): return dict(from_V=v0, intercept=a, per_vertex=b)


def main():
    src = Path(sys.argv[1]).read_text(); tree = ast.parse(src); ns = {}
    fn = next(x for x in tree.body if isinstance(x, ast.FunctionDef) and x.name == "tseitin")
    exec(compile(ast.Module([fn], []), "S_lighthouse.py", "exec"), ns); out = []
    for V in range(6, 201, 2):
        r = ns["tseitin"](V); n, cls = (r["n"], r["clauses"]) if isinstance(r, dict) else (r[0], r[1])
        cls = [[(abs(l), 1 if l > 0 else -1) for l in c] if isinstance(c[0], int) else c for c in cls]
        h = V // 2; order = [e + 1 for k in range(h) for e in (k, k + h, V + k)]; assert sorted(order) == list(range(1, n + 1))
        t = time.time(); pf, ok, peak = explore.dp_refute(n, cls, order)
        out.append(dict(family="archive", graph="mobius", V=V, n=n, clauses=len(cls), refuted=ok, resolution_steps=len(pf), peak_clauses=peak,
                        checked=explore.check_refutation(cls, pf) if ok else None, wall_s=round(time.time() - t, 2)))
    for kind in ("mobius", "prism"):
        for V in range(6, 201, 2):
            E = cost.graph(kind, V, 0); n, cls = cost.tseitin(E, V); t = time.time()
            pf, ok, peak = explore.dp_refute(n, cls, explore.ladder_order(V, E, kind))
            out.append(dict(family="independent", graph=kind, V=V, n=n, clauses=len(cls), refuted=ok, resolution_steps=len(pf), peak_clauses=peak,
                            checked=explore.check_refutation(cls, pf) if ok else None, wall_s=round(time.time() - t, 2)))
    summary = {}
    for fam, g in (("archive", "mobius"), ("independent", "mobius"), ("independent", "prism")):
        rows = [r for r in out if r["family"] == fam and r["graph"] == g]
        summary[f"{fam}:{g}"] = dict(sizes=len(rows), all_refuted_and_checked=all(r["refuted"] and r["checked"] for r in rows), exact_affine_fit=fit(rows),
                                     first=(rows[0]["V"], rows[0]["resolution_steps"]))
    json.dump(dict(format="rlt-rl-002/a8-extended/2", status="MEASURED at the listed V; no proved bound for all V", summary=summary, rows=out),
              open(sys.argv[2], "w"), indent=1)
    print(json.dumps(summary))


if __name__ == "__main__": main()

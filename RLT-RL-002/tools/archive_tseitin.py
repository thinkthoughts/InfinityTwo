"""A-8 on the archive's own formulas: the `tseitin` function of 3SAT's S_lighthouse.py, compiled from its source alone (the script is not run)."""
import ast, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); import explore, cost
src = Path(sys.argv[1]).read_text(); tree = ast.parse(src)
fn = next(x for x in tree.body if isinstance(x, ast.FunctionDef) and x.name == "tseitin"); ns = {}
exec(compile(ast.Module([fn], []), "S_lighthouse.py", "exec"), ns); out = []
for nv in range(6, 41, 2):
    r = ns["tseitin"](nv)
    inst = r if isinstance(r, dict) else None
    n, cls = (inst["n"], inst["clauses"]) if inst else (r[0], r[1])
    cls = [[(abs(l), 1 if l > 0 else -1) for l in c] if isinstance(c[0], int) else c for c in cls]
    h = nv // 2                                        # the archive numbers cycle edges 0..nv-1, then chords nv..nv+h-1
    order = [e + 1 for k in range(h) for e in (k, k + h, nv + k)]
    assert sorted(order) == list(range(1, n + 1))
    pf, ok, peak = explore.dp_refute(n, cls, order)
    out.append(dict(nv=nv, n=n, clauses=len(cls), refuted=ok, steps=len(pf), peak=peak, checked=explore.check_refutation(cls, pf) if ok else None))
json.dump(out, sys.stdout, indent=1); print()

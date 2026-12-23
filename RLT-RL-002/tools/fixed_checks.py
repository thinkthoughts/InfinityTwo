"""A-10 (code-only): checks in the primitive archive whose verdict is a literal constant, so they cannot fail.
Finds rows.append((label, description, <verdict>)) where <verdict> is the constant True."""
import ast, json, sys
from pathlib import Path
out = {}
for f in sorted(Path(sys.argv[1]).glob("Appendix *.py")):
    hits, total = [], 0
    for n in ast.walk(ast.parse(f.read_text())):
        if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "append" and n.args and isinstance(n.args[0], ast.Tuple) and len(n.args[0].elts) == 3:
            total += 1; v = n.args[0].elts[2]
            if isinstance(v, ast.Constant) and v.value is True:
                d = n.args[0].elts[1]; hits.append(ast.unparse(d)[:110])
    out[f.stem] = dict(checks=total, constant_true=len(hits), descriptions=hits)
json.dump(out, sys.stdout, indent=1); print()

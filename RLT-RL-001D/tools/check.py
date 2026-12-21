"""RLT-RL-001D checks. python3 -I check.py ALL.ndjson LAKE_DIR > checks.json
LAKE_DIR: the lean/core project of 001A with lean and lake on PATH. Faults are applied to scratch copies."""
import importlib.util, json, re, subprocess, sys, tempfile
from pathlib import Path
H = Path(__file__).resolve().parents[1]
s = importlib.util.spec_from_file_location("report", H.parent / "RLT-RL-001C/tools/report.py"); rep = importlib.util.module_from_spec(s); s.loader.exec_module(rep)
x = rep.Reader(sys.argv[1]); out = {}
C = lambda n: x.closure(n, "proof")[0]
A, B, a, b = "RL.six_site_example", "W.six_enumerated", "F.six_site_from_finite", "F.finite_from_six_site"
out["S-7"] = dict(same_statement=x.D[a]["type"] == x.D[A]["type"], uses_finite=B in C(a), avoids_accepted=A not in C(a))
out["S-8"] = dict(same_statement=x.D[b]["type"] == x.D[B]["type"], uses_accepted=A in C(b), avoids_finite=B not in C(b))
out["S-9"] = {n: dict(recursive_types=len(d["recursive_types"]), axioms=len(d["axioms"])) for n in (B, "F.simulation", "F.accepted_of_finite", "F.finite_of_accepted") for d in [x.detect(n)["proof"]]}

# S-10: the finite statement as twelve table rows, written here independently of the Lean source
MEAN = {(0, 0): 0, (1, 1): 1, (2, 2): 2, (0, 2): 1, (2, 0): 1}; EVEN, ODD = (2, 0, 2, 0, 2, 0), (0, 2, 0, 2, 0, 2)
def rows(u, v): return [(i, u[i - 1], u[(i + 1) % 6], v[i], MEAN.get((u[i - 1], u[(i + 1) % 6])) == v[i]) for i in range(6)]
table = [("even to odd", *r) for r in rows(EVEN, ODD)] + [("odd to even", *r) for r in rows(ODD, EVEN)]
out["S-10"] = dict(rows=table, all_hold=all(r[-1] for r in table), distinct_table_entries_used=sorted({(r[2], r[3]) for r in table}))
bad = rows(EVEN, (1,) + ODD[1:]); out["F-3 outside Lean"] = dict(rejected=not all(r[-1] for r in bad), row=[r for r in bad if not r[-1]])

W = (H.parent / "RLT-RL-001B/witnesses/Witness.lean").read_text(); F = (H / "lean/Finite.lean").read_text(); src = W + F.replace("import Witness\n", "")
def compile_(text):
    with tempfile.NamedTemporaryFile("w", suffix=".lean", delete=False) as f: f.write(text)
    r = subprocess.run(["lake", "env", "lean", f.name], cwd=sys.argv[2], capture_output=True, text=True); Path(f.name).unlink(); hit = []
    names = [(m.start(), m.group(1)) for m in re.finditer(r"^theorem (\S+)", text, re.M)]; at = [0]
    for l in text.splitlines(True): at.append(at[-1] + len(l))
    for l in re.findall(r"\.lean:(\d+):\d+: error", r.stdout): hit.append([n for p, n in names if p < at[int(l)]][-1])
    return r.returncode, sorted(set(hit))
def fault(old, new): assert src.count(old) == 1, old; return compile_(src.replace(old, new))
out["unaltered"] = compile_(src)
for k, want, old, new in (("F-1", "mean_exact", "| zt : Mean .zero .two .one", "| zt : Mean .zero .two .two"), ("F-2", "left_mod", "| .s1 => .s0 | .s2 => .s1", "| .s1 => .s2 | .s2 => .s1"),
                          ("F-3", "six_enumerated", "def odd : Site → Val | .s0 => .zero", "def odd : Site → Val | .s0 => .one")):
    code, hit = fault(old, new); out[k] = dict(detected=code != 0 and want in hit, failing=hit)
out["F-4"] = dict(proved="F.period_needed" in x.D and not x.detect("F.period_needed")["proof"]["beyond_permitted"])
flat = [v for k in ("S-7", "S-8") for v in out[k].values()] + [out["S-10"]["all_hold"], out["F-3 outside Lean"]["rejected"], out["unaltered"][0] == 0, out["F-4"]["proved"], *(out[k]["detected"] for k in ("F-1", "F-2", "F-3"))]
out["ok"] = all(flat); print(json.dumps(out, indent=1)); sys.exit(not out["ok"])

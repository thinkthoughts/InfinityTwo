"""Negative controls N-1, N-3, N-4 (N-2 is in comparators/compare.py, N-5 and N-6 in lean/audit.py, N-7 in reciprocal/replay.py,
N-8 is tests/test_contracts.py run against the upstream Scripts).

    python3 -I negative.py UPSTREAM_CHECKOUT OUT.json"""
import importlib.util, json, shutil, sys, tempfile
from fractions import Fraction as F
from pathlib import Path
sys.dont_write_bytecode = True; HERE = Path(__file__).resolve().parent; UP = Path(sys.argv[1]).resolve()
def load(n, p): s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
B = load("B", HERE.parent / "baseline" / "run_baseline.py"); X = load("X", UP / "Scripts" / "exchange_core.py"); res = {}
def step(u): return [(u[i - 1] + u[(i + 1) % len(u)]) / 2 for i in range(len(u))]
def identity_holds(read):
    for M in (3, 4, 6, 9):
        u = V = [F((7 * i * i + 3) % 11 - 5) for i in range(M)]
        for k in range(12):
            if read(V, k) != u: return False
            u = step(u)
    return True
orig = X.path_weights
def bad(M, k): w, o = orig(M, k); d = next(i for i, x in enumerate(w) if x); w[d] += F(1, 2 ** k); return w, o
clean = identity_holds(lambda V, k: X.heat_read(V, k)[0]); X.path_weights = bad
res["N-1"] = {"clean_passes": clean, "detected": clean and not identity_holds(lambda V, k: X.heat_read(V, k)[0])}
pub = (UP / "Experiment Logs" / "J_worked_examples.log").read_bytes(); alt = pub.replace(b"10 operations", b"11 operations", 1)
res["N-3"] = {"clean_passes": B.judge("J_worked_examples", 0, pub, pub)["ok"], "detected": alt != pub and not B.judge("J_worked_examples", 0, alt, pub)["ok"]}
with tempfile.TemporaryDirectory() as d:
    t = Path(d) / "u"; shutil.copytree(UP, t, ignore=shutil.ignore_patterns(".git")); c = B.check_sources(t); p = t / "Scripts" / "elliptic_core.py"; p.write_bytes(p.read_bytes() + b"\n")
    res["N-4"] = {"clean_passes": c == [], "detected": B.check_sources(t) == ["changed Scripts/elliptic_core.py"]}
ok = all(r["clean_passes"] and r["detected"] for r in res.values()); print(res)
Path(sys.argv[2]).write_text(json.dumps({"format": "rlt-rl-001a/negative-controls/1", "controls": res, "ok": ok}, indent=1) + "\n"); sys.exit(0 if ok else 1)

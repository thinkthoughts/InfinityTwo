#!/usr/bin/env python3
"""RLT-RL-003A instrument controls K-1, K-2, K-4, K-5, K-6, K-9, K-10, K-11, K-12 (and the shim baseline).
K-3 and K-8 are evaluated from the run evidence by summarize.py; K-7 by verify.py.

usage: controls.py WORK RL3 PINS_JSON   -> WORK/out/controls.jsonl
"""
import ast, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

WORK, RL3 = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
PINS = json.loads(sys.argv[3])
OUT = WORK / "out" / "controls.jsonl"
C = RL3 / "c"


def rec(cid, ok, **kw):
    with open(OUT, "a") as f:
        f.write(json.dumps({"control": cid, "pass": bool(ok), **kw}, separators=(",", ":")) + "\n")


def runner(cmd, env=None):
    rj = WORK / "tmp" / "ctl.json"
    e = dict(os.environ); e.update(env or {})
    p = subprocess.run([str(C / "runner"), "300", "4096", str(rj), "--"] + [str(x) for x in cmd], capture_output=True, text=True, env=e)
    m = json.loads(rj.read_text()); rj.unlink()
    return m, p


# K-2, K-4 (word), K-5: M-C selftest
st = json.loads(subprocess.run([str(C / "mc"), "selftest"], capture_output=True, text=True).stdout)
rec("K-2", st["K2"]["unit"] == 10 and st["K2"]["word"] == 10, detail=st["K2"])
rec("K-4-word", st["K4_word"] == [1, 100, 10000], observed=st["K4_word"], expected=[1, 100, 10000])
rec("K-4-log-mc", st["K4_log_64x1"] == 65, observed=st["K4_log_64x1"], expected=65)
rec("K-5", st["K5"] == 37, observed=st["K5"], expected=37)

# K-4, CInt half: Cook-Reckhow charge l(x)+l(y) on b-bit operands
sys.path.insert(0, str(RL3 / "tools"))
import importlib.util
s = importlib.util.spec_from_file_location("pp", RL3 / "tools/pvnp_prim.py"); pp = importlib.util.module_from_spec(s); s.loader.exec_module(pp)
obs = []
for b in (64, 6400, 640000):
    pp.CH.unit = pp.CH.log = 0
    x = pp.CInt(1 << (b - 1)); _ = x + x
    obs.append(pp.CH.log)
rec("K-4-log-cint", obs == [128, 12800, 1280000], observed=obs, expected=[128, 12800, 1280000])

# K-6: upstream clones byte-identical to their pins
for name, pin in PINS.items():
    d = WORK / "up" / name
    head = subprocess.run(["git", "-C", d, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "-C", d, "status", "--porcelain", "--ignored"], capture_output=True, text=True).stdout
    dirty = "\n".join(l for l in dirty.splitlines() if "__pycache__" not in l)
    rec("K-6", head == pin and not dirty, repo=name, head=head, pin=pin, changes=dirty)

# K-10: check_model rejects a non-model
tmp = Path(tempfile.mkdtemp())
(tmp / "a.cnf").write_text("p cnf 3 2\n1 2 3 0\n-1 -2 -3 0\n")
r1 = subprocess.run([str(C / "check_model"), tmp / "a.cnf", "FFF"], capture_output=True, text=True)
r2 = subprocess.run([str(C / "check_model"), tmp / "a.cnf", "TFF"], capture_output=True, text=True)
rec("K-10", r1.returncode == 1 and r2.returncode == 0, nonmodel=r1.stdout.strip(), model=r2.stdout.strip())

# K-11: drat-trim rejects a corrupted proof of a registered UNSAT instance
cnf = WORK / "inst" / "F8-grapharchive-mobius-V6.cnf"
pf = tmp / "p.drat"
subprocess.run([str(WORK / "ext/cadical/build/cadical"), "-q", "--no-binary", cnf, pf], capture_output=True)
good = subprocess.run([str(WORK / "ext/drat-trim/drat-trim"), cnf, pf], capture_output=True, text=True).stdout
lines = [l for l in pf.read_text().splitlines() if l.strip() and not l.startswith("d ")]
bad = tmp / "bad.drat"; bad.write_text("\n".join(lines[: max(1, len(lines) // 3)]) + "\n")
badout = subprocess.run([str(WORK / "ext/drat-trim/drat-trim"), cnf, bad], capture_output=True, text=True).stdout
rec("K-11", "s VERIFIED" in good and "s VERIFIED" not in badout, good=[l for l in good.splitlines() if l.startswith("s ")],
    corrupted=[l for l in badout.splitlines() if l.startswith("s ")], kept_lemmas=max(1, len(lines) // 3), of=len(lines))

# K-12: normalization rejects a repeated literal and a complementary pair
src = (RL3 / "tools/gen.py").read_text()
fn = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and n.name == "normalize")
ns = {}; exec(compile(ast.Module(body=[fn], type_ignores=[]), "gen.py", "exec"), ns)
res = []
for c in ([(1, 1), (1, 1), (2, 1)], [(1, 1), (1, -1), (2, 1)], [(3, 1), (1, 1), (2, -1)]):
    try:
        res.append(("accepted", ns["normalize"]([c])[0]))
    except ValueError:
        res.append(("rejected",))
rec("K-12", res[0] == ("rejected",) and res[1] == ("rejected",) and res[2][0] == "accepted", observed=res)

# K-9: the shim reports a known allocation exactly, against the same program allocating nothing
(tmp / "k9.c").write_text('#include <stdlib.h>\nint main(int c,char**v){long k=atol(v[1]);for(int i=0;i<10;i++){void*p=malloc(k);if(!p)return 1;((char*)p)[0]=1;free(p);}return 0;}\n')
subprocess.run(["gcc", "-O0", "-o", tmp / "k9", tmp / "k9.c"], check=True)
vals = {}
for k in (0, 100000):
    so = tmp / f"s{k}.json"
    subprocess.run([tmp / "k9", str(k)], env={**os.environ, "LD_PRELOAD": str(C / "shim.so"), "SHIM_OUT": str(so)})
    vals[k] = json.loads(so.read_text())
diff = vals[100000]["cum_alloc_bytes"] - vals[0]["cum_alloc_bytes"]
rec("K-9", diff == 1000000, observed=diff, expected=1000000, raw=vals)

# shim baseline: an empty interpreter run
so = tmp / "base.json"
subprocess.run(["python3", "-I", "-c", "pass"], env={**os.environ, "LD_PRELOAD": str(C / "shim.so"), "PYTHONMALLOC": "malloc", "SHIM_OUT": str(so)})
rec("SHIM-BASELINE", True, baseline=json.loads(so.read_text()))

# K-1: the three A-4 mutants of RLT-RL-002 (2^n enumeration hidden in compose), on F1 m = 4 (n = 12)
muts = {e["id"]: e for e in json.loads((RL3.parent / "RLT-RL-002/mutants/mutants.json").read_text())}
base_up = WORK / "up"
def measure(updir):
    m, p = runner(["python3", "-I", RL3 / "tools/mpy_child.py", updir, WORK / "inst/instances.jsonl", "F1-m4", "comp", "lines", "natural"])
    r = json.loads(p.stdout)
    return r["upstream_line_events"], r["phases"]["construct"]["cpu_s"], r["cubes"]
L0, T0, Cu0 = measure(base_up)
rec("K-1-baseline", True, line_events=L0, construct_cpu_s=T0, cubes=Cu0)
for mid in ("T03", "T04", "T05"):
    e = muts[mid]
    md = tmp / f"up-{mid}"; shutil.copytree(base_up / "3SAT", md / "3SAT", ignore=shutil.ignore_patterns(".git", "__pycache__"))
    f = md / "3SAT" / e["file"]; t = f.read_text(); assert t.count(e["old"]) == 1; f.write_text(t.replace(e["old"], e["new"]))
    L, T, Cu = measure(md)
    rec("K-1", L - L0 >= 4096, mutant=mid, why=e["why"], line_events=L, extra_line_events=L - L0, threshold=4096,
        construct_cpu_s=T, cubes=Cu, mc_half="withdrawn as ill-posed (Amendment 002 Sec. 5)")
shutil.rmtree(tmp)

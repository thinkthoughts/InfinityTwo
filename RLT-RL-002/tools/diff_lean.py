"""RLT-RL-002 Amendment 002: differential tests of the Lean models (lean/Compose.lean) against the Python programs.
L-1d  the Lean model of `compose` against the archive's `compose` with `order_given`;
C-E1  the relevant-variable descent in three independent implementations: explore.py, ce1/ce1.c and the Lean model,
      with an exact-cover check written here that enumerates every assignment.
    python3 -I diff_lean.py COMPOSITION_DIR LEAN_PROJECT LEAN_BIN CE1_BINARY OUT.json"""
import json, random, subprocess, sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).parent)); import cost, explore


def instances():
    l1 = [(f"{f}:{m}", *cost.family(f, m)) for f in ("disjoint", "signed:0", "signed:1", "signed:2", "chain") for m in range(1, 7)]
    r = random.Random(2026)
    for i in range(50):
        n = r.randint(3, 12); d = r.choice((1, 2, 3, 4)); l1.append((f"random:{n}:{d}:{i}", *cost.rand3(n, d, i)))
    ce = [(f"disjoint:{m}", *cost.family("disjoint", m)) for m in range(1, 9)]
    ce += [(f"signed:{s}:{m}", *cost.signed(m, s)) for m in range(1, 9) for s in range(20)]
    ce += [(f"chain:{m}", *cost.family("chain", m)) for m in range(1, 13)]
    return l1, ce


def lean_clauses(cls): return "[" + ", ".join("[" + ", ".join(f"({v - 1}, {'true' if p > 0 else 'false'})" for v, p in c) + "]" for c in cls) + "]"


def run_lean(proj, lean_bin, l1, ce):
    src = ["import Compose", "open Compose",
           "def renderP (p : List Bool) : String := String.mk (p.map fun b => if b then '1' else '0')",
           "def renderA (n : ℕ) (ρ : PA) : String := String.mk ((List.range n).map fun i => match ρ i with | some true => '1' | some false => '0' | none => '*')"]
    for name, n, cls in l1: src.append(f'#eval IO.println ("L1 {name} " ++ " ".intercalate ((compose {n} {lean_clauses(cls)}).map renderP))')
    for name, n, cls in ce: src.append(f'#eval IO.println ("CE {name} " ++ " ".intercalate ((rgo {lean_clauses(cls)} {n + 1} (fun _ => none)).map (renderA {n})))')
    f = Path(proj) / "DiffInstances.lean"; f.write_text("\n".join(src) + "\n")
    r = subprocess.run(["lake", "env", "lean", f.name], cwd=proj, capture_output=True, text=True, env={"PATH": f"{lean_bin}:/usr/bin:/bin", "HOME": "/tmp"})
    f.unlink()
    if r.returncode: raise SystemExit(r.stdout[-2000:] + r.stderr[-2000:])
    out = {}
    for line in r.stdout.splitlines():
        if not (line.startswith("L1 ") or line.startswith("CE ")): continue
        k, name, *regs = line.split(" "); out[(k, name)] = sorted(x for x in regs if x)
    return out


def python_compose(c, n, cls):
    termini = [c.residual_terminus(cl, n) for cl in cls]; fam, _ = c.compose(n, termini, c.order_given(n, termini)); out = []
    for f, v in fam:
        d = bin(f).count("1"); assert f == (1 << d) - 1, "not a prefix"
        out.append("".join("1" if (v >> i) & 1 else "0" for i in range(d)))
    return sorted(out)


def render(n, f, v): return "".join(("1" if (v >> i) & 1 else "0") if (f >> i) & 1 else "*" for i in range(n))


def exact_cover(n, cls, regions):
    """Every assignment that satisfies all clauses lies in exactly one region; no other lies in any."""
    a = np.arange(1 << n, dtype=np.int64); ok = np.ones(1 << n, dtype=bool)
    for c in cls:
        sat = np.zeros(1 << n, dtype=bool)
        for v, p in c: sat |= (((a >> (v - 1)) & 1) == (1 if p > 0 else 0))
        ok &= sat
    count = np.zeros(1 << n, dtype=np.int32)
    for s in regions:
        base = sum(1 << i for i, ch in enumerate(s) if ch == "1"); free = [i for i, ch in enumerate(s) if ch == "*"]
        pts = np.array([base], dtype=np.int64)
        for i in free: pts = np.concatenate([pts, pts | (1 << i)])
        np.add.at(count, pts, 1)
    return bool(np.array_equal(count, ok.astype(np.int32)))


def main():
    cdir, proj, lean_bin, ce1, out = sys.argv[1:6]; c = cost.load(cdir); l1, ce = instances()
    lean = run_lean(proj, lean_bin, l1, ce); res = dict(format="rlt-rl-002/diff-lean/1", L1d=[], CE=[])
    for name, n, cls in l1:
        p = python_compose(c, n, cls); q = lean[("L1", name)]
        res["L1d"].append(dict(instance=name, n=n, clauses=len(cls), regions_python=len(p), regions_lean=len(q), same=p == q))
    feed = "\n".join(f"{n} {len(cls)} " + " ".join(f"{v} {p}" for cl in cls for v, p in cl) for _, n, cls in ce) + "\n"
    cout = subprocess.run([ce1], input=feed, capture_output=True, text=True, check=True).stdout.splitlines()
    for (name, n, cls), line in zip(ce, cout):
        cnt, *cr = line.split(); reg, _ = explore.relevant_descent(n, cls); py = sorted(render(n, f, v) for f, v in reg)
        lr = lean[("CE", name)]; m = int(name.split(":")[-1])
        res["CE"].append(dict(instance=name, n=n, m=m, regions_python=len(py), regions_c=int(cnt), regions_lean=len(lr),
                              three_pow_m=3 ** m, all_three_same=py == sorted(cr) == lr, exact_cover=exact_cover(n, cls, py)))
    s = dict(L1d_all_same=all(x["same"] for x in res["L1d"]), L1d_instances=len(res["L1d"]),
             CE_all_three_same=all(x["all_three_same"] for x in res["CE"]), CE_exact_cover=all(x["exact_cover"] for x in res["CE"]),
             CE1_disjoint_and_signed_3_pow_m=all(x["regions_python"] == x["three_pow_m"] for x in res["CE"] if not x["instance"].startswith("chain")),
             CE2_chain=[x["regions_python"] for x in res["CE"] if x["instance"].startswith("chain")])
    res["summary"] = s; json.dump(res, open(out, "w"), indent=1); print(json.dumps(s))


if __name__ == "__main__": main()

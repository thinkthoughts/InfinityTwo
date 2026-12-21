"""RLT-RL-001D2 checks. python3 -I check.py EXPORT.ndjson LAKE_DIR > checks.json
LAKE_DIR holds RLCore.lean and a lakefile, with lean and lake on PATH. Faults go to scratch copies. The finite rules are read from the
Lean source and judged by joining tally marks; expected trajectories are written here independently."""
import importlib.util, json, re, subprocess, sys, tempfile
from fractions import Fraction as Fr
from pathlib import Path
H = Path(__file__).resolve().parents[1]; R = H.parent
s = importlib.util.spec_from_file_location("report", R / "RLT-RL-001C/tools/report.py"); rep = importlib.util.module_from_spec(s); s.loader.exec_module(rep)
FIN, COR = ((H / "lean" / f).read_text() for f in ("Fractions.lean", "Correspondence.lean")); out = {}

# --- the finite system as written in Lean
PLUS = {(int(a), int(b)): int(c) for a, b, c in re.findall(r": Plus \.n(\d) \.n(\d) \.n(\d)", FIN)}
TWICE = {int(a): int(b) for a, b in re.findall(r": Twice \.d(\d) \.d(\d)", FIN)}
side = lambda n: [int(x) for x in re.findall(r"=> \.s(\d)", re.search(rf"^def {n} .*$", FIN, re.M).group(0))]
NEAR = list(zip(side("left"), side("right"))); ROW = {n: tuple(map(int, re.findall(r"\.n(\d)", v))) for n, v in re.findall(r"^def (\w\d) := six (.*)$", FIN, re.M)}
# --- expected values, from the registration
WANT = {8: [(0, 4, 0, 0, 0, 4), (4, 0, 2, 0, 2, 0), (0, 3, 0, 2, 0, 3)], 1: [tuple(map(Fr, r.split())) for r in ("0 1/2 0 0 0 1/2", "1/2 0 1/4 0 1/4 0", "0 3/8 0 1/4 0 3/8")]}
m = lambda n: "|" * n

rows_ok = all(m(a) + m(b) == m(c) for (a, b), c in PLUS.items()); need = {(a, b) for a in range(9) for b in range(9) if len(m(a) + m(b)) <= 8}
out["R-4"] = dict(rows=len(PLUS), hold_by_tally=rows_ok, complete=set(PLUS) == need)


def exact_rules(plus, twice, near, reduce, rnd):
    bad = [f"{a}+{b}={plus.get((a, b))}" for a, b in sorted(need) if m(a) + m(b) != m(plus.get((a, b), 99))]
    bad += [f"{d} doubled is {twice.get(d)}" for d in (1, 2, 4) if m(twice.get(d, 0)) != m(d) + m(d)]
    bad += [f"site {i}: {n}" for i, n in enumerate(near) if n != ((i - 1) % 6, (i + 1) % 6)]
    bad += [f"{a}/2 reduced to {x}" for a in range(0, 9, 2) for x in [reduce((a,), 2)] if x is None or Fr(x[0][0], x[1]) != Fr(a, 2)]
    return bad + [f"mean {q} becomes {rnd(q)}" for q in (Fr(1, 2), Fr(3, 8)) if rnd(q) != q]


half = lambda r, d: (tuple(a // 2 for a in r), d // 2) if d > 1 and all(a % 2 == 0 for a in r) else None
base = dict(plus=PLUS, twice=TWICE, near=NEAR, reduce=half, rnd=lambda q: q)


def run(start, plus, twice, near, reduce, rnd):
    """Values at stages 1 to 3, by the tables alone; None where a table has no entry."""
    r, d, got = (start, 0, 0, 0, 0, 0), 1, []
    for _ in range(3):
        r = tuple(plus.get((r[a], r[b])) for a, b in near); d = twice.get(d)
        if None in r or d is None: return got + [None]
        if start == 8:
            x = reduce(r, d)
            if x is None: return got + [None]
            r, d = x
        v = tuple(rnd(Fr(a, d)) for a in r); got.append(v)
        if v != tuple(Fr(a, d) for a in r): r, d = tuple(int(q) for q in v), 1    # a rounded value is carried on
    return got


out["T-2"] = dict(eight=run(8, **base) == [tuple(map(Fr, r)) for r in WANT[8]], one=run(1, **base) == WANT[1])
seq = lambda a, b, red: (all(m(b[i]) + m(b[i]) == m(a[i]) for i in range(6)) if red else all(m(a[l]) + m(a[r]) == m(b[i]) for i, (l, r) in enumerate(NEAR)))
out["T-2"]["lean_rows"] = all([seq(ROW[a], ROW[b], x) for a, b, x in (("e0", "r1", 0), ("r1", "e1", 1), ("e1", "r2", 0), ("r2", "e2", 1), ("e2", "r3", 0), ("r3", "e3", 1), ("o0", "o1", 0), ("o1", "o2", 0), ("o2", "o3", 0))])
used = {8: set(), 1: set()}
for st, pairs in ((8, (("e0", 0), ("e1", 0), ("e2", 0), ("e1", 1), ("e2", 1), ("e3", 1))), (1, (("o0", 0), ("o1", 0), ("o2", 0)))):
    for n, red in pairs: used[st] |= {(a, a) for a in ROW[n]} if red else {(ROW[n][l], ROW[n][r]) for l, r in NEAR}
out["T-2"]["sums_used"] = {k: sorted(v) for k, v in used.items()}

sys.path.insert(0, str(R / "Scripts"))
from exchange_core import heat_read
out["C-5"] = {str(c): [tuple(heat_read([Fr(c), *[Fr(0)] * 5], k)[0]) for k in (1, 2, 3)] == [tuple(map(Fr, r)) for r in WANT[c]] for c in (8, 1)}

# --- faults: rules, trajectory 8, trajectory 1
import math
FAULT = {
 "N-1": (dict(twice={1: 1, 2: 2, 4: 4}), "CCC"), "N-2": (dict(plus=PLUS | {(1, 1): 3}), "CMC"), "N-3": (dict(plus=PLUS | {(5, 3): 7}), "CMM"),
 "N-4": (dict(twice=TWICE | {2: 2}), "CMC"), "N-6": (dict(reduce=lambda r, d: (tuple(a // 2 for a in r), d)), "CC-"),
 "N-7": (dict(rnd=lambda q: Fr(math.floor(q))), "CMC"), "N-8": (dict(rnd=lambda q: Fr(math.ceil(q))), "CMC"),
 "N-9": (dict(near=[(i, (i + 1) % 6) for i in range(6)]), "CCC"), "N-10": (dict(near=[((i - 2) % 6, (i + 2) % 6) for i in range(6)]), "CCC"), "N-11": (dict(near=[(b, a) for a, b in NEAR]), "CMM")}
out["unaltered"] = dict(rules=exact_rules(**base)); F = out["faults"] = {}
for k, (chg, want) in FAULT.items():
    v = base | chg; bad = exact_rules(**v); e, o = run(8, **v), run(1, **v)
    got = ("C" if bad else "M") + ("-" if want[1] == "-" else "M" if e == [tuple(map(Fr, r)) for r in WANT[8]] else "C") + ("-" if want[2] == "-" else "M" if o == WANT[1] else "C")
    F[k] = dict(rules_eight_one=got, predicted=want, as_predicted=got == want, first_rule_problem=bad[:1])
wrong = [*WANT[1][:2], tuple(Fr(3, 4) if q == Fr(3, 8) else q for q in WANT[1][2])]; F["N-5"] = dict(rules_eight_one="--" + ("C" if run(1, **base) != wrong else "M"), predicted="--C", as_predicted=run(1, **base) != wrong)

# --- the same rule faults in the Lean source
def lean(fin, target="Correspondence"):
    with tempfile.TemporaryDirectory() as t:
        t = Path(t); (t / "Fractions.lean").write_text(fin); (t / "Correspondence.lean").write_text(COR); (t / "RLCore.lean").write_text((Path(sys.argv[2]) / "RLCore.lean").read_text()); (t / "lean-toolchain").write_text((Path(sys.argv[2]) / "lean-toolchain").read_text())
        (t / "lakefile.toml").write_text('name = "f"\n' + "".join(f'[[lean_lib]]\nname = "{n}"\n' for n in ("RLCore", "Fractions", "Correspondence")))
        r = subprocess.run(["lake", "build", target], cwd=t, capture_output=True, text=True); hit = set()
        for f, l in re.findall(r"error: (\w+)\.lean:(\d+):", r.stdout + r.stderr):
            before = (t / f"{f}.lean").read_text().splitlines()[:int(l)]; hit.add([x.split()[1] for x in before if x.startswith("theorem ")][-1])
        return r.returncode, sorted(hit)
def edit(*p):
    x = FIN
    for a, b in p: assert x.count(a) == 1, a; x = x.replace(a, b)
    return x
L = out["lean_faults"] = {"unaltered": lean(FIN)}
l_, r_ = (re.search(rf"^def {n} .*$", FIN, re.M).group(0) for n in ("left", "right")); swapped = FIN.replace(l_, "@@").replace(r_, l_.replace("left", "right")).replace("@@", r_.replace("right", "left"))
for k, text, rule, traj in (("N-2", edit(("p11 : Plus .n1 .n1 .n2", "p11 : Plus .n1 .n1 .n3")), "plus_exact", ["finite_one"]), ("N-3", edit(("p53 : Plus .n5 .n3 .n8", "p53 : Plus .n5 .n3 .n7")), "plus_exact", []),
                            ("N-4", edit(("t2 : Twice .d2 .d4", "t2 : Twice .d2 .d2")), "twice_exact", ["finite_one"]), ("N-11", swapped, "left_exact", [])):
    ft = lean(text, "Fractions")[1]; relaxed = text if not ft else re.sub(r"(theorem finite_one : PathOne := by\n)(.*\n)", r"\1  sorry\n", text); rl = lean(relaxed)[1]
    L[k] = dict(finite_file_fails_in=ft, rule_theorem_fails=rule in rl, as_predicted=ft == traj and rule in rl)

x = rep.Reader(sys.argv[1]); T = out["T-1"] = {}
for n in ("Q.finite_eight", "Q.finite_one", "QC.exchange_exact", "QC.rational_one", "QC.finite_of_rational_one"):
    d = x.detect(n); T[n] = dict(recursive_types=len(d["proof"]["recursive_types"]), axioms=len(d["proof"]["axioms"]), universe_quantified=d["statement"]["universe_quantified"], beyond_permitted=d["proof"]["beyond_permitted"])
C = lambda n: x.closure(n, "proof")[0]
out["C-3 and C-4"] = {a: b for n in ("eight", "one") for a, b in ((f"rational_{n} uses finite_{n}", f"Q.finite_{n}" in C(f"QC.rational_{n}")), (f"finite_of_rational_{n} avoids finite_{n}", f"Q.finite_{n}" not in C(f"QC.finite_of_rational_{n}")))}
flat = [out["R-4"]["hold_by_tally"], out["R-4"]["complete"], *(out["T-2"][k] for k in ("eight", "one", "lean_rows")), *out["C-5"].values(), not out["unaltered"]["rules"], *(v["as_predicted"] for v in F.values()), L["unaltered"][0] == 0,
        *(v["as_predicted"] for k, v in L.items() if k != "unaltered"), *(T[n]["recursive_types"] == T[n]["axioms"] == 0 and not T[n]["universe_quantified"] for n in ("Q.finite_eight", "Q.finite_one")), *(not v["beyond_permitted"] for v in T.values()), *out["C-3 and C-4"].values()]
out["checks"] = len(flat); out["ok"] = all(flat); print(json.dumps(out, indent=1)); sys.exit(not out["ok"])

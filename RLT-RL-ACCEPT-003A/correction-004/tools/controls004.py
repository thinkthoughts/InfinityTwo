#!/usr/bin/env python3
"""Correction 004: evaluate the registered predictions and controls P4-1 ... P4-4, A4-1 ... A4-4.

usage: controls004.py REPO WORK MC004_BIN RUNNER OUT_JSON
Reads the sealed evidence, the E-1 erratum and the Correction 004 evidence; rebuilds nothing it does not need.
Prints one line per check and a final CONTROLS004=PASS or FAIL. Predictions are reported CONFIRMED or REFUTED
as registered; a refuted prediction is a finding, and it does not by itself fail a control.
"""
import ast, json, os, subprocess, sys
from pathlib import Path

REPO, WORK, MC, RUNNER, OUT = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4], Path(sys.argv[5])
EV = REPO / "RLT-RL-003A/evidence"; C4 = REPO / "RLT-RL-ACCEPT-003A/correction-004"; E4 = C4 / "evidence"
ERR = REPO / "RLT-RL-ACCEPT-003A/errata/E-1-dpll-first.jsonl"
load = lambda p: [json.loads(l) for l in open(p)]
sealed = {(r["id"], r["method"]): r for r in load(EV / "c.jsonl")}
new = {(r["id"], r["method"]): r for r in load(E4 / "c004.jsonl")}
e1 = {(r["id"], r["method"]): r for r in load(ERR)}
inst = {r["id"]: r for r in load(EV / "instances.jsonl")}
report = {"predictions": [], "controls": [], "notes": []}


def pred(name, ok, detail):
    report["predictions"].append({"prediction": name, "verdict": "CONFIRMED" if ok else "REFUTED", "detail": detail})
    print(f"PREDICTION {name}: {'CONFIRMED' if ok else 'REFUTED'} {json.dumps(detail)[:300]}")


def ctl(name, ok, detail):
    report["controls"].append({"control": name, "pass": bool(ok), "detail": detail})
    print(f"CONTROL {name}: {'PASS' if ok else 'FAIL'} {json.dumps(detail)[:300]}")


CHG = lambda k: k.startswith("charge_")
ADDED = {"frames_popped"}                                  # new non-charge field, R-04(b) counter

# ---- P4-1: every non-charge field equals the sealed record (E-1 value for O-DPLL:first peaks)
mism, compared, not_rerun, rerun_class = [], 0, 0, []
for k, s in sealed.items():
    if s.get("measured", {}).get("class") != "EXIT_0":
        continue
    r = new.get(k)
    if r is None:
        not_rerun += 1; continue
    if r["measured"]["class"] != "EXIT_0":
        rerun_class.append({"key": k, "class": r["measured"]["class"]}); continue
    a = {x: v for x, v in s["result"].items() if not CHG(x)}
    b = {x: v for x, v in r["result"].items() if not CHG(x) and x not in ADDED}
    if k in e1:
        a["peak_frame_elements"] = e1[k]["result"]["peak_frame_elements"]
    compared += 1
    if a != b:
        mism.append({"key": k, "fields": sorted(x for x in set(a) | set(b) if a.get(x) != b.get(x))})
ctl("P4-1", not mism and not not_rerun and not rerun_class,
    {"compared": compared, "mismatches": mism[:10], "n_mismatch": len(mism), "not_rerun": not_rerun, "rerun_not_exit0": rerun_class})


def d(k, phase, tier="unit"):
    return new[k]["result"][phase][tier] - sealed[k]["result"][phase][tier]


def bdd_construct_pred(m, peak):
    g, c = 0, 1024
    while c < peak:
        g += (1 << 20) + 2 * c; c *= 2
    return (1 << 20) + (m + 1) * (1 << 18) + g


def ok_runs(prefix):
    return [k for k in new if (k[1] == prefix or k[1].startswith(prefix + "@")) and new[k]["measured"]["class"] == "EXIT_0"]


# ---- B-04 exact predictions
bad = []
for k in ok_runs("O-BDD"):
    s = sealed[k]["result"]; m = inst[k[0]]["m"]
    want = bdd_construct_pred(m, s["peak_nodes"])
    got = d(k, "charge_construct")
    if got != want or d(k, "charge_construct", "log") != want:
        bad.append({"key": k, "got": got, "want": want, "peak": s["peak_nodes"]})
pred("B-04 O-BDD construct = +2^20 + (m+1)*2^18 + sum over growths (2^20 + 2c)", not bad, {"runs": len(ok_runs("O-BDD")), "off": bad[:8], "n_off": len(bad)})
bad = [{"key": k, "got": d(k, "charge_count"), "peak": sealed[k]["result"]["peak_nodes"]} for k in ok_runs("O-BDD")
       if d(k, "charge_count") != sealed[k]["result"]["peak_nodes"]]
pred("B-04 O-BDD count = +peak_nodes", not bad, {"off": bad[:8], "n_off": len(bad)})
bad = [k for k in ok_runs("O-CNT") if d(k, "charge_count") != inst[k[0]]["n"]]
pred("B-04 O-CNT count = +n", not bad, {"runs": len(ok_runs("O-CNT")), "off": bad[:8]})
bad = []
for k in ok_runs("A-COMP"):
    s = sealed[k]["result"]; n = inst[k[0]]["n"]
    if d(k, "charge_bands") != n + 2 or d(k, "charge_construct") != 2 * s["calls_go"]:
        bad.append({"key": k, "bands": d(k, "charge_bands"), "construct": d(k, "charge_construct"), "calls_go": s["calls_go"]})
pred("B-04 A-COMP bands = +n+2, construct = +2*calls_go", not bad, {"runs": len(ok_runs("A-COMP")), "off": bad[:8], "n_off": len(bad)})
bad = []
for k in ok_runs("O-DPLL:first") + ok_runs("O-DPLL:all"):
    s = sealed[k]["result"]; P = new[k]["result"]["frames_popped"]; br = s["ledger"]["branches"]
    if d(k, "charge_search") != 3 + 2 * P + 4 * br:
        bad.append({"key": k, "got": d(k, "charge_search"), "want": 3 + 2 * P + 4 * br, "P": P, "branches": br})
pred("B-04 O-DPLL search = +3 + 2P + 4*branches", not bad, {"runs": len(ok_runs("O-DPLL:first") + ok_runs("O-DPLL:all")), "off": bad[:8], "n_off": len(bad)})

# ---- F1 figures and crossover
F1 = lambda m, meth: new.get((f"F1-m{m}", meth))
fig = {}
for m in range(1, 17):
    a, b, c = F1(m, "A-COMP@natural") or F1(m, "A-COMP"), F1(m, "O-BDD@natural") or F1(m, "O-BDD"), F1(m, "O-CE1")
    if a and b and a["result"] and b["result"]:
        fig[m] = {"A-COMP": a["result"]["charge_construct"]["unit"], "O-BDD": b["result"]["charge_construct"]["unit"],
                  "O-CE1": c["result"]["charge_construct"]["unit"] if c and c["result"] else None}
report["f1_construct_unit"] = fig
pred("F1 m=8 O-BDD construct 3,408,666", fig.get(8, {}).get("O-BDD") == 3408666, fig.get(8))
pred("F1 m=8 A-COMP construct 403,147,155", fig.get(8, {}).get("A-COMP") == 403147155, fig.get(8))
pred("F1 m=8 O-CE1 construct 641,317", fig.get(8, {}).get("O-CE1") == 641317, fig.get(8))
pred("F1 m=5 values 787,575 (A-COMP) and 2,621,750 (O-BDD)", fig.get(5, {}).get("A-COMP") == 787575 and fig.get(5, {}).get("O-BDD") == 2621750, fig.get(5))
pred("F1 m=6 values 6,417,920 (A-COMP) and 2,884,024 (O-BDD)", fig.get(6, {}).get("A-COMP") == 6417920 and fig.get(6, {}).get("O-BDD") == 2884024, fig.get(6))
cross = all((fig[m]["O-BDD"] > fig[m]["A-COMP"]) == (m <= 5) for m in fig)
pred("crossover: O-BDD above A-COMP for m <= 5, below from m = 6", cross, {m: v["A-COMP"] > v["O-BDD"] for m, v in fig.items()})
r8 = fig[8]["A-COMP"] / fig[8]["O-BDD"] if 8 in fig else None
pred("F1 m=8 A-COMP / O-BDD ratio about 118", r8 is not None and 117.5 <= r8 <= 118.5, {"ratio": r8})

# ---- B-05 and P4-4
ne = {(r["id"], r["method"]): r for r in load(E4 / "c004-ce1-noenum.jsonl")}
bad = [k for k in ne if not (ne[k]["result"] and new[k]["result"] and ne[k]["result"]["charge_construct"] == new[k]["result"]["charge_construct"])]
ctl("P4-4", ne and not bad, {"instances": len(ne), "unequal": bad[:8]})
bad = []
for k in ok_runs("O-CE1"):
    s, r = sealed[k]["result"], new[k]["result"]
    if "charge_enum" in s and d(k, "charge_construct") != -s["cubes"]:
        bad.append({"key": k, "construct_delta": d(k, "charge_construct"), "cubes": s["cubes"]})
pred("B-05 O-CE1 construct with ENUM falls by one per stored cube", not bad, {"off": bad[:8], "n_off": len(bad)})

# ---- B-03 and P4-2, P4-3, A4-2
ast_rows = load(E4 / "pvnp_ast.jsonl")
sealed_h14 = {(str(r["result"]["base"]), r["result"]["b"]): r["result"] for r in load(EV / "pvnp.jsonl") if r.get("kind") == "h14-read"}
ctl("P4-3", len(ast_rows) == len(sealed_h14) and all(r["P4_3_same_output"] for r in ast_rows)
    and all(sealed_h14[(str([-7, -3, -2, 5, 8] if r["base"] == "WORKED" else [10, -8, -3, 2, 1]), r["b"])]["archive_ram"] == r["archive_ram"] for r in ast_rows),
    {"runs": len(ast_rows), "sealed_runs": len(sealed_h14), "registered_runs": 68})
if len(sealed_h14) != 68:
    report["notes"].append(f"Registration B-03 says 68 h14-read runs; the sealed evidence holds {len(sealed_h14)} (2 bases x 33 values of b). All of them were recomputed.")
for base, slope_min in (("WORKED", 151), ("SECOND", 154)):
    rs = sorted((r for r in ast_rows if r["base"] == base), key=lambda r: r["b"])
    units = {r["model_unit_ast"] for r in rs}
    xs = [r["b"] for r in rs]; ys = [r["model_log_ast"] for r in rs]
    sl = (ys[-1] - ys[0]) / (xs[-1] - xs[0]); res = max(abs(y - (ys[0] + sl * (x - xs[0]))) for x, y in zip(xs, ys))
    pred(f"B-03 {base}: MODEL-UNIT constant and > 97", len(units) == 1 and min(units) > 97, {"unit": sorted(units)})
    pred(f"B-03 {base}: MODEL-LOG linear, zero residual, slope >= {slope_min}", res == 0 and sl >= slope_min, {"slope": sl, "max_residual": res, "log_b0": ys[0]})
q = subprocess.run([sys.executable, "-I", str(C4 / "tools/ast_charge.py"), str(WORK / "up"), "--controls"], capture_output=True, text=True)
cr = json.loads(q.stdout.splitlines()[0])
ctl("P4-2", any(x["control"] == "P4-2" and x["pass"] for x in cr), [x for x in cr if x["control"] == "P4-2"])
ctl("A4-2", all(x["pass"] for x in cr if x["control"] == "A4-2") and sum(x["control"] == "A4-2" for x in cr) == 2, [x for x in cr if x["control"] == "A4-2"])

# ---- A4-1: mutant without the per-clause cache charge, on F1 m = 3
src = (C4 / "c/mc004.c").read_text()
needle = "CHINIT((u64)csz, (u64)csz * sizeof(CE)); /* R-04(a): cache cleared per clause */"
assert src.count(needle) == 1
(WORK / "tmp004").mkdir(parents=True, exist_ok=True); mut = WORK / "tmp004/mc004_A41.c"; mut.write_text(src.replace(needle, "/* A4-1 mutant: per-clause charge removed */"))
subprocess.run(["gcc", "-O2", "-march=native", "-w", "-o", str(mut.with_suffix("")), str(mut)], check=True)
d3 = inst["F1-m3"]; ip = WORK / "tmp004/A41.inst"
ip.write_text(f"{d3['n']} {d3['m']}\n" + "".join(" ".join(str(v * s) for v, s in c) + " 0\n" for c in d3["clauses"]) + "order " + " ".join(str(v + 1) for v in range(d3["n"])) + "\n")
mo = json.loads(subprocess.run([str(mut.with_suffix("")), "bdd", str(ip)], capture_output=True, text=True).stdout.strip().splitlines()[-1])
k3 = next(k for k in new if k[0] == "F1-m3" and k[1].startswith("O-BDD") and k[1] in ("O-BDD", "O-BDD@natural"))
want = sealed[k3]["result"]["charge_construct"]["unit"] + bdd_construct_pred(3, sealed[k3]["result"]["peak_nodes"])
gap = want - mo["charge_construct"]["unit"]
ctl("A4-1", gap == 3 * (1 << 18) and new[k3]["result"]["charge_construct"]["unit"] == want, {"mutant": mo["charge_construct"]["unit"], "predicted": want, "gap": gap, "expected_gap": 3 * (1 << 18)})

# ---- A4-3: old DECIDE (min) against R-01 (next(iter)) on F1 m = 7; elements examined
sys.path.insert(0, str(WORK / "up/3SAT/Scripts")); sys.path.insert(0, str(WORK / "up/3SAT"))
sys.dont_write_bytecode = True
import composition as C
d7 = inst["F1-m7"]; cl7 = [[tuple(t) for t in c] for c in d7["clauses"]]
fam, held = C.compose(d7["n"], [C.residual_terminus(c, d7["n"]) for c in cl7], list(range(d7["n"])))


class Counting:
    def __init__(s, it): s.it = it; s.k = 0
    def __iter__(s):
        for x in s.it:
            s.k += 1; yield x


a = Counting(fam); min(a); b = Counting(fam); next(iter(b))
ctl("A4-3", a.k == len(fam) and b.k == 1, {"cubes": len(fam), "old_min_examined": a.k, "r01_examined": b.k, "old_flagged_non_conforming": a.k > 1})


# ---- A4-4: phase audit for R-02; the sealed child (hashing inside ENUM) must be flagged
def audit(child_src):
    """Non-conforming if any function whose result feeds phase 'enum' calls H().add or .add on a hasher."""
    t = ast.parse(child_src); flagged = []
    for fn in ast.walk(t):
        if isinstance(fn, ast.FunctionDef) and fn.name == "enum":
            calls = [n for n in ast.walk(fn) if isinstance(n, ast.Call)]
            if any(isinstance(c.func, ast.Name) and c.func.id == "H" for c in calls) or any(isinstance(c.func, ast.Attribute) and c.func.attr == "add" for c in calls):
                flagged.append(fn.lineno)
    return flagged


old_src = subprocess.run(["git", "-C", str(REPO), "show", "8a02d03d1263282fca0ff7a45af7e63d76fcbbb6:RLT-RL-003A/tools/mpy_child.py"], capture_output=True, text=True, check=True).stdout
new_src = (C4 / "tools/mpy_child004.py").read_text()
fo, fn_ = audit(old_src), audit(new_src)
pyn = load(E4 / "py004.jsonl") if (E4 / "py004.jsonl").exists() else []
miss = [(r["id"], r["method"]) for r in pyn if r["result"] and "enum_count" in r["result"] and not ({"enum", "certify"} <= set(r["result"]["phases"]))]
ctl("A4-4", fo and not fn_ and pyn and not miss, {"sealed_child_flagged_lines": fo, "mpy_child004_flagged": fn_, "rerun_records": len(pyn), "rerun_records_missing_certify": miss[:5]})

# ---- B-01 and B-02 on M-PY: answers, certificates, directional MEASURED predictions
CHECK = WORK / "tmp004/check_model"
subprocess.run(["sh", "-c", f"git -C {REPO} show 8a02d03d1263282fca0ff7a45af7e63d76fcbbb6:RLT-RL-003A/c/check_model.c > {CHECK}.c && gcc -O2 -w -o {CHECK} {CHECK}.c"], check=True)
sp = {(r["id"], r["method"]): r for r in load(EV / "py.jsonl") if r.get("mode") == "plain" and r.get("measured", {}).get("class") == "EXIT_0"
      and (r["method"].startswith("A-COMP@") or r["method"] == "A-PROD")}
SAME = ("count", "cubes", "held", "sat", "enum_count", "enum_hsum", "enum_hxor", "enum_symbols", "nth", "nth_native", "ledger", "order_value")
diff, notrun, wit_bad, wit_changed, certified = [], [], [], 0, 0


def cnf(dd):
    q = WORK / f"tmp004/{dd['id']}.cnf"
    if not q.exists():
        q.write_text(f"p cnf {dd['n']} {dd['m']}\n" + "".join(" ".join(str(v * sg) for v, sg in c) + " 0\n" for c in dd["clauses"]))
    return q


for k, s0 in sp.items():
    r = next((x for x in pyn if (x["id"], x["method"]) == k), None)
    if r is None or r["measured"]["class"] != "EXIT_0":
        notrun.append(k); continue
    a, b = s0["result"], r["result"]
    bad_f = [f for f in SAME if a.get(f) != b.get(f)]
    if k[1] == "A-PROD" and a.get("witness") != b.get("witness"):
        bad_f.append("witness")
    if bad_f:
        diff.append({"key": k, "fields": bad_f})
    if b.get("sat"):
        wit_changed += a.get("witness") != b.get("witness")
        c = subprocess.run([str(CHECK), str(cnf(inst[k[0]])), b["witness"]], capture_output=True, text=True)
        if c.returncode != 0:
            wit_bad.append(k)
        certified += 1
pred("B-02 model counts and model-set hashes identical to sealed", not diff and not notrun, {"compared": len(sp) - len(notrun), "diff": diff[:8], "n_diff": len(diff), "not_rerun": notrun[:8]})
pred("B-01 every M-PY witness accepted by check_model", not wit_bad and certified > 0, {"certified": certified, "rejected": wit_bad[:8], "witness_changed_vs_sealed": wit_changed})
# B-01 directional: DECIDE CPU no greater on every run with >= 1000 cubes
rows = []
for k, s0 in sp.items():
    r = next((x for x in pyn if (x["id"], x["method"]) == k and x["result"]), None)
    if r and k[1].startswith("A-COMP@") and s0["result"].get("cubes", 0) >= 1000:
        rows.append({"key": k, "cubes": s0["result"]["cubes"], "sealed": s0["result"]["phases"]["decide"]["cpu_s"], "r01": r["result"]["phases"]["decide"]["cpu_s"]})
up = [x for x in rows if x["r01"] > x["sealed"]]
pred("B-01 M-PY DECIDE CPU no greater on every run with >= 1000 cubes (MEASURED, directional)", rows and not up, {"runs": len(rows), "greater": up[:8], "n_greater": len(up),
     "median_ratio": sorted(x["r01"] / x["sealed"] for x in rows if x["sealed"] > 0)[len(rows) // 2] if rows else None})
# B-02 directional: T3 rows with sealed ENUM CPU >= 0.05 s
t3 = []
for meth, label in (("A-COMP@natural", "compose enum"), ("A-PROD", "produce enum")):
    for m in range(1, 17):
        k = (f"F1-m{m}", meth); s0 = sp.get(k)
        r = next((x for x in pyn if (x["id"], x["method"]) == k and x["result"]), None)
        if s0 and r and "enum" in s0["result"]["phases"] and s0["result"]["phases"]["enum"]["cpu_s"] >= 0.05:
            t3.append({"row": f"{label} m={m}", "sealed_with_hash": s0["result"]["phases"]["enum"]["cpu_s"], "r02_enum": r["result"]["phases"]["enum"]["cpu_s"],
                       "r02_certify": r["result"]["phases"]["certify"]["cpu_s"]})
pred("B-02 ENUM CPU falls on every T3 row with sealed ENUM >= 0.05 s (MEASURED, directional)", t3 and all(x["r02_enum"] < x["sealed_with_hash"] for x in t3), {"rows": t3})
report["t3_r02"] = t3

OUT.write_text(json.dumps(report, indent=1, default=str))
allpass = all(c["pass"] for c in report["controls"])
print("CONTROLS004=" + ("PASS" if allpass else "FAIL"))

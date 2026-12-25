#!/usr/bin/env python3
"""RLT-RL-003A: certification, hypothesis evaluation and tables from WORK/out/*.jsonl.

usage: summarize.py WORK RL3  -> WORK/out/summary.json, WORK/out/tables.md, WORK/out/certs.jsonl
Every figure printed is taken from a raw record; nothing is extrapolated.
"""
import itertools, json, math, os, subprocess, sys
from collections import Counter, defaultdict
from pathlib import Path

WORK, RL3 = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
OUT = WORK / "out"
CHECK = RL3 / "c/check_model"


def load(name):
    p = OUT / f"{name}.jsonl"
    return [json.loads(l) for l in open(p)] if p.exists() else []


I = {json.loads(l)["id"]: json.loads(l) for l in open(WORK / "inst/instances.jsonl")}
ORA = {r["id"]: r.get("result") for r in load("oracle")}
SAT = {r["id"]: r for r in load("sat")}
CR, PR = load("c"), load("py")
S = {"hypotheses": {}, "controls": {}, "certification": {}, "notes": []}


def cls(r):
    return r.get("measured", {}).get("class", r.get("class"))


# ================================================================== certification (Amendment 001 Sec. 6)
certs = []
wcache = {}


def check_witness(iid, w):
    k = (iid, w)
    if k not in wcache:
        p = subprocess.run([str(CHECK), str(WORK / "inst" / f"{iid}.cnf"), w], capture_output=True, text=True)
        wcache[k] = p.returncode == 0
    return wcache[k]


def certify(meter, r):
    iid, res = r["id"], r.get("result")
    if not res:
        return
    o = ORA.get(iid); unsat_cert = SAT[iid].get("drat", {}).get("verified", False)
    def put(task, status, **kw):
        certs.append({"id": iid, "meter": meter, "method": r["method"], "mode": r.get("mode", "c"), "task": task, "status": status, **kw})
    if "sat" in res:
        if res["sat"] and "witness" not in res:
            put("DECIDE", "UNCERTIFIED_NO_WITNESS", basis="the meter reports SAT without a witness")
        elif res["sat"]:
            put("DECIDE", "CERT_OK" if check_witness(iid, res["witness"]) else "CERT_FAIL", basis="check_model")
        else:
            put("DECIDE", "CERT_OK" if unsat_cert else "UNCERTIFIED", basis="DRAT")
    if r["method"] == "O-DPLL:first":
        return          # DECIDE run: stops at the first model; its partial enumeration fields answer no other task
    if "count" in res:
        if o:
            put("COUNT", "CERT_OK" if str(res["count"]) == o["count"] else "CERT_FAIL", basis="O-EX", got=str(res["count"]), oracle=o["count"])
        else:
            put("COUNT", "AGREEMENT_PENDING", value=str(res["count"]))
    if "enum_hsum" in res:
        if o:
            ok = res["enum_hsum"] == o["enum_hsum"] and res["enum_hxor"] == o["enum_hxor"] and res["enum_count"] == o["enum_count"]
            put("ENUM", "CERT_OK" if ok else "CERT_FAIL", basis="O-EX")
        else:
            put("ENUM", "AGREEMENT_PENDING", value=f'{res["enum_count"]}:{res["enum_hsum"]}:{res["enum_hxor"]}')
    if isinstance(res.get("nth"), list):
        if o:
            put("NTH-CANON", "CERT_OK" if res["nth"] == o.get("nth") else "CERT_FAIL", basis="O-EX")
        else:
            put("NTH-CANON", "AGREEMENT_PENDING", value=",".join(res["nth"]))
    if res.get("nth_native"):
        ok = all(check_witness(iid, w) for w in res["nth_native"] if w)
        put("NTH-NATIVE", "MODELS_OK" if ok else "CERT_FAIL", basis="check_model on each returned model; order not certifiable")


for r in CR:
    certify("M-C", r)
for r in PR:
    if r.get("mode") == "plain":
        certify("M-PY", r)
for r in SAT.values():
    if r["verdict"] == "SAT":
        certs.append({"id": r["id"], "meter": "binary", "method": "O-SAT", "task": "DECIDE", "status": "CERT_OK" if r["witness_check"] == "ACCEPT" else "CERT_FAIL", "basis": "check_model"})
    elif r["verdict"] == "UNSAT":
        certs.append({"id": r["id"], "meter": "binary", "method": "O-SAT", "task": "DECIDE", "status": "CERT_OK" if r["drat"]["verified"] else "UNCERTIFIED", "basis": "DRAT"})
# agreement above the oracle range: group by (id, task)
grp = defaultdict(list)
for c in certs:
    if c["status"] == "AGREEMENT_PENDING":
        grp[(c["id"], c["task"])].append(c)
for (iid, task), cs in grp.items():
    vals = Counter(c["value"] for c in cs)
    st = "AGREEMENT" if len(vals) == 1 and len({c["method"] for c in cs}) > 1 else ("SINGLE_METHOD" if len(vals) == 1 else "DISAGREEMENT")
    for c in cs:
        c["status"] = st; c["agreeing_methods"] = sorted({x["method"] for x in cs if x["value"] == c["value"]})
with open(OUT / "certs.jsonl", "w") as f:
    for c in certs:
        f.write(json.dumps(c, separators=(",", ":")) + "\n")
S["certification"] = {"by_status": Counter(c["status"] for c in certs),
                      "by_task_status": {f"{t}:{s}": n for (t, s), n in Counter((c["task"], c["status"]) for c in certs).items()},
                      "failures": [c for c in certs if c["status"] in ("CERT_FAIL", "DISAGREEMENT", "UNCERTIFIED")]}

# ================================================================== K-3: M-C against M-PY
k3 = {"compared": 0, "mismatch": []}
cidx = {(r["id"], r["method"]): r["result"] for r in CR if r.get("result")}
for r in PR:
    if r.get("mode") != "profile" or not r.get("result"):
        continue
    res = r["result"]; c = cidx.get((r["id"], r["method"] if not r["method"].startswith("A-PROD") else "O-DPLL:all"))
    if not c:
        continue
    k3["compared"] += 1
    if r["method"].startswith("A-COMP"):
        pairs = [("calls_go", res["calls"].get("composition.py:go", 0)), ("calls_barred", res["calls"].get("composition.py:barred", 0)),
                 ("calls_at_residual", res["calls"].get("composition.py:at_residual", 0)), ("cubes", res["cubes"]), ("count", res["count"])]
        for k, v in pairs:
            if str(c[k]) != str(v):
                k3["mismatch"].append({"id": r["id"], "method": r["method"], "field": k, "mc": c[k], "mpy": v})
for r in PR:
    if r.get("mode") != "plain" or not r.get("result") or r["method"] != "A-PROD":
        continue
    c = cidx.get((r["id"], "O-DPLL:all")); led = r["result"]["ledger"].get("enum") or r["result"]["ledger"].get("count")
    if not c:
        continue
    k3["compared"] += 1
    for k in ("consultations", "chosen", "forced", "branches", "closures", "emitted", "discarded", "max_depth"):
        if c["ledger"][k] != led[k]:
            k3["mismatch"].append({"id": r["id"], "method": "A-PROD", "field": k, "mc": c["ledger"][k], "mpy": led[k]})
    if r["result"].get("nth_native") and c.get("nth_native") and r["result"]["nth_native"] != c["nth_native"]:
        k3["mismatch"].append({"id": r["id"], "method": "A-PROD", "field": "nth_native"})
S["controls"]["K-3"] = {"pass": not k3["mismatch"], **k3}
k8 = [r for r in load("pvnp") if r.get("result") and "K8_same_output" in r["result"]]
S["controls"]["K-8"] = {"pass": all(r["result"]["K8_same_output"] for r in k8), "runs": len(k8)}
S["controls"]["listed"] = load("controls")

# ================================================================== H-1'
sys.path.insert(0, str(WORK / "up/3SAT/Scripts")); sys.path.insert(0, str(WORK / "up/3SAT"))
import resolution as RES
import random as _r


def inv(pairs):
    out = []
    for mk, v in pairs:
        out.append([(p + 1, -1 if (v >> p) & 1 else 1) for p in range(mk.bit_length()) if (mk >> p) & 1])
    return out


normc = []
for k in (1, 2, 3):
    for vs in itertools.combinations(range(1, 6), k):
        for sg in itertools.product((1, -1), repeat=k):
            normc.append([(v, s) for v, s in zip(vs, sg)])
img = {}
inj = True; image_ok = True; inv_ok = True
for c in normc:
    b = RES.boundaries({"clauses": [c]})[0]
    if b in img: inj = False
    img[b] = c
    if b[0] == 0 or (b[1] & ~b[0]): image_ok = False
    if inv([b]) != [c]: inv_ok = False
# image is exactly {mask != 0, value subset mask} over n <= 5 with |mask| <= 3
expected_image = {(mk, v) for mk in range(1, 32) if bin(mk).count("1") <= 3 for v in range(32) if not v & ~mk}
lists_inj = True; seen = {}
for c1 in normc:
    for c2 in normc:
        b = tuple(RES.boundaries({"clauses": [c1, c2]}))
        if b in seen and seen[b] != (tuple(map(tuple, c1)), tuple(map(tuple, c2))): lists_inj = False
        seen[b] = (tuple(map(tuple, c1)), tuple(map(tuple, c2)))
reg_inv = all(inv(RES.boundaries({"clauses": [[tuple(t) for t in c] for c in d["clauses"]]})) == [[tuple(t) for t in c] for c in d["clauses"]] for d in I.values())
perm_same = all(len({RES.boundaries({"clauses": [list(p)]})[0] for p in itertools.permutations(c)}) == 1 for c in normc)
errs = []
for c in ([(1, 1), (1, 1), (2, 1)], [(1, 1), (1, -1), (2, 1)]):
    try:
        RES.boundaries({"clauses": [c]}); errs.append("accepted")
    except AssertionError:
        errs.append("AssertionError")
rep = RES.boundaries({"clauses": [[(1, 1), (2, 1), (3, 1)], [(1, 1), (2, 1), (3, 1)]]})
# H-1'd: Appendix Q's n = 10,000 instance, rebuilt with Q's own generator
import ast
src = (WORK / "up/3SAT/Scripts/Q_benchmark.py").read_text()
fn = next(x for x in ast.parse(src).body if isinstance(x, ast.FunctionDef) and x.name == "planted")
ns = {"random": _r}; exec(compile(ast.Module(body=[fn], type_ignores=[]), "Q", "exec"), ns)
dq = ns["planted"](10000, 4.26, 31337 + 10000)
bq = RES.boundaries(dq)
payload_bits = sum(mk.bit_length() + v.bit_length() for mk, v in bq)
nbar = sum(max(p for p, _ in c) for c in dq["clauses"]) / dq["m"]
lo, hi = dq["m"] * nbar / 8, 2 * dq["m"] * nbar / 8
objbytes = sum(sys.getsizeof(mk) + sys.getsizeof(v) for mk, v in bq)
pos_bits = 3 * dq["m"] * math.ceil(math.log2(dq["n"])) + 3 * dq["m"]
S["hypotheses"]["H-1'"] = {
    "a_single_clause_injective_n_le_5": inj, "a_image_mask_nonzero_value_subset": image_ok and set(img) == expected_image,
    "a_inverse_exact": inv_ok, "a_two_clause_lists_injective": lists_inj, "a_registered_instances_inverse_exact": reg_inv,
    "normalized_clauses_tested": len(normc), "two_clause_lists_tested": len(normc) ** 2,
    "b_permutation_invariant": perm_same, "c_repeated_literal": errs[0], "c_complementary_pair": errs[1],
    "c_repeated_clause_kept": len(rep) == 2 and rep[0] == rep[1],
    "d_Q_instance": {"n": dq["n"], "m": dq["m"], "acts": dq["n"] + 1 + 3 * dq["m"], "nbar": round(nbar, 1),
                     "payload_bytes": payload_bits / 8, "predicted_payload_bytes": [lo, hi], "in_range": lo <= payload_bits / 8 <= hi,
                     "python_object_bytes": objbytes, "positional_encoding_bits": pos_bits}}

# ================================================================== per-run index helpers
def c_of(iid, method):
    for r in CR:
        if r["id"] == iid and r["method"] == method:
            return r
    return None


def py_of(iid, method, mode="plain"):
    for r in PR:
        if r["id"] == iid and r["method"] == method and r.get("mode") == mode:
            return r
    return None


def fmt(x):
    if x is None: return "—"
    if isinstance(x, float): return f"{x:.3g}"
    if isinstance(x, int) or (isinstance(x, str) and x.isdigit()):
        v = int(x); return f"{v:,}" if v < 10 ** 15 else f"{v:.3e}"
    return str(x)


def status_cell(r):
    if r is None: return "—"
    c = cls(r)
    return c if c != "EXIT_0" else None


# ================================================================== H-2, H-3, H-4, H-4', H-5
h2 = {"F1_natural_3x7": [], "CE1_3m": [], "floor_all_orders": True, "unsat_empty": True, "floor_violations": []}
for d in I.values():
    for r in CR:
        if r["id"] != d["id"] or not r["method"].startswith("A-COMP") or not r.get("result"):
            continue
        res = r["result"]
        if d["family"] == "F1":
            m = d["params"]["m"]
            if math.ceil((7 / 4) ** m) > res["cubes"]:
                h2["floor_all_orders"] = False; h2["floor_violations"].append(r["id"])
            if r["method"] == "A-COMP@natural":
                h2["F1_natural_3x7"].append([m, res["cubes"], 3 * 7 ** (m - 1)])
        if SAT[d["id"]]["verdict"] == "UNSAT" and res["cubes"] != 0:
            h2["unsat_empty"] = False
    if d["family"] in ("F1", "F2"):
        r = c_of(d["id"], "O-CE1")
        if r and r.get("result"):
            h2["CE1_3m"].append([d["id"], r["result"]["cubes"], 3 ** d["params"]["m"]])
h2["F1_natural_exact"] = all(a == b for _, a, b in h2["F1_natural_3x7"])
h2["CE1_exact"] = all(a == b for _, a, b in h2["CE1_3m"])
S["hypotheses"]["H-2"] = h2

h4 = {"unsat_runs": 0, "unsat_cubes_nonzero": [], "unsat_calls_min": None, "F10": []}
for r in CR:
    if r["method"].startswith("A-COMP") and r.get("result") and SAT[r["id"]]["verdict"] == "UNSAT":
        h4["unsat_runs"] += 1
        if r["result"]["cubes"]: h4["unsat_cubes_nonzero"].append(r["id"])
        h4["unsat_calls_min"] = min(h4["unsat_calls_min"] or 10 ** 18, r["result"]["calls_go"])
for d in I.values():
    if not d["family"].startswith("F10"):
        continue
    row = {"id": d["id"], "n": d["n"], "core_vars": d["meta"]["core_vars"], "aux": len(d["meta"]["aux"])}
    o = ORA.get(d["id"])
    if o:
        row["count_full"] = o["count"]; row["count_proj"] = o.get("count_proj")
    core_tree = None
    for ok in ("sel-first", "sel-last", "closing"):
        r = c_of(d["id"], f"A-COMP@{ok}")
        row[ok] = ({"cubes": r["result"]["cubes"], "calls_go": r["result"]["calls_go"]} if r and r.get("result") else cls(r) if r else None)
    h4["F10"].append(row)
h4["F10a_sel_first_one_cube"] = all(r["sel-first"]["cubes"] == 1 for r in h4["F10"] if r["id"].startswith("F10a") and isinstance(r["sel-first"], dict))
h4["F10a_sel_last_2k"] = all(r["sel-last"]["cubes"] == 2 ** r["core_vars"] for r in h4["F10"] if r["id"].startswith("F10a") and isinstance(r["sel-last"], dict))
h4["registered_sel_last_one_or_two_cubes"] = all(r["sel-last"]["cubes"] <= 2 for r in h4["F10"] if isinstance(r["sel-last"], dict))
h4["F10b_more_than_one_cube"] = {r["id"]: {k: r[k]["cubes"] for k in ("sel-first", "sel-last") if isinstance(r[k], dict)} for r in h4["F10"] if r["id"].startswith("F10b")}
h4["F10_projected_eq_2k"] = all(str(r.get("count_proj")) == str(2 ** r["core_vars"]) for r in h4["F10"] if r.get("count_proj") is not None)
h4["F10b_full_gt_projected"] = {r["id"]: [r.get("count_full"), r.get("count_proj")] for r in h4["F10"] if r["id"].startswith("F10b")}
S["hypotheses"]["H-4"] = h4

h5 = {"runs": 0, "calls_ge_cubes": True, "setops_ge_depthsum": True}
for r in CR:
    if r["method"].startswith("A-COMP") and r.get("result") and r["result"]["cubes"]:
        h5["runs"] += 1; res = r["result"]
        h5["calls_ge_cubes"] &= res["calls_go"] >= res["cubes"]
        h5["setops_ge_depthsum"] &= res["set_element_ops"] >= res["depth_sum"]
S["hypotheses"]["H-5"] = h5
S["hypotheses"]["H-3"] = {"basis": "K-3 transcription agreement", "pass": S["controls"]["K-3"]["pass"], "compared": k3["compared"]}

cl = load("closing")
S["hypotheses"]["H-6"] = {"instances": len(cl), "iterations_equal_formula": sum(1 for r in cl if r["result"] and r["result"]["order_closing_termini_iterations"] == r["result"]["order_closing_predicted"]),
                          "cpu_s_max": max(r["result"]["phases"]["order_closing"]["cpu_s"] for r in cl if r["result"])}

# H-7
h7 = {"unsat_m_ge_2": 0, "closures_positive": 0, "closures_zero": [], "frame_peak": []}
for r in CR:
    if r["method"] == "O-DPLL:all" and r.get("result"):
        res = r["result"]; d = I[r["id"]]
        if SAT[r["id"]]["verdict"] == "UNSAT" and d["m"] >= 2:
            h7["unsat_m_ge_2"] += 1
            if res["ledger"]["closures"] > 0: h7["closures_positive"] += 1
            else: h7["closures_zero"].append(r["id"])
        if d["family"] == "F4":
            h7["frame_peak"].append([r["id"], res["peak_frame_elements"], d["n"] + d["m"], d["n"] * d["m"]])
h7["F4_peak_exceeds_single_container_bounds"] = sum(1 for _, p, b, _ in h7["frame_peak"] if p > b)
h7["F4_instances"] = len(h7["frame_peak"])
h7["F4_max_ratio_to_nm"] = max((p / nm for _, p, _, nm in h7["frame_peak"]), default=None)
h7["discarded_all_zero"] = all(r["result"]["ledger"]["discarded"] == 0 for r in CR if r["method"].startswith("O-DPLL") and r.get("result"))
S["hypotheses"]["H-7"] = {k: v for k, v in h7.items() if k != "frame_peak"}

# H-9, H-10, H-11 from M-PY ledgers and every ENUM
h9 = {"runs": 0, "emitted_eq_count": True}
h10 = {"runs": 0, "emissions_ge_i": True}
for r in PR:
    if r["method"] == "A-PROD" and r.get("mode") == "plain" and r.get("result"):
        led = r["result"]["ledger"]; h9["runs"] += 1
        h9["emitted_eq_count"] &= led["count"]["emitted"] == int(r["result"]["count"])
        for k, v in led.items():
            if k.startswith("nth_native_"):
                i = int(k.split("_")[-1]); h10["runs"] += 1
                h10["emissions_ge_i"] &= v["emitted"] >= i + 1 or v["emitted"] == int(r["result"]["count"])
S["hypotheses"]["H-9"] = h9; S["hypotheses"]["H-10"] = h10
h11 = {"runs": 0, "symbols_eq_count_n": True, "exceptions": []}
for r in CR + PR:
    res = r.get("result") or {}
    if "enum_symbols" in res:
        h11["runs"] += 1
        if res["enum_symbols"] != res["enum_count"] * I[r["id"]]["n"]:
            h11["symbols_eq_count_n"] = False; h11["exceptions"].append(r["id"])
S["hypotheses"]["H-11"] = h11

# H-12, H-13, H-14
prim = load("prim")
S["hypotheses"]["H-12"] = prim[0]["result"] if prim and prim[0].get("result") else None
uses = subprocess.run(["grep", "-rln", "build_solved_state\\|Appendix A\\|relational-lysis-primitive", str(WORK / "up/3SAT")], capture_output=True, text=True).stdout.split()
S["hypotheses"]["H-12_3sat_references_to_primitive_chain"] = [u for u in uses if "/.git/" not in u]
pv = load("pvnp")
h13 = [{"n": r["result"]["n"], "entries": r["result"]["occupancy_entries"], "pred": r["result"]["predicted_entries"], "work": r["result"]["work"],
        "keys": r["result"]["occupancy_keys"], "cpu_s": r["result"]["cpu_s"]} for r in pv if r["kind"] == "h13" and r["mode"] == "plain" and r.get("result")]
tm = {r["result"]["n"]: r["result"]["tracemalloc_peak_live_bytes"] for r in pv if r["kind"] == "h13" and r["mode"] == "tracemalloc" and r.get("result")}
for x in h13: x["tracemalloc_peak"] = tm.get(x["n"])
h13_stop = [{"arg": r["arg"], "class": cls(r)} for r in pv if r["kind"] == "h13" and not r.get("result")]
S["hypotheses"]["H-13"] = {"rows": h13, "entries_eq_2n": all(x["entries"] == x["pred"] for x in h13), "stopped": h13_stop}
h14 = defaultdict(list)
for r in pv:
    if r["kind"].startswith("h14") and r.get("result"):
        res = r["result"]
        key = r["kind"] + ":" + json.dumps(res.get("base", "WORKED"))
        h14[key].append({k: res.get(k) for k in ("b", "decision", "ceiling", "archive_ram", "archive_acts", "model_unit", "model_log", "max_bits", "cpu_s", "work", "occupancy_keys", "K8_same_output")})
    elif r["kind"].startswith("h14"):
        h14[r["kind"] + ":stopped"].append({"arg": r["arg"], "class": cls(r), "maxrss_kib": r["measured"]["maxrss_kib"], "wall_s": r["measured"]["wall_s"]})
for k, rows in h14.items():
    if rows and "model_log" in rows[0] and rows[0]["model_log"] is not None and len(rows) > 2:
        xs = [x["b"] for x in rows]; ys = [x["model_log"] for x in rows]
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        sl = sum((a - mx) * (b - my) for a, b in zip(xs, ys)) / sum((a - mx) ** 2 for a in xs)
        res_ = [b - (my + sl * (a - mx)) for a, b in zip(xs, ys)]
        rows.append({"fit": {"slope_per_b": sl, "max_abs_residual": max(abs(e) for e in res_), "b_range": [min(xs), max(xs)]},
                     "archive_ram_constant": len({x["archive_ram"] for x in rows if "archive_ram" in x}) == 1,
                     "model_unit_constant": len({x["model_unit"] for x in rows if "model_unit" in x}) == 1})
S["hypotheses"]["H-14"] = h14

# ================================================================== cost tables
T = []


def tline(cells):
    T.append("| " + " | ".join(str(c) for c in cells) + " |")


def mc(iid, method, key, sub="unit"):
    r = c_of(iid, method)
    if r is None: return "—"
    if not r.get("result"): return cls(r)
    v = r["result"].get(key)
    if isinstance(v, dict): v = v.get(sub)
    return fmt(v) if v is not None else "NOT_APPLICABLE"


def py_cpu(iid, method, phase):
    r = py_of(iid, method)
    if r is None: return "—"
    if not r.get("result"): return cls(r)
    p = r["result"]["phases"].get(phase)
    return fmt(p["cpu_s"]) if p else "NOT_APPLICABLE"


T.append("## T1. F1, disjoint positive clauses: construction and representation (MODEL-UNIT unless named)\n")
tline(["m", "n", "models", "A-COMP cubes", "A-COMP calls", "A-COMP construct", "A-COMP rep bits", "O-CE1 cubes", "O-CE1 construct+count", "O-BDD final nodes", "O-BDD peak nodes", "O-BDD construct", "O-DPLL search (all)", "O-CNT count", "O-SAT decisions"])
tline(["---:"] * 15)
for m in list(range(1, 13)) + [16, 24, 32, 48, 64]:
    iid = f"F1-m{m}"; d = I[iid]
    tline([m, d["n"], mc(iid, "O-CNT", "count"), mc(iid, "A-COMP@natural", "cubes"), mc(iid, "A-COMP@natural", "calls_go"), mc(iid, "A-COMP@natural", "charge_construct"),
           mc(iid, "A-COMP@natural", "rep_bits"), mc(iid, "O-CE1", "cubes"), mc(iid, "O-CE1", "charge_construct_and_count"), mc(iid, "O-BDD@natural", "final_nodes"),
           mc(iid, "O-BDD@natural", "peak_nodes"), mc(iid, "O-BDD@natural", "charge_construct"), mc(iid, "O-DPLL:all", "charge_search"), mc(iid, "O-CNT", "charge_count"),
           fmt(SAT[iid].get("decisions"))])

T.append("\n## T2. F1: reading tasks, from the constructed object (MODEL-UNIT; MODEL-LOG in brackets)\n")
tline(["m", "A-COMP decide", "A-COMP count", "A-COMP nth-canon ×3", "A-COMP enum", "O-BDD decide", "O-BDD count", "O-BDD nth-canon ×3", "O-BDD enum", "enum symbols"])
tline(["---:"] * 10)
for m in range(1, 13):
    iid = f"F1-m{m}"
    def both(method, key):
        u, l = mc(iid, method, key, "unit"), mc(iid, method, key, "log")
        return f"{u} [{l}]" if u not in ("—", "NOT_APPLICABLE") and not u.isupper() else u
    tline([m, both("A-COMP@natural", "charge_decide"), both("A-COMP@natural", "charge_count"), both("A-COMP@natural", "charge_nth"), both("A-COMP@natural", "charge_enum"),
           both("O-BDD@natural", "charge_decide"), both("O-BDD@natural", "charge_count"), both("O-BDD@natural", "charge_nth"), both("O-BDD@natural", "charge_enum"), mc(iid, "O-BDD@natural", "enum_symbols")])

T.append("\n## T3. F1: M-PY phase CPU seconds (MEASURED), unmodified upstream code\n")
tline(["m", "compose construct", "compose count", "compose enum (with hash)", "produce_first", "produce_count", "produce enum (with hash)", "enumerate_all", "Davis–Putnam", "DPLL-JW", "CDCL"])
tline(["---:"] * 11)
for m in range(1, 9):
    iid = f"F1-m{m}"
    tline([m, py_cpu(iid, "A-COMP@natural", "construct"), py_cpu(iid, "A-COMP@natural", "count"), py_cpu(iid, "A-COMP@natural", "enum"),
           py_cpu(iid, "A-PROD", "decide"), py_cpu(iid, "A-PROD", "count"), py_cpu(iid, "A-PROD", "enum"),
           py_cpu(iid, "A-CL:enumerate_all", "enum"), py_cpu(iid, "A-CL:davis_putnam", "enum"), py_cpu(iid, "A-CL:dpll_jw", "enum"), py_cpu(iid, "A-CL:cdcl", "enum")])

T.append("\n## T4. Orders: A-COMP cubes (M-C), F1 and F12\n")
ords = ["natural", "closing", "reversed", "random1", "random2", "random3", "clause-interleaved"]
tline(["instance"] + ords + ["⌈(7/4)^m⌉", "O-CE1"]); tline(["---"] + ["---:"] * (len(ords) + 2))
for fam in ("F1", "F12"):
    for m in range(1, 9):
        iid = f"{fam}-m{m}"
        tline([iid] + [mc(iid, f"A-COMP@{o}", "cubes") for o in ords] + [math.ceil((7 / 4) ** m), mc(iid, "O-CE1", "cubes")])

T.append("\n## T5. F10: selector position (A-COMP, M-C)\n")
tline(["instance", "n", "core vars", "aux", "models (full)", "models (projected)", "sel-first cubes", "sel-first calls", "sel-last cubes", "sel-last calls", "closing cubes", "closing calls"])
tline(["---"] + ["---:"] * 11)
for r in h4["F10"]:
    g = lambda k, f: (r[k][f] if isinstance(r[k], dict) else r[k])
    tline([r["id"], r["n"], r["core_vars"], r["aux"], fmt(r.get("count_full")), fmt(r.get("count_proj")), fmt(g("sel-first", "cubes")), fmt(g("sel-first", "calls_go")),
           fmt(g("sel-last", "cubes")), fmt(g("sel-last", "calls_go")), fmt(g("closing", "cubes")), fmt(g("closing", "calls_go"))])

T.append("\n## T6. Unsatisfiable families: construction cost of an empty answer\n")
tline(["instance", "n", "m", "A-COMP calls (natural)", "A-COMP construct", "A-PROD closures (M-C)", "A-PROD consultations", "O-BDD peak nodes", "O-SAT decisions", "O-SAT conflicts", "DRAT lines", "DRAT"])
tline(["---"] + ["---:"] * 11)
for iid, d in I.items():
    if d["family"] in ("F8", "F9", "F5") and SAT[iid]["verdict"] == "UNSAT" and (d["family"] != "F8" or d["params"]["graph"] == "archive-mobius" or d["params"]["V"] <= 12):
        dr = SAT[iid].get("drat", {})
        c = c_of(iid, "O-DPLL:all")
        cr = c["result"]["ledger"] if c and c.get("result") else {}
        tline([iid, d["n"], d["m"], mc(iid, "A-COMP@natural", "calls_go"), mc(iid, "A-COMP@natural", "charge_construct"), fmt(cr.get("closures")), fmt(cr.get("consultations")),
               mc(iid, "O-BDD@natural", "peak_nodes"), fmt(SAT[iid].get("decisions")), fmt(SAT[iid].get("conflicts")), fmt(dr.get("proof_lines")), "VERIFIED" if dr.get("verified") else "NOT VERIFIED"])

T.append("\n## T7. F4 random 3-SAT, independent generator, seed 1: M-C, natural order\n")
tline(["d", "n", "verdict", "models", "A-COMP cubes", "A-COMP calls", "A-COMP construct", "O-DPLL closures", "O-DPLL peak frame elements", "n·m", "O-BDD peak / final", "O-SAT decisions"])
tline(["---:"] * 3 + ["---:"] * 9)
for dens in (1, 2, 4, 4.26, 6, 8):
    for n in (10, 16, 20, 24, 30, 40):
        iid = f"F4-genindependent-d{dens}-seed1-n{n}"; d = I[iid]
        c = c_of(iid, "O-DPLL:all"); cr = c["result"] if c and c.get("result") else {}
        tline([dens, n, SAT[iid]["verdict"], mc(iid, "O-CNT", "count"), mc(iid, "A-COMP@natural", "cubes"), mc(iid, "A-COMP@natural", "calls_go"), mc(iid, "A-COMP@natural", "charge_construct"),
               fmt(cr.get("ledger", {}).get("closures")), fmt(cr.get("peak_frame_elements")), d["n"] * d["m"],
               f'{mc(iid, "O-BDD@natural", "peak_nodes")} / {mc(iid, "O-BDD@natural", "final_nodes")}', fmt(SAT[iid].get("decisions"))])

T.append("\n## T8. Peak live and cumulative allocation, M-PY (tracemalloc and shim in separate runs) and M-C, F1\n")
tline(["m", "compose: tracemalloc peak live, construct", "compose: shim cumulative bytes, whole process", "produce: tracemalloc peak live, enum", "produce: shim cumulative", "M-C compose peak live", "M-C compose cumulative", "runner maxrss compose (KiB)"])
tline(["---:"] * 8)
base = next((r["baseline"]["cum_alloc_bytes"] for r in load("controls") if r["control"] == "SHIM-BASELINE"), None)
for m in range(1, 9):
    iid = f"F1-m{m}"
    def tmp(method, phase):
        r = py_of(iid, method, "tracemalloc")
        if not r: return "—"
        if not r.get("result"): return cls(r)
        p = r["result"]["phases"].get(phase); return fmt(p.get("tracemalloc_peak_live_bytes")) if p else "NOT_APPLICABLE"
    def shim(method):
        r = py_of(iid, method, "shim")
        if not r: return "—"
        return fmt(r["shim"]["cum_alloc_bytes"]) if r.get("shim") else cls(r)
    pc = py_of(iid, "A-COMP@natural")
    tline([m, tmp("A-COMP@natural", "construct"), shim("A-COMP@natural"), tmp("A-PROD", "enum"), shim("A-PROD"), mc(iid, "A-COMP@natural", "peak_live_bytes"), mc(iid, "A-COMP@natural", "cum_bytes"),
           fmt(pc["measured"]["maxrss_kib"]) if pc and pc.get("measured") else "—"])
T.append(f"\nShim baseline, empty interpreter: {fmt(base)} bytes cumulative.\n")

# run accounting
acc = Counter()
for r in CR: acc[("M-C", r["method"].split("@")[0], cls(r))] += 1
for r in PR: acc[("M-PY:" + r.get("mode", ""), r["method"].split("@")[0], cls(r))] += 1
S["run_classes"] = {" ".join(k): v for k, v in sorted(acc.items())}
(OUT / "tables.md").write_text("\n".join(T) + "\n")
(OUT / "summary.json").write_text(json.dumps(S, indent=1, default=str))
print(json.dumps({"certification": S["certification"]["by_task_status"], "failures": len(S["certification"]["failures"]), "K-3": {k: v for k, v in S["controls"]["K-3"].items() if k != "mismatch"}, "K-3 mismatches": S["controls"]["K-3"]["mismatch"][:5]}, indent=1))

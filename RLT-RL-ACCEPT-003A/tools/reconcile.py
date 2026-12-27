#!/usr/bin/env python3
"""Correction 003: reconcile an existing replay with the sealed evidence and the registered errata.

usage: reconcile.py REPO REPLAY_OUT REPORT_DIR
Reads REPO/RLT-RL-003A/evidence, REPO/RLT-RL-ACCEPT-003A/errata, REPLAY_OUT/work/out and REPLAY_OUT/compare-strict.json.
Writes only into REPORT_DIR. Last line: RECONCILIATION=RECONCILED | UNRECONCILED | REFUSED.

Every difference is recomputed here, record by record, with the strict comparator's own definitions
(its stored report truncates its lists), and assigned to exactly one registered category:
E-1, E-2, MACHINE_DEPENDENT, H-derived, or UNEXPLAINED. The strict verdict is reported beside, unchanged.
"""
import hashlib, importlib.util, json, sys
from pathlib import Path

sys.dont_write_bytecode = True   # implementation note I-3: importing strict_verify must not write a cache into the checkout
REPO, OUT, REP = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve()
REP.mkdir(parents=True, exist_ok=True)
EV, ER, W = REPO / "RLT-RL-003A/evidence", REPO / "RLT-RL-ACCEPT-003A/errata", OUT / "work/out"
spec = importlib.util.spec_from_file_location("sv", REPO / "RLT-RL-ACCEPT-003A/tools/strict_verify.py")
SV = importlib.util.module_from_spec(spec); spec.loader.exec_module(SV)
LIMIT = SV.LIMIT


def snapshot():
    files = [OUT / "receipt.tsv", OUT / "compare-strict.json"] + sorted(W.glob("*.jsonl")) + [W / "summary.json"]
    return {str(f.relative_to(OUT)): (hashlib.sha256(f.read_bytes()).hexdigest() if f.exists() else None) for f in files}


before = snapshot()
# test-only hook for control RC-11: alter a replay file after the first snapshot; inert unless the variable is set
import os
if os.environ.get("RECONCILE_TEST_MUTATE"):
    with open(os.environ["RECONCILE_TEST_MUTATE"], "a") as _f:
        _f.write("\n")
report = {"replay_out": str(OUT), "inputs_sha256": before, "categories": {}, "unexplained": []}


def done(status):
    after = snapshot()
    if after != before:
        status = "REFUSED"; report["refused"] = "the replay's files changed during reconciliation"
    report["RECONCILIATION"] = status
    (REP / "reconciliation.json").write_text(json.dumps(report, indent=1))
    print(json.dumps({k: v for k, v in report.items() if k not in ("inputs_sha256",)}, indent=1)[:20000])
    print("RECONCILIATION=" + status)
    sys.exit(0)


man = json.loads((ER / "MANIFEST.json").read_text())
for k in ("E-1", "E-2"):
    if hashlib.sha256((ER / man[k]["file"]).read_bytes()).hexdigest() != man[k]["sha256"]:
        report["refused"] = f"erratum {k} does not match its manifest digest"; done("REFUSED")
E1 = {json.loads(l)["id"]: json.loads(l)["result"] for l in open(ER / man["E-1"]["file"])}
E2 = {(r["id"], r["method"], r["mode"]): r for r in (json.loads(l) for l in open(ER / man["E-2"]["file"]))}

strict_line = (OUT / "compare-strict.json").read_text().strip().splitlines()[-1] if (OUT / "compare-strict.json").exists() else "MISSING"
report["strict_verdict_reported"] = strict_line
rc = SV.compare(EV, W, None)
report["strict_verdict_recomputed"] = "VERDICT=" + rc["verdict"]

cat = {"E-1": [], "E-2": [], "MACHINE_DEPENDENT": [], "H-derived": []}
def unexplained(where, why):
    report["unexplained"].append({"where": where, "why": why})


def diff_fields(a, b, drop):
    a, b = SV.strip(a, drop), SV.strip(b, drop)
    out = []
    def walk(x, y, path):
        if isinstance(x, dict) and isinstance(y, dict):
            for k in set(x) | set(y):
                walk(x.get(k, "<absent>"), y.get(k, "<absent>"), path + [k])
        elif x != y:
            out.append(".".join(map(str, path)))
    walk(a, b, [])
    return sorted(out)


recs = {}
md_keys = set()
for name in SV.REQUIRED:
    ra, pa = SV.read(EV / f"{name}.jsonl"); rb, pb = SV.read(W / f"{name}.jsonl")
    if ra is None or rb is None or pa or pb:
        unexplained(name, f"file problems: sealed {pa}, replay {pb}"); continue
    ka = [SV.KEY[name](r) for r in ra]; kb = [SV.KEY[name](r) for r in rb]
    if len(set(ka)) != len(ka) or len(set(kb)) != len(kb):
        unexplained(name, "duplicate keys"); continue
    ia = dict(zip(ka, ra)); ib = dict(zip(kb, rb)); recs[name] = (ia, ib)
    for k in sorted(set(ia) ^ set(ib), key=str):
        if name != "certs":
            unexplained(f"{name} {k}", "missing in replay" if k in ia else "extra in replay")
    for k in sorted(set(ia) & set(ib), key=str):
        a, b = ia[k], ib[k]; ca, cb = SV.cls(a), SV.cls(b)
        if ca != cb:
            if ca in LIMIT or cb in LIMIT or "series stopped" in str(a.get("reason", "")) + str(b.get("reason", "")):
                cat["MACHINE_DEPENDENT"].append({"file": name, "key": list(k) if isinstance(k, tuple) else k, "sealed": ca, "replay": cb})
                md_keys.add((name, k))
            else:
                unexplained(f"{name} {k}", f"class {ca} vs {cb}")
            continue
        d = SV.DROP[name]
        if SV.strip(a, d) == SV.strip(b, d):
            continue
        fields = diff_fields(a, b, d)
        if name == "c" and k[1] == "O-DPLL:first" and fields == ["result.peak_frame_elements"]:
            if k[0] in E1 and b["result"]["peak_frame_elements"] == E1[k[0]]["peak_frame_elements"] and SV.strip(b["result"], set()) == E1[k[0]]:
                cat["E-1"].append(k[0]); continue
            unexplained(f"c {k}", "O-DPLL:first peak differs from the E-1 erratum"); continue
        if name == "py" and k in E2 and fields == ["reason"]:
            ra_, rb_ = a.get("reason", ""), b.get("reason", "")
            if ra_ == "series stopped at " + rb_ or rb_ == "series stopped at " + ra_:
                cat["E-2"].append(list(k)); continue
        unexplained(f"{name} {k}", f"fields differ: {fields[:8]}")

# certificates: rows tied to a run that is machine-dependent are explained; every other difference is not
if "certs" in recs:
    ia, ib = recs["certs"]
    # py keys are (id, method, mode); c keys are (id, method), whose certificates carry mode "c"
    run_md = {(k[0], k[1], k[2]) for (n, k) in md_keys if n == "py"} | {(k[0], k[1], "c") for (n, k) in md_keys if n == "c"}
    for k in sorted(set(ia) | set(ib), key=str):
        a, b = ia.get(k), ib.get(k)
        if a is not None and b is not None and a == b:
            continue
        iid, meter, method, mode, task = k
        if (iid, method, mode) in run_md:
            cat["MACHINE_DEPENDENT"].append({"file": "certs", "key": list(k), "via": "its run is machine-dependent"}); continue
        unexplained(f"certs {k}", "certificate differs, missing or extra")


# summary hypotheses
def finished(name, side):
    ia, ib = recs.get(name, ({}, {}))
    return ia if side == "sealed" else ib


def h3_set(side):
    C, P = finished("c", side), finished("py", side)
    cidx = {(k[0], k[1]) for k, r in C.items() if r.get("result")}
    s = set()
    for k, r in P.items():
        if r.get("mode") == "profile" and r.get("result"):
            m = r["method"] if not r["method"].startswith("A-PROD") else "O-DPLL:all"
            if (r["id"], m) in cidx: s.add(("py",) + k)
        if r.get("mode") == "plain" and r.get("result") and r["method"] == "A-PROD" and (r["id"], "O-DPLL:all") in cidx:
            s.add(("py",) + k)
    return s


def h11_set(side):
    s = set()
    for name in ("c", "py"):
        for k, r in finished(name, side).items():
            if "enum_symbols" in (r.get("result") or {}):
                s.add((name,) + (k if isinstance(k, tuple) else (k,)))
    return s


try:
    HA = json.loads((EV / "summary.json").read_text())["hypotheses"]; HB = json.loads((W / "summary.json").read_text())["hypotheses"]
except Exception as e:
    unexplained("summary", f"unreadable: {type(e).__name__}"); HA = HB = {}
dropH = {"cpu_s", "cpu_s_max", "tracemalloc_peak", "slope_per_b", "max_abs_residual"}
mdset = {(n,) + (k if isinstance(k, tuple) else (k,)) for (n, k) in md_keys}
for h in sorted(set(HA) | set(HB)):
    a, b = SV.strip(HA.get(h), dropH), SV.strip(HB.get(h), dropH)
    if a == b:
        continue
    if h in ("H-3", "H-11") and isinstance(a, dict) and isinstance(b, dict):
        field = "compared" if h == "H-3" else "runs"
        sa, sb = (h3_set if h == "H-3" else h11_set)("sealed"), (h3_set if h == "H-3" else h11_set)("replay")
        rest_equal = {x: y for x, y in a.items() if x != field} == {x: y for x, y in b.items() if x != field}
        sizes_ok = len(sa) == a.get(field) and len(sb) == b.get(field)
        only_md = (sa ^ sb) <= mdset
        if rest_equal and sizes_ok and only_md:
            cat["H-derived"].append({"hypothesis": h, "field": field, "sealed": a.get(field), "replay": b.get(field),
                                     "intersection": len(sa & sb), "one_side_only": len(sa ^ sb), "all_one_side_only_are_machine_dependent": True})
            continue
        unexplained(h, f"rest_equal={rest_equal} sizes_match_reported={sizes_ok} one_side_only_all_machine_dependent={only_md}")
        continue
    if h == "H-14" and isinstance(a, dict) and isinstance(b, dict):
        meas = {"wall_s", "maxrss_kib"}
        sa = {k: v for k, v in a.items() if not k.endswith(":stopped")}; sb = {k: v for k, v in b.items() if not k.endswith(":stopped")}
        sta = {k: SV.strip(v, meas) for k, v in a.items() if k.endswith(":stopped")}; stb = {k: SV.strip(v, meas) for k, v in b.items() if k.endswith(":stopped")}
        if sa == sb and sta == stb:
            cat["H-derived"].append({"hypothesis": h, "field": "stopped entries: wall_s, maxrss_kib (MEASURED)",
                                     "sealed": {k: v for k, v in a.items() if k.endswith(":stopped")}, "replay": {k: v for k, v in b.items() if k.endswith(":stopped")}})
            continue
        unexplained(h, "values differ beyond the MEASURED fields of its stopped entries")
        continue
    unexplained(h, "hypothesis differs")

report["categories"] = {k: {"count": len(v), "items": v} for k, v in cat.items()}
report["counts"] = {k: len(v) for k, v in cat.items()} | {"UNEXPLAINED": len(report["unexplained"])}
done("RECONCILED" if not report["unexplained"] else "UNRECONCILED")

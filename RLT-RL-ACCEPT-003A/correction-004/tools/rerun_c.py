#!/usr/bin/env python3
"""Correction 004: recompute every finished M-C run of the sealed evidence with mc004 (rules R-04, R-05).

usage: rerun_c.py REPO WORK MC004 RUNNER OUTFILE [--ce1-noenum]
Each sealed record of class EXIT_0 is rerun with the same instance, order and environment.
Runs that were TIMEOUT, OOM, BOUNDED or NOT_RUN_PREDICTED stay as sealed and are not rerun.
--only FILE: rerun only the (id, method) pairs listed in FILE (JSON lines); used after attempt 1 (harness defect I-4).
--ce1-noenum: also run O-CE1 without ENUM on every F1/F2 instance whose sealed run had ENUM (control P4-4).
"""
import json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO, WORK, MC, RUNNER, OUTF = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4], Path(sys.argv[5])
NOENUM = "--ce1-noenum" in sys.argv
EV = REPO / "RLT-RL-003A/evidence"
I = {json.loads(l)["id"]: json.loads(l) for l in open(EV / "instances.jsonl")}
CL = {}
for l in open(EV / "closing.jsonl"):
    r = json.loads(l)
    if r.get("result"): CL[r["id"]] = r["result"]["order_value"]
TMP = WORK / "tmp004"; TMP.mkdir(parents=True, exist_ok=True)


def inst(d, key, order):
    # I-4: one path per job; attempt 1 shared a path per (instance, order) and concurrent jobs removed each other's file
    p = TMP / f"{d['id']}.{key}.{os.getpid()}.{time.monotonic_ns()}.inst"
    p.write_text(f"{d['n']} {d['m']}\n" + "".join(" ".join(str(v * s) for v, s in c) + " 0\n" for c in d["clauses"]) + "order " + " ".join(str(v + 1) for v in order) + "\n")
    return p


def config(r):
    d = I[r["id"]]; m = r["method"]; res = r["result"]
    if "@" in m:
        base, ok = m.split("@", 1)
        order = CL[d["id"]] if ok == "closing" else d["orders"][ok]
    else:
        base, ok, order = m, "natural", list(range(d["n"]))
    env = {}
    mode = {"A-COMP": "compose", "O-BDD": "bdd", "O-CE1": "ce1", "O-CNT": "cnt", "O-DPLL:first": "dpll", "O-DPLL:all": "dpll"}[base]
    if mode in ("compose", "bdd", "ce1") and "enum_count" in res: env["MC_ENUM"] = "1"
    if base == "O-DPLL:first": env["MC_STOP"] = "first"
    if base == "O-DPLL:all":
        c = res["enum_count"]
        if c: env["MC_NTH"] = f"0,{c // 2},{max(c - 1, 0)}"
    return mode, ok, order, env


def run_one(job):
    r, variant = job
    d = I[r["id"]]; mode, ok, order, env = config(r)
    if variant == "noenum": env.pop("MC_ENUM", None)
    p = inst(d, ok + ("-ne" if variant == "noenum" else ""), order)
    rj = TMP / f"m-{os.getpid()}-{time.monotonic_ns()}.json"
    q = subprocess.run([RUNNER, "300", "4096", str(rj), "--", MC, mode, str(p)], capture_output=True, text=True, env={**os.environ, **env})
    meas = json.loads(rj.read_text()); rj.unlink(); p.unlink(missing_ok=True)
    res = json.loads(q.stdout.strip().splitlines()[-1]) if meas["class"] == "EXIT_0" else None
    return {"id": r["id"], "method": r["method"], "variant": variant, "rule": "R-04,R-05 (mc004)", "env": env, "measured": meas, "result": res}


sealed = [json.loads(l) for l in open(EV / "c.jsonl")]
jobs = [(r, "sealed-config") for r in sealed if r.get("measured", {}).get("class") == "EXIT_0"]
if "--max-user" in sys.argv:                  # verify004.sh quick mode: only runs whose sealed user time is below the bound
    lim = float(sys.argv[sys.argv.index("--max-user") + 1]); jobs = [j for j in jobs if j[0]["measured"]["user_s"] < lim]
if "--only" in sys.argv:
    want = {tuple(json.loads(l)) for l in open(sys.argv[sys.argv.index("--only") + 1])}
    jobs = [j for j in jobs if (j[0]["id"], j[0]["method"]) in want]
if NOENUM:
    jobs = [(r, "noenum") for r in sealed if r["method"] == "O-CE1" and r.get("result") and "enum_count" in r["result"] and I[r["id"]]["family"] in ("F1", "F2")]
with ThreadPoolExecutor(2) as ex, open(OUTF, "w") as f:
    for rec in ex.map(run_one, jobs):
        f.write(json.dumps(rec, separators=(",", ":")) + "\n")
print(json.dumps({"rerun": len(jobs), "out": str(OUTF)}))

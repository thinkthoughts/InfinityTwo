#!/usr/bin/env python3
"""Correction 004: rerun every finished A-COMP and A-PROD plain M-PY run with mpy_child004 (rules R-01, R-02).

usage: rerun_py.py REPO WORK RUNNER OUTFILE
Same instance, order, ranks and MPY_ENUM setting as the sealed record; same runner limits (300 s, 4096 MiB).
"""
import json, os, subprocess, sys, time
from pathlib import Path
REPO, WORK, RUNNER, OUTF = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], Path(sys.argv[4])
EV = REPO / "RLT-RL-003A/evidence"; CHILD = Path(__file__).with_name("mpy_child004.py")
TMP = WORK / "tmp004"; TMP.mkdir(parents=True, exist_ok=True)
recs = [json.loads(l) for l in open(EV / "py.jsonl")]
jobs = [r for r in recs if r.get("mode") == "plain" and r.get("measured", {}).get("class") == "EXIT_0"
        and (r["method"].startswith("A-COMP@") or r["method"] == "A-PROD")]
if "--max-user" in sys.argv:                  # verify004.sh quick mode
    lim = float(sys.argv[sys.argv.index("--max-user") + 1]); jobs = [r for r in jobs if r["measured"]["user_s"] < lim]
with open(OUTF, "w") as f:
    for r in jobs:
        res = r["result"]; env = {"MPY_ENUM": "1"} if "enum_count" in res else {}
        if r["method"] == "A-PROD":
            c = int(res["count"]); ranks = f"0,{c // 2},{c - 1}" if c else ""
            args = [res["id"], "prod", "plain", "natural", ranks]
        else:
            args = [res["id"], "comp", "plain", r["method"].split("@", 1)[1]]
        rj = TMP / f"p-{time.monotonic_ns()}.json"
        q = subprocess.run([RUNNER, "300", "4096", str(rj), "--", sys.executable, "-I", str(CHILD), str(WORK / "up"), str(EV / "instances.jsonl")] + args,
                           capture_output=True, text=True, env={**os.environ, **env})
        meas = json.loads(rj.read_text()); rj.unlink()
        out = json.loads(q.stdout.strip().splitlines()[-1]) if meas["class"] == "EXIT_0" else None
        f.write(json.dumps({"id": r["id"], "method": r["method"], "mode": "plain", "rule": "R-01,R-02 (mpy_child004)", "env": env, "measured": meas, "result": out}, separators=(",", ":")) + "\n")
print(json.dumps({"rerun": len(jobs), "out": str(OUTF)}))

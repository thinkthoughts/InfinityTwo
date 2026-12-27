#!/usr/bin/env python3
"""Correction 003: re-derive erratum E-1 with an independent build of the candidate's sealed mc.c.

usage: rederive_e1.py REPO REPLAY_OUT REPORT_DIR MC_BINARY  -> last line E1_REDERIVED=SAME|DIFFERENT
Requires, for all 414 instances: the fresh binary's O-DPLL:first result equals the erratum and the replay's record.
"""
import json, os, subprocess, sys
from pathlib import Path
REPO, OUT, REP, MC = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), Path(sys.argv[3]).resolve(), sys.argv[4]
ER = REPO / "RLT-RL-ACCEPT-003A/errata/E-1-dpll-first.jsonl"
I = [json.loads(l) for l in open(REPO / "RLT-RL-003A/evidence/instances.jsonl")]
E1 = {json.loads(l)["id"]: json.loads(l)["result"] for l in open(ER)}
RP = {}
for l in open(OUT / "work/out/c.jsonl"):
    r = json.loads(l)
    if r["method"] == "O-DPLL:first": RP[r["id"]] = r.get("result")
tmp = REP / "e1-inst"; tmp.mkdir(parents=True, exist_ok=True)
bad_er, bad_rp = [], []
with open(REP / "e1-rederived.jsonl", "w") as f:
    for d in I:
        p = tmp / f"{d['id']}.inst"
        p.write_text(f"{d['n']} {d['m']}\n" + "".join(" ".join(str(v * s) for v, s in c) + " 0\n" for c in d["clauses"]) + "order " + " ".join(str(v + 1) for v in range(d["n"])) + "\n")
        r = json.loads(subprocess.run([MC, "dpll", str(p)], capture_output=True, text=True, env={**os.environ, "MC_STOP": "first"}).stdout)
        p.unlink()
        f.write(json.dumps({"id": d["id"], "result": r}, separators=(",", ":")) + "\n")
        if r != E1.get(d["id"]): bad_er.append(d["id"])
        if r != RP.get(d["id"]): bad_rp.append(d["id"])
tmp.rmdir()
rep = {"instances": len(I), "differs_from_erratum": bad_er[:20], "n_differs_from_erratum": len(bad_er), "differs_from_replay": bad_rp[:20], "n_differs_from_replay": len(bad_rp)}
(REP / "e1-rederivation.json").write_text(json.dumps(rep, indent=1)); print(json.dumps(rep))
print("E1_REDERIVED=" + ("SAME" if not bad_er and not bad_rp else "DIFFERENT"))

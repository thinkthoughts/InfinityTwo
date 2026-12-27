#!/usr/bin/env python3
"""Correction 005, rule V-R1: derive the full and quick rosters from the sealed evidence of candidate 8a02d03.

usage: make_rosters.py REPO OUTDIR
full:  c004            every sealed M-C record of class EXIT_0, key (id, method)
       c004-ce1-noenum O-CE1 records with ENUM on F1 and F2 instances, key (id, method, "noenum")
       py004           sealed plain A-COMP@* and A-PROD records of class EXIT_0, key (id, method)
       pvnp_ast        sealed h14-read records, key (base name, b)
quick: the same, with c004 restricted to sealed user_s < 1 and py004 to sealed user_s < 0.5
Output keys are sorted; the JSON is written with sorted keys and fixed separators, so the digest is stable.
"""
import json, sys
from pathlib import Path
REPO, OUT = Path(sys.argv[1]), Path(sys.argv[2])
EV = REPO / "RLT-RL-003A/evidence"
load = lambda p: [json.loads(l) for l in open(p)]
inst = {r["id"]: r for r in load(EV / "instances.jsonl")}
c = [r for r in load(EV / "c.jsonl") if r.get("measured", {}).get("class") == "EXIT_0"]
ne = [r for r in load(EV / "c.jsonl") if r["method"] == "O-CE1" and r.get("result") and "enum_count" in r["result"] and inst[r["id"]]["family"] in ("F1", "F2")]
py = [r for r in load(EV / "py.jsonl") if r.get("mode") == "plain" and r.get("measured", {}).get("class") == "EXIT_0"
      and (r["method"].startswith("A-COMP@") or r["method"] == "A-PROD")]
BASES = {(-7, -3, -2, 5, 8): "WORKED", (10, -8, -3, 2, 1): "SECOND"}
ast = [r["result"] for r in load(EV / "pvnp.jsonl") if r.get("kind") == "h14-read"]
def roster(lc, lp):
    return {"c004.jsonl": sorted([r["id"], r["method"]] for r in c if r["measured"]["user_s"] < lc),
            "c004-ce1-noenum.jsonl": sorted([r["id"], r["method"], "noenum"] for r in ne),
            "py004.jsonl": sorted([r["id"], r["method"]] for r in py if r["measured"]["user_s"] < lp),
            "pvnp_ast.jsonl": sorted([BASES[tuple(r["base"])], r["b"]] for r in ast)}
for name, lc, lp in (("full", float("inf"), float("inf")), ("quick", 1.0, 0.5)):
    r = roster(lc, lp)
    (OUT / f"{name}.json").write_text(json.dumps({"roster": name, "candidate": "8a02d03d1263282fca0ff7a45af7e63d76fcbbb6", "files": r}, sort_keys=True, separators=(",", ":")) + "\n")
    print(name, {k: len(v) for k, v in r.items()})

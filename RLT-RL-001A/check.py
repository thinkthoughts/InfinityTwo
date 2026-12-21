"""Compare an acceptance run with the sealed developer evidence. Machine-dependent values (times, timeouts, bytes) are not compared.

    python3 -I check.py classes|probes|comparators|replay OUT_DIR EVIDENCE_DIR"""
import json, sys
from pathlib import Path
kind, out, ev = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]); L = lambda p: json.loads(Path(p).read_text()); bad = []

if kind == "classes":
    for w in ("upstream", "candidate"):
        a, b = (({r["fault"]: {p: v["class"] for p, v in r["protocols"].items()} for r in L(d / f"fault-classes-{w}.json")["faults"]}) for d in (out, ev))
        bad += [f"{w} F.{k}: {a.get(k)} recorded {b[k]}" for k in b if a.get(k) != b[k]]
elif kind == "probes":
    for w in ("upstream", "candidate"):
        a, b = L(out / f"probes-{w}.json")["probes"], L(ev / f"probes-{w}.json")["probes"]
        bad += [f"{w} {k}: reproduced {a[k]['reproduced']} recorded {b[k]['reproduced']}" for k in b if a[k]["reproduced"] != b[k]["reproduced"]]
        a, b = L(out / f"found-later-{w}.json")["checks"], L(ev / f"found-later-{w}.json")["checks"]; bad += [f"{w} {k} differs" for k in b if a[k] != b[k]]
elif kind == "comparators":
    a, b = L(out / "comparators.json"), L(ev / "comparators.json"); A = {(c["M"], c["k"]): c["methods"] for c in a["cells"]}
    for c in b["cells"]:
        for n, m in c["methods"].items():
            x = A[(c["M"], c["k"])][n]
            if "DIFFERS" in (x["status"], m["status"]): bad.append(f"{c['M']},{c['k']} {n}: output differs")
            for f in ("ram_ops", "word_ops"):
                if x.get(f) is not None and m.get(f) is not None and x[f] != m[f]: bad.append(f"{c['M']},{c['k']} {n} {f}: {x[f]} recorded {m[f]}")
    if not a["ram_counterexamples"] or not a["N-2_detected"]: bad.append("no counterexample cell, or N-2 missed")
elif kind == "replay":
    a, b = L(out / "replay" / "summary.json"), L(ev / "replay" / "summary.json")
    for mod, m in a["modules"].items():
        r = b["modules"][mod]
        if m["export_sha256"] != r["export_sha256"]: bad.append(f"{mod}: another export")
        for n, t in r["targets"].items():
            x = m["targets"].get(n, {})
            if x.get("statement_closure_sha256") != t["statement_closure_sha256"] or x.get("axioms") != t["axioms"]: bad.append(f"{n}: statement or axioms differ")
            for e, o in x.get("outcome", {}).items():
                if o["local"] != "NOT_RUN" and o != t["outcome"][e]: bad.append(f"{n} {e}: {o} recorded {t['outcome'][e]}")
print("\n".join(bad) or f"{kind}: as recorded"); sys.exit(1 if bad else 0)

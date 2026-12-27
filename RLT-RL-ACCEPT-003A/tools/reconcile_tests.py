#!/usr/bin/env python3
"""Correction 003 controls RC-0 ... RC-11 for reconcile.py.  usage: reconcile_tests.py REPO SCRATCH -> last line RECONCILE_TESTS=PASS|FAIL"""
import copy, json, os, shutil, subprocess, sys
from pathlib import Path

REPO, SCR = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
EV, ER, H = REPO / "RLT-RL-003A/evidence", REPO / "RLT-RL-ACCEPT-003A/errata", REPO / "RLT-RL-ACCEPT-003A/tools"
E1 = {json.loads(l)["id"]: json.loads(l)["result"] for l in open(ER / "E-1-dpll-first.jsonl")}
E2 = {(r["id"], r["method"], r["mode"]): r["uninterrupted_reason"] for r in (json.loads(l) for l in open(ER / "E-2-series-stop-reason.jsonl"))}


def L(p): return [json.loads(l) for l in open(p)]
def W(p, rs): p.write_text("".join(json.dumps(r, separators=(",", ":")) + "\n" for r in rs))


def synth(name):
    """A replay as an uninterrupted run with the sealed source would write it: the sealed evidence with the errata applied."""
    o = SCR / name; shutil.rmtree(o, ignore_errors=True); w = o / "work/out"
    shutil.copytree(EV, w, ignore=shutil.ignore_patterns("superseded"))
    c = L(w / "c.jsonl")
    for r in c:
        if r["method"] == "O-DPLL:first": r["result"] = copy.deepcopy(E1[r["id"]])
    W(w / "c.jsonl", c)
    p = L(w / "py.jsonl")
    for r in p:
        k = (r["id"], r["method"], r.get("mode"))
        if k in E2: r["reason"] = E2[k]
    W(w / "py.jsonl", p)
    (o / "receipt.tsv").write_text("synthetic\n")
    return o


def finish(o):
    cs = subprocess.run(["python3", "-I", str(H / "strict_verify.py"), str(EV), str(o / "work/out")], capture_output=True, text=True).stdout
    (o / "compare-strict.json").write_text(cs)
    return cs.strip().splitlines()[-1]


def rec(o, env=None):
    p = subprocess.run(["python3", "-I", str(H / "reconcile.py"), str(REPO), str(o), str(o / "recon")], capture_output=True, text=True, env={**os.environ, **(env or {})})
    last = p.stdout.strip().splitlines()[-1] if p.stdout.strip() else "NO_RESULT " + p.stderr[-300:]
    r = json.loads((o / "recon/reconciliation.json").read_text()) if (o / "recon/reconciliation.json").exists() else {}
    return last, r


rows = []
def put(tid, ok, **kw): rows.append({"test": tid, "pass": bool(ok), **kw})

o = synth("rc0"); sv = finish(o); last, r = rec(o)
put("RC-0 errata applied exactly", last == "RECONCILIATION=RECONCILED" and r["counts"]["E-1"] == 414 and r["counts"]["E-2"] == 4 and r["counts"]["UNEXPLAINED"] == 0,
    strict=sv, result=last, counts=r.get("counts"))

o = synth("rc1"); c = L(o / "work/out/c.jsonl"); i = next(i for i, x in enumerate(c) if x["method"] == "O-DPLL:first")
sealed_peak = next(x for x in L(EV / "c.jsonl") if x["id"] == c[i]["id"] and x["method"] == "O-DPLL:first")["result"]["peak_frame_elements"]
v = E1[c[i]["id"]]["peak_frame_elements"] + 1
if v == sealed_peak: v += 1                       # a perturbation that differs from both the erratum and the sealed value
c[i]["result"]["peak_frame_elements"] = v; W(o / "work/out/c.jsonl", c); finish(o); last, r = rec(o)
put("RC-1 peak differs from both the erratum and the sealed value", last == "RECONCILIATION=UNRECONCILED", result=last, unexplained=r.get("unexplained", [])[:2])

o = synth("rc2"); c = L(o / "work/out/c.jsonl"); i = next(i for i, x in enumerate(c) if x["method"] == "O-DPLL:first")
c[i]["result"]["ledger"]["consultations"] += 1; W(o / "work/out/c.jsonl", c); finish(o); last, r = rec(o)
put("RC-2 O-DPLL:first ledger field also differs", last == "RECONCILIATION=UNRECONCILED", result=last, unexplained=r.get("unexplained", [])[:2])

o = synth("rc3"); p = L(o / "work/out/py.jsonl"); i = next(i for i, x in enumerate(p) if "series stopped" in x.get("reason", "") and (x["id"], x["method"], x.get("mode")) not in E2)
p[i]["reason"] = "series stopped at F9-invented"; W(o / "work/out/py.jsonl", p); finish(o); last, r = rec(o)
put("RC-3 reason difference outside the doubled-prefix rule", last == "RECONCILIATION=UNRECONCILED", result=last, unexplained=r.get("unexplained", [])[:2])

o = synth("rc4"); c = L(o / "work/out/c.jsonl"); i = next(i for i, x in enumerate(c) if x["method"] == "O-DPLL:all" and x.get("result"))
c[i]["result"]["peak_frame_elements"] += 3; W(o / "work/out/c.jsonl", c); finish(o); last, r = rec(o)
put("RC-4 peak difference on O-DPLL:all", last == "RECONCILIATION=UNRECONCILED", result=last, unexplained=r.get("unexplained", [])[:2])

o = synth("rc5"); p = L(o / "work/out/py.jsonl")
C = {(x["id"], x["method"]) for x in L(o / "work/out/c.jsonl") if x.get("result")}
i = next(i for i, x in enumerate(p) if x.get("mode") == "profile" and x.get("result") and "enum_symbols" in x["result"] and (x["id"], x["method"]) in C)
victim = (p[i]["id"], p[i]["method"], p[i]["mode"]); p[i]["measured"]["class"] = "TIMEOUT"; p[i]["result"] = None; W(o / "work/out/py.jsonl", p)
S = json.loads((o / "work/out/summary.json").read_text()); S["hypotheses"]["H-3"]["compared"] -= 1; S["hypotheses"]["H-11"]["runs"] -= 1
(o / "work/out/summary.json").write_text(json.dumps(S)); finish(o); last, r = rec(o)
put("RC-5 tracing run timed out, H-3 and H-11 moved by it", last == "RECONCILIATION=RECONCILED" and r["counts"]["MACHINE_DEPENDENT"] == 1 and r["counts"]["H-derived"] == 2,
    victim=victim, result=last, counts=r.get("counts"))

o = synth("rc6"); S = json.loads((o / "work/out/summary.json").read_text()); S["hypotheses"]["H-11"]["runs"] += 1
(o / "work/out/summary.json").write_text(json.dumps(S)); finish(o); last, r = rec(o)
put("RC-6 H-11 difference the intersection cannot explain", last == "RECONCILIATION=UNRECONCILED", result=last, unexplained=r.get("unexplained", [])[:2])

o = synth("rc7"); S = json.loads((o / "work/out/summary.json").read_text()); k = next(k for k in S["hypotheses"]["H-14"] if k.startswith("h14-read"))
S["hypotheses"]["H-14"][k][0]["model_log"] += 1; (o / "work/out/summary.json").write_text(json.dumps(S)); finish(o); last, r = rec(o)
put("RC-7 H-14 model_log changed", last == "RECONCILIATION=UNRECONCILED", result=last, unexplained=r.get("unexplained", [])[:2])

o = synth("rc8"); S = json.loads((o / "work/out/summary.json").read_text())
for e in S["hypotheses"]["H-14"]["h14-unary:stopped"]: e["wall_s"] += 9.5; e["maxrss_kib"] += 1234
(o / "work/out/summary.json").write_text(json.dumps(S)); finish(o); last, r = rec(o)
put("RC-8 H-14 MEASURED fields of its stopped entry changed", last == "RECONCILIATION=RECONCILED" and r["counts"]["H-derived"] == 1, result=last, counts=r.get("counts"))

o = synth("rc9"); p = L(o / "work/out/py.jsonl"); del p[200]; W(o / "work/out/py.jsonl", p); finish(o); last, r = rec(o)
put("RC-9 a record deleted", last == "RECONCILIATION=UNRECONCILED", result=last, unexplained=r.get("unexplained", [])[:2])

o = synth("rc10"); cs = L(o / "work/out/certs.jsonl"); cs[0]["status"] = "CERT_FAIL"; W(o / "work/out/certs.jsonl", cs); finish(o); last, r = rec(o)
put("RC-10 a certificate status changed", last == "RECONCILIATION=UNRECONCILED", result=last, unexplained=r.get("unexplained", [])[:2])

o = synth("rc11"); finish(o); last, r = rec(o, {"RECONCILE_TEST_MUTATE": str(o / "work/out/oracle.jsonl")})
put("RC-11 replay modified during reconciliation", last == "RECONCILIATION=REFUSED", result=last, refused=r.get("refused"))

for x in SCR.glob("rc*"): shutil.rmtree(x, ignore_errors=True)
print(json.dumps(rows, indent=1))
print("RECONCILE_TESTS=" + ("PASS" if all(x["pass"] for x in rows) else "FAIL"))

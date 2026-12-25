#!/usr/bin/env python3
"""Correction 001 tests CT-1 ... CT-8.  usage: correction_tests.py REPO SCRATCH  -> last line CORRECTION_TESTS=PASS|FAIL"""
import json, os, shutil, subprocess, sys
from pathlib import Path

REPO, SCR = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
EV = REPO / "RLT-RL-003A/evidence"; T = REPO / "RLT-RL-003A"; H = REPO / "RLT-RL-ACCEPT-003A"
CAND = "8a02d03d1263282fca0ff7a45af7e63d76fcbbb6"
ACC = subprocess.run(["git", "-C", str(REPO), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()


def setup(name):
    out = SCR / name; shutil.rmtree(out, ignore_errors=True)
    w = out / "work"; (w / "inst").mkdir(parents=True); (w / "out").mkdir()
    shutil.copy(EV / "instances.jsonl", w / "inst" / "instances.jsonl")
    rc(out)                                                    # first call: writes PROVENANCE.json on an empty out
    for f in ("c", "py", "oracle", "sat", "closing"):
        shutil.copy(EV / f"{f}.jsonl", w / "out" / f"{f}.jsonl")
    return out


def rc(out):
    p = subprocess.run(["python3", "-I", str(H / "tools/resume_check.py"), str(out), str(out / "work"), str(T), ACC, CAND], capture_output=True, text=True)
    return p.returncode, p.stdout.strip().splitlines()[-1] if p.stdout.strip() else p.stderr[-200:]


def lines(p): return p.read_text().splitlines()
def write(p, L, nl=True): p.write_text("\n".join(L) + ("\n" if nl else ""))


def qcount(out, why_sub):
    n = 0
    for f in (out / "quarantine").glob("*.jsonl"):
        n += sum(1 for l in open(f) if why_sub in json.loads(l)["reason"])
    return n


rows = []
def record(cid, ok, **kw):
    rows.append({"test": cid, "pass": bool(ok), **kw})

# CT-0: untouched copy resumes, nothing quarantined except the always-recomputed stages
o = setup("ct0"); code, last = rc(o)
record("CT-0 untouched", code == 0 and qcount(o, "duplicate") == 0 and qcount(o, "truncated") == 0, exit=code, last=last)
# CT-1: final c.jsonl line cut
o = setup("ct1"); p = o / "work/out/c.jsonl"; L = lines(p); n0 = len(L); L[-1] = L[-1][:40]; write(p, L, nl=False)
code, last = rc(o); record("CT-1 final line cut", code == 0 and len(lines(p)) == n0 - 1 and (qcount(o, "truncated") + qcount(o, "newline")) == 1, exit=code, last=last)
# CT-2: middle py.jsonl line cut
o = setup("ct2"); p = o / "work/out/py.jsonl"; L = lines(p); L[50] = L[50][:30]; write(p, L)
code, last = rc(o); record("CT-2 middle line cut", code == 1 and "RESUME_REFUSED" in last, exit=code, last=last)
# CT-3: invented id
o = setup("ct3"); p = o / "work/out/c.jsonl"; L = lines(p); r = json.loads(L[10]); r["id"] = "F99-invented"; L[10] = json.dumps(r); write(p, L)
code, last = rc(o); record("CT-3 invented id", code == 0 and qcount(o, "not an instance") == 1, exit=code, last=last)
# CT-4: EXIT_0 without result
o = setup("ct4"); p = o / "work/out/py.jsonl"; L = lines(p)
i = next(i for i, l in enumerate(L) if json.loads(l).get("measured", {}).get("class") == "EXIT_0")
r = json.loads(L[i]); r.pop("result"); L[i] = json.dumps(r); write(p, L)
code, last = rc(o); record("CT-4 finished run without result", code == 0 and qcount(o, "without a result") == 1, exit=code, last=last)
# CT-5: duplicated record
o = setup("ct5"); p = o / "work/out/c.jsonl"; L = lines(p); L.insert(5, L[5]); write(p, L)
code, last = rc(o); record("CT-5 duplicate", code == 0 and qcount(o, "duplicate key") == 2, exit=code, last=last)
# CT-6: provenance naming another tool digest
o = setup("ct6"); pf = o / "work/out/PROVENANCE.json"; pv = json.loads(pf.read_text()); k = next(iter(pv["tools"])); pv["tools"][k] = "0" * 64; pf.write_text(json.dumps(pv))
code, last = rc(o); record("CT-6 foreign provenance", code == 1 and "provenance differs" in last, exit=code, last=last)
# CT-7: python.lock naming another interpreter; any stage after preflight must fail
o = SCR / "ct7"; shutil.rmtree(o, ignore_errors=True); o.mkdir()
(o / "python.lock").write_text("path /nonexistent/python3\nexecutable /nonexistent/python3.13\nversion 3.13.0\n")
p = subprocess.run(["sh", str(H / "accept.sh"), str(o), "seal"], capture_output=True, text=True)
record("CT-7 interpreter lock", (o / "seal.result").read_text().strip() == "FAILED" and "differs from python.lock" in (o / "seal.log").read_text(), result=(o / "seal.result").read_text().strip())
# CT-8: receipt on the developer evidence treated as a replay
o = SCR / "ct8"; shutil.rmtree(o, ignore_errors=True); (o / "work").mkdir(parents=True)
shutil.copytree(EV, o / "work/out", ignore=shutil.ignore_patterns("superseded"))
cmpout = subprocess.run(["python3", "-I", str(H / "tools/strict_verify.py"), str(EV), str(o / "work/out")], capture_output=True, text=True).stdout
(o / "compare-strict.json").write_text(cmpout)
(o / "k7.result").write_text("SAME\n")                  # K-7 is a stage; supply its result as a run would
subprocess.run(["python3", "-I", str(H / "tools/receipt.py"), str(o), CAND, ACC, "preflight", "seal", "k7", "bookkeeping"], capture_output=True, text=True)
rj = json.loads((o / "receipt.json").read_text())
ok = (rj["REPRODUCTION"]["status"] == "SAME" and rj["ANSWER_CORRECTNESS"]["status"] == "CERTIFIED"
      and rj["CONTROL_COMPLETENESS"]["status"] == "INCOMPLETE_AS_REGISTERED"
      and rj["CONTROL_COMPLETENESS"]["withdrawn"] == ["K-1 M-C"] and rj["CONTROL_COMPLETENESS"]["not_run"] == ["K-2 M-PY", "K-5 M-PY", "K-5 T"] and rj["BOOKKEEPING"]["status"] == "BLOCKED"
      and rj["AUTHOR_SPECIFICATIONS"]["status"] == "OPEN" and len(rj["AUTHOR_SPECIFICATIONS"]["items"]) == 11 and rj["ACCEPTANCE"] == "NOT_SAME")
record("CT-8 receipt sections", ok, reproduction=rj["REPRODUCTION"]["status"], correctness=rj["ANSWER_CORRECTNESS"]["status"],
       controls=rj["CONTROL_COMPLETENESS"]["status"], controls_halves=rj["CONTROL_COMPLETENESS"].get("halves"), bookkeeping=rj["BOOKKEEPING"]["status"],
       authors=len(rj["AUTHOR_SPECIFICATIONS"]["items"]), acceptance=rj["ACCEPTANCE"])
print(json.dumps(rows, indent=1))
print("CORRECTION_TESTS=" + ("PASS" if all(r["pass"] for r in rows) else "FAIL"))

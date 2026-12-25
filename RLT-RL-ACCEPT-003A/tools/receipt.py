#!/usr/bin/env python3
"""Correction 001 D-1: the five-section acceptance receipt.

usage: receipt.py OUT CANDIDATE ACCEPTANCE_COMMIT STAGES...  -> OUT/receipt.json, OUT/receipt.tsv; last line ACCEPTANCE=...
"""
import json, sys
from collections import Counter
from pathlib import Path

OUT = Path(sys.argv[1]); CAND, ACC = sys.argv[2], sys.argv[3]; STAGES = sys.argv[4:]
W = OUT / "work" / "out"


def rd(p, default=None):
    try:
        return Path(p).read_text().strip()
    except Exception:
        return default


def jl(p):
    try:
        return [json.loads(l) for l in open(p)]
    except Exception:
        return None


stages = {s: rd(OUT / f"{s}.result", "NOT_RUN") for s in STAGES}

# REPRODUCTION
cmp = rd(OUT / "compare-strict.json")
if cmp:
    verdict = cmp.splitlines()[-1].replace("VERDICT=", "")
    try:
        rep = json.loads(cmp[: cmp.rindex("}") + 1])
        files = {k: {x: v.get(x) for x in ("verdict", "same", "different", "machine_dependent", "interpreter_dependent", "n_missing", "n_extra")}
                 for k, v in rep.items() if isinstance(v, dict) and "verdict" in v}
    except Exception:
        files = {}
    reproduction = {"status": verdict, "files": files}
else:
    reproduction = {"status": "NOT_RUN"}

# ANSWER_CORRECTNESS: the replay's own certificates
certs = jl(W / "certs.jsonl")
if certs is None:
    correctness = {"status": "NOT_RUN"}
else:
    st = Counter(c["status"] for c in certs)
    bad = {k: v for k, v in st.items() if k not in ("CERT_OK", "MODELS_OK", "AGREEMENT", "SINGLE_METHOD")}
    correctness = {"status": "FAILURES" if bad else "CERTIFIED", "certified": st.get("CERT_OK", 0),
                   "native_order_models_checked": st.get("MODELS_OK", 0),
                   "agreement_only_not_certified": st.get("AGREEMENT", 0) + st.get("SINGLE_METHOD", 0),
                   "single_method": st.get("SINGLE_METHOD", 0), "failures": bad}

# CONTROL_COMPLETENESS: registered controls counted once (CONTROLS.md)
ctl = jl(W / "controls.jsonl")
summ = None
try:
    summ = json.loads((W / "summary.json").read_text())
except Exception:
    pass
if ctl is None or summ is None:
    controls = {"status": "NOT_RUN"}
else:
    def rec(name, **kw):
        rs = [r for r in ctl if r["control"] == name and all(r.get(k) == v for k, v in kw.items())]
        return "PASSED" if rs and all(r["pass"] for r in rs) else ("FAILED" if rs else "MISSING")
    k1 = [r for r in ctl if r["control"] == "K-1"]
    halves = {
        "K-1 M-PY": "PASSED" if len(k1) == 3 and all(r["pass"] for r in k1) else ("FAILED" if k1 else "MISSING"),
        "K-1 M-C": "WITHDRAWN",
        "K-2 M-C": rec("K-2"), "K-2 M-PY": "NOT_RUN",
        "K-3": "PASSED" if summ["controls"]["K-3"]["pass"] else "FAILED",
        "K-4 word": rec("K-4-word"), "K-4 log M-C": rec("K-4-log-mc"), "K-4 log CInt": rec("K-4-log-cint"),
        "K-5 C": rec("K-5"), "K-5 T": "NOT_RUN", "K-5 M-PY": "NOT_RUN",
        "K-6": "PASSED" if len([r for r in ctl if r["control"] == "K-6"]) == 3 and rec("K-6") == "PASSED" else rec("K-6"),
        "K-7": "PASSED" if stages.get("k7") == "SAME" else ("FAILED" if stages.get("k7") not in (None, "NOT_RUN") else "MISSING"),
        "K-8": "PASSED" if summ["controls"]["K-8"]["pass"] else "FAILED",
        "K-9": rec("K-9"), "K-10": rec("K-10"), "K-11": rec("K-11"), "K-12": rec("K-12"),
    }
    vals = set(halves.values())
    status = "FAILED" if vals & {"FAILED", "MISSING"} else ("INCOMPLETE_AS_REGISTERED" if vals & {"WITHDRAWN", "NOT_RUN"} else "COMPLETE")
    controls = {"status": status, "halves": halves,
                "withdrawn": sorted(k for k, v in halves.items() if v == "WITHDRAWN"),
                "not_run": sorted(k for k, v in halves.items() if v == "NOT_RUN")}

# BOOKKEEPING
v = rd(OUT / "bookkeeping-verdict.txt")
if v is None:
    book = {"status": "BLOCKED", "note": "no verdict file; written only by the acceptor"}
else:
    first = v.splitlines()[0].strip() if v else ""
    book = {"status": "AGREED_WITH_NOTES" if first.startswith("AGREED WITH NOTES") else "AGREED" if first.startswith("AGREED")
            else "OBJECTION" if first.startswith("OBJECTION") else "UNREADABLE", "first_line": first}

# AUTHOR_SPECIFICATIONS
specs = {"S-1": "cost model of the descent", "S-2": "rule for asserting the order of mediation", "S-3": "further relations (better boundaries) and their computation",
         "S-4": "flat lighthouse family or shared structure", "S-5": "intended readings of count and i-th model", "S-6": "binary composition of two boundaries",
         "S-7": "representation and cost of magnitudes (pvnp)", "S-8": "manuscripts and theorem numbers",
         "D-1": "manuscript mapping (RLT-RL-002)", "D-2": "primitive draft for Appendix O (RLT-RL-002)", "D-4": "manuscript mapping (RLT-RL-002)"}
authors = {"status": "OPEN", "items": {k: {"state": "OPEN", "what": v} for k, v in specs.items()}}

required_stages = [s for s in STAGES if s != "bookkeeping"]
stages_ok = all(stages[s] == "SAME" for s in required_stages)
ok = (stages_ok and reproduction["status"] == "SAME" and correctness["status"] == "CERTIFIED"
      and controls["status"] in ("INCOMPLETE_AS_REGISTERED", "COMPLETE") and book["status"] in ("AGREED", "AGREED_WITH_NOTES"))
doc = {"candidate": CAND, "acceptance_commit": ACC, "stages": stages,
       "REPRODUCTION": reproduction, "ANSWER_CORRECTNESS": correctness, "CONTROL_COMPLETENESS": controls,
       "BOOKKEEPING": book, "AUTHOR_SPECIFICATIONS": authors,
       "ACCEPTANCE": "SAME" if ok else "NOT_SAME",
       "acceptance_definition": "Correction 001 D-1: REPRODUCTION SAME, ANSWER_CORRECTNESS CERTIFIED, no executed control failing, BOOKKEEPING AGREED; "
                                "control incompleteness and open author specifications are reported beside the verdict"}
(OUT / "receipt.json").write_text(json.dumps(doc, indent=1))
L = [f"candidate\t{CAND}", f"acceptance_commit\t{ACC}", "", "stage\tresult"] + [f"{s}\t{r}" for s, r in stages.items()] + [""]
L += [f"REPRODUCTION\t{reproduction['status']}"]
L += [f"  {k}\t{v.get('verdict')}\tsame {v.get('same')}\tdifferent {v.get('different')}\tmachine {v.get('machine_dependent')}\tinterpreter {v.get('interpreter_dependent')}" for k, v in reproduction.get("files", {}).items()]
L += [f"ANSWER_CORRECTNESS\t{correctness['status']}" + (f"\tcertified {correctness['certified']}\tagreement-only {correctness['agreement_only_not_certified']}\tfailures {sum(correctness['failures'].values())}" if "certified" in correctness else "")]
L += [f"CONTROL_COMPLETENESS\t{controls['status']}"] + ([f"  {k}\t{v}" for k, v in controls["halves"].items()] if "halves" in controls else [])
L += [f"BOOKKEEPING\t{book['status']}"]
L += [f"AUTHOR_SPECIFICATIONS\t{authors['status']}\t" + ", ".join(authors["items"])]
L += ["", f"ACCEPTANCE\t{doc['ACCEPTANCE']}"]
(OUT / "receipt.tsv").write_text("\n".join(L) + "\n")
print("\n".join(L))
print(f"ACCEPTANCE={doc['ACCEPTANCE']}")

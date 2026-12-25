#!/usr/bin/env python3
"""Correction 001 D-2: validate logged records before the sealed run_all.py reuses them.

usage: resume_check.py OUT WORK TOOLS_DIR ACCEPTANCE_COMMIT CANDIDATE
Exit 0: resume may proceed (quarantined records will be rerun). Exit 1: resume refused; start a fresh OUT.
"""
import hashlib, json, os, sys, time
from collections import Counter
from pathlib import Path

OUT, W, T = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
ACC, CAND = sys.argv[4], sys.argv[5]
O = W / "out"; Q = OUT / "quarantine"
O.mkdir(parents=True, exist_ok=True)
stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
report = {"time": stamp, "quarantined": [], "refused": None}


def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def provenance():
    files = sorted(list((T / "tools").glob("*.py")) + list((T / "c").glob("*.c")))
    return {"acceptance_commit": ACC, "candidate": CAND,
            "tools": {f"{f.parent.name}/{f.name}": sha(f) for f in files},
            "instances_sha256": sha(W / "inst" / "instances.jsonl"),
            "python_executable": os.path.realpath(sys.executable), "python_version": sys.version.split()[0]}


def refuse(why):
    report["refused"] = why
    (OUT / "resume-check.json").write_text(json.dumps(report, indent=1))
    print("RESUME_REFUSED: " + why); sys.exit(1)


def quarantine(name, lines, why):
    if not lines:
        return
    Q.mkdir(parents=True, exist_ok=True)
    with open(Q / f"{name}.{stamp}.jsonl", "a") as f:
        for l in lines:
            f.write(json.dumps({"reason": why, "line": l}) + "\n")
    report["quarantined"].append({"file": name, "reason": why, "count": len(lines)})


# 1. provenance
pv = provenance(); pf = O / "PROVENANCE.json"
if pf.exists():
    old = json.loads(pf.read_text())
    if old != pv:
        diff = sorted(k for k in set(old) | set(pv) if old.get(k) != pv.get(k))
        refuse(f"provenance differs from the run being resumed: {diff}")
else:
    if any(O.glob("*.jsonl")):
        refuse("records exist without PROVENANCE.json: they were not written by this procedure")
    pf.write_text(json.dumps(pv, indent=1))

inst = {json.loads(l)["id"]: json.loads(l) for l in open(W / "inst" / "instances.jsonl")}

# 7 (addendum). oracle, sat and closing are recomputed in full by every run_all invocation and appended:
# set the previous copies aside so a resume does not duplicate them.
for name in ("oracle", "sat", "closing"):
    p = O / f"{name}.jsonl"
    if p.exists():
        quarantine(name, p.read_text().splitlines(), "recomputed in full by every run invocation (Correction 001 addendum)")
        p.unlink()

MEAS = {"EXIT_0", "EXIT_N", "TIMEOUT", "OOM", "SIGNAL", "OTHER"}
LOGGED = {"BOUNDED", "NOT_RUN_PREDICTED"}
MODES = {"plain", "profile", "lines", "tracemalloc", "shim"}


def valid_method(name, m):
    if name == "c":
        return m in ("O-CNT", "O-CE1", "O-DPLL:first", "O-DPLL:all") or m.startswith("A-COMP@") or m.startswith("O-BDD@")
    return m == "A-PROD" or m.startswith("A-COMP@") or m.startswith("A-CL:")


for name in ("c", "py"):
    p = O / f"{name}.jsonl"
    if not p.exists():
        continue
    raw = p.read_bytes(); text = raw.decode("utf-8", errors="replace")
    lines = text.split("\n")
    if lines and lines[-1] == "":
        lines = lines[:-1]
    keep, bad = [], {}
    # 2. parsing: only the final line may be cut (interrupted write)
    recs = []
    for i, l in enumerate(lines):
        try:
            recs.append((l, json.loads(l)))
        except Exception:
            if i == len(lines) - 1:
                bad.setdefault("final line truncated or unparseable", []).append(l)
            else:
                refuse(f"{name}.jsonl line {i + 1} does not parse and is not the final line")
    if raw and not raw.endswith(b"\n") and recs and recs[-1][0] == lines[-1]:
        bad.setdefault("final line has no newline (interrupted write)", []).append(recs.pop()[0])
    # 5. duplicates
    key = (lambda r: (r.get("id"), r.get("method"))) if name == "c" else (lambda r: (r.get("id"), r.get("method"), r.get("mode")))
    counts = Counter(key(r) for _, r in recs)
    for l, r in recs:
        why = None
        if counts[key(r)] > 1:
            why = "duplicate key"
        elif r.get("id") not in inst:                                   # 3. membership
            why = "id is not an instance of this run"
        elif not valid_method(name, r.get("method", "")) or (name == "py" and r.get("mode") not in MODES):
            why = "unknown method or mode"
        else:                                                           # 4. shape
            c = r.get("measured", {}).get("class") if "measured" in r else r.get("class")
            if "measured" in r and c not in MEAS:
                why = f"unknown measured class {c!r}"
            elif "measured" not in r and c not in LOGGED:
                why = f"unknown logged class {c!r}"
            elif c == "EXIT_0":
                res = r.get("result")
                if not isinstance(res, dict):
                    why = "finished run without a result object"
                elif "n" in res and res["n"] != inst[r["id"]]["n"]:
                    why = "result n differs from the instance"
                elif name == "py" and res.get("id") not in (None, r["id"]):
                    why = "result id differs from the record"
            elif c == "NOT_RUN_PREDICTED" and "predictor" not in r:
                why = "NOT_RUN_PREDICTED without its predictor"
            elif c == "BOUNDED" and "reason" not in r:
                why = "BOUNDED without its reason"
        if why:
            bad.setdefault(why, []).append(l)
        else:
            keep.append(l)
    for why, ls in bad.items():
        quarantine(name, ls, why)
    if bad:
        tmp = p.with_suffix(".jsonl.tmp"); tmp.write_text("".join(l + "\n" for l in keep)); os.replace(tmp, p)
    report[name] = {"kept": len(keep), "quarantined": sum(len(v) for v in bad.values())}

(OUT / "resume-check.json").write_text(json.dumps(report, indent=1))
print(json.dumps({k: v for k, v in report.items() if k != "time"}))
print("RESUME_OK")

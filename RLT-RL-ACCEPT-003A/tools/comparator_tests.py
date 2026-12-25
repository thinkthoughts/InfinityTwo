#!/usr/bin/env python3
"""Adversarial tests of both replay comparators: the sealed RLT-RL-003A/tools/verify.py and strict_verify.py.

usage: comparator_tests.py REPO SCRATCH  -> prints a JSON table and STRICT_TESTS=PASS|FAIL
Each test builds a 'replay' directory from a copy of the sealed evidence, applies one defect, and runs both.
The strict comparator must report SAME on the unaltered copy and never SAME on any defect.
The sealed comparator's verdicts are recorded as they come, as findings about it; it is not changed.
"""
import json, shutil, subprocess, sys
from pathlib import Path

REPO, SCR = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
EV = REPO / "RLT-RL-003A/evidence"
OLD = REPO / "RLT-RL-003A/tools/verify.py"
NEW = REPO / "RLT-RL-ACCEPT-003A/tools/strict_verify.py"


def fresh(name):
    d = SCR / name
    shutil.rmtree(d, ignore_errors=True); shutil.copytree(EV, d, ignore=shutil.ignore_patterns("superseded"))
    return d


def lines(p): return p.read_text().splitlines()
def write(p, L): p.write_text("\n".join(L) + "\n")


def first_index(L, pred):
    for i, l in enumerate(L):
        if pred(json.loads(l)): return i
    raise LookupError


def t_identical(d): pass
def t_delete_record(d):
    p = d / "c.jsonl"; L = lines(p); del L[len(L) // 2]; write(p, L)
def t_truncate_last(d):
    p = d / "py.jsonl"; b = p.read_bytes().rstrip(b"\n"); p.write_bytes(b[: len(b) - 40])
def t_truncate_middle(d):
    p = d / "oracle.jsonl"; L = lines(p); L[100] = L[100][: len(L[100]) // 2]; write(p, L)
def t_delete_file(d):
    (d / "prim.jsonl").unlink()
def t_empty_file(d):
    (d / "pvnp.jsonl").write_text("")
def t_duplicate_shadow(d):
    """an altered copy placed BEFORE the original: a last-wins dictionary keeps the original and hides it"""
    p = d / "c.jsonl"; L = lines(p)
    i = first_index(L, lambda r: r["method"].startswith("A-COMP") and r.get("result"))
    r = json.loads(L[i]); r["result"]["cubes"] += 7; L.insert(i, json.dumps(r, separators=(",", ":"))); write(p, L)
def t_timeout_substitution(d):
    """a finished run replaced by a TIMEOUT: its result silently absent"""
    p = d / "c.jsonl"; L = lines(p)
    i = first_index(L, lambda r: r["method"] == "O-BDD@natural" and r.get("result"))
    r = json.loads(L[i]); r["measured"]["class"] = "TIMEOUT"; r["result"] = None; L[i] = json.dumps(r, separators=(",", ":")); write(p, L)
def t_series_stop_substitution(d):
    p = d / "py.jsonl"; L = lines(p)
    i = first_index(L, lambda r: r.get("mode") == "plain" and r["method"] == "A-PROD" and r.get("result"))
    r = json.loads(L[i]); L[i] = json.dumps({"id": r["id"], "method": r["method"], "mode": "plain", "class": "BOUNDED", "reason": "series stopped at X"}); write(p, L)
def t_remove_summary(d):
    (d / "summary.json").unlink()
def t_alter_cert(d):
    p = d / "certs.jsonl"; L = lines(p); r = json.loads(L[0]); r["status"] = "CERT_FAIL"; L[0] = json.dumps(r); write(p, L)
def t_alter_value(d):
    p = d / "c.jsonl"; L = lines(p)
    i = first_index(L, lambda r: r["method"] == "O-CNT" and r.get("result"))
    r = json.loads(L[i]); r["result"]["count"] = str(int(r["result"]["count"]) + 1); L[i] = json.dumps(r, separators=(",", ":")); write(p, L)
def t_extra_record(d):
    p = d / "sat.jsonl"; L = lines(p); r = json.loads(L[0]); r["id"] = "F99-invented"; L.append(json.dumps(r)); write(p, L)
def t_empty_dir(d):
    shutil.rmtree(d); d.mkdir()


TESTS = [t_identical, t_delete_record, t_truncate_last, t_truncate_middle, t_delete_file, t_empty_file, t_duplicate_shadow,
         t_timeout_substitution, t_series_stop_substitution, t_remove_summary, t_alter_cert, t_alter_value, t_extra_record, t_empty_dir]


def run(tool, d, strict):
    args = ["python3", "-I", str(tool), str(EV), str(d)]
    p = subprocess.run(args, capture_output=True, text=True)
    last = (p.stdout.strip().splitlines() or [""])[-1]
    if strict:
        return last.replace("VERDICT=", "") if last.startswith("VERDICT=") else f"NO_VERDICT(exit {p.returncode})"
    return last.replace("VERIFY=", "") if last.startswith("VERIFY=") else f"NO_VERDICT(exit {p.returncode})"


rows, ok = [], True
for t in TESTS:
    d = fresh(t.__name__); t(d)
    old, new = run(OLD, d, False), run(NEW, d, True)
    expect = "SAME" if t is t_identical else "not SAME"
    passed = (new == "SAME") if t is t_identical else (new != "SAME")
    ok &= passed
    rows.append({"test": t.__name__[2:], "doc": (t.__doc__ or "").strip(), "sealed_verify_py": old, "strict_verify_py": new, "strict_expected": expect, "strict_pass": passed})
    shutil.rmtree(d, ignore_errors=True)
print(json.dumps(rows, indent=1))
print("STRICT_TESTS=" + ("PASS" if ok else "FAIL"))

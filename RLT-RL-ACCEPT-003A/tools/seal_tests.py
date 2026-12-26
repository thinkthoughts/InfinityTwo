#!/usr/bin/env python3
"""Correction 002 negative controls ST-0 ... ST-7 for seal_check.py, on fresh local clones of REPO at HEAD.

usage: seal_tests.py REPO SCRATCH CANDIDATE BASE  -> last line SEAL_TESTS=PASS|FAIL
"""
import json, shutil, subprocess, sys
from pathlib import Path

REPO, SCR = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
CAND, BASE = sys.argv[3], sys.argv[4]
HEAD = subprocess.run(["git", "-C", str(REPO), "rev-parse", "HEAD"], capture_output=True, text=True, check=True).stdout.strip()
CHECK = Path(__file__).resolve().parent / "seal_check.py"
SPECS = [f"RLT-RL-001E={BASE}", f"RLT-RL-002={BASE}", f"RLT-RL-ACCEPT-002={BASE}", f"RLT-RL-003A={CAND}", f"RLT-RL-ACCEPT-003A={HEAD}"]
PYC = "RLT-RL-003A/tools/__pycache__/pvnp_prim.cpython-313.pyc"


def clone(name):
    d = SCR / name
    shutil.rmtree(d, ignore_errors=True)
    subprocess.run(["git", "clone", "-q", str(REPO), str(d)], check=True)
    subprocess.run(["git", "-C", str(d), "checkout", "-q", "--detach", HEAD], check=True)
    return d


def check(d, extra=()):
    p = subprocess.run(["python3", "-I", str(CHECK), str(d), *SPECS, *extra], capture_output=True, text=True)
    out = p.stdout
    verdict = out.strip().splitlines()[-1] if out.strip() else "NO_VERDICT"
    rep = json.loads(out[: out.rindex("}") + 1]) if "}" in out else {}
    return verdict, rep


def kinds(rep, folder):
    return [x["kind"] for x in rep.get(folder, {}).get("problems", [])]


rows = []
def rec(tid, ok, **kw):
    rows.append({"test": tid, "pass": bool(ok), **kw})

d = clone("st0"); v, r = check(d)
ex = r.get("RLT-RL-003A", {}).get("excluded_generated", [])
rec("ST-0 untouched fresh clone", v == "SEAL=SAME" and ex == [{"path": "tools/__pycache__/pvnp_prim.cpython-313.pyc", "present": False}], verdict=v, excluded=ex)

d = clone("st1"); (d / "RLT-RL-003A/evidence/c.jsonl").unlink(); v, r = check(d)
rec("ST-1 required file deleted", v == "SEAL=DIFFERENT" and "missing" in kinds(r, "RLT-RL-003A"), verdict=v, problems=kinds(r, "RLT-RL-003A"))

d = clone("st2"); p = d / "RLT-RL-003A/RESULTS.md"; b = bytearray(p.read_bytes()); b[100] ^= 1; p.write_bytes(bytes(b)); v, r = check(d)
rec("ST-2 one byte altered", v == "SEAL=DIFFERENT" and any(k.startswith("altered") for k in kinds(r, "RLT-RL-003A")), verdict=v, problems=kinds(r, "RLT-RL-003A"))

d = clone("st3"); p = d / "RLT-RL-003A/SHA256SUMS"; L = p.read_text().splitlines(); L[0] = ("0" if L[0][0] != "0" else "1") + L[0][1:]; p.write_text("\n".join(L) + "\n"); v, r = check(d)
rec("ST-3 manifest hash altered", v == "SEAL=DIFFERENT" and "manifest differs from REF" in kinds(r, "RLT-RL-003A"), verdict=v, problems=kinds(r, "RLT-RL-003A"))

d = clone("st4"); (d / "RLT-RL-003A/evidence/extra.jsonl").write_text("{}\n"); v, r = check(d)
rec("ST-4 stray file added", v == "SEAL=DIFFERENT" and "stray file (untracked, not generated)" in kinds(r, "RLT-RL-003A"), verdict=v, problems=kinds(r, "RLT-RL-003A"))

d = clone("st5"); (d / PYC).parent.mkdir(parents=True, exist_ok=True); (d / PYC).write_bytes(b"arbitrary"); v, r = check(d)
g = r.get("RLT-RL-003A", {})
rec("ST-5 generated cache present, arbitrary content", v == "SEAL=SAME" and g.get("generated_present_unread") == ["tools/__pycache__/pvnp_prim.cpython-313.pyc"]
    and g.get("excluded_generated") == [{"path": "tools/__pycache__/pvnp_prim.cpython-313.pyc", "present": True}], verdict=v)

d = clone("st6"); (d / "RLT-RL-002/RESULTS.md").unlink(); v, r = check(d)
rec("ST-6 earlier sealed folder file deleted", v == "SEAL=DIFFERENT" and "missing" in kinds(r, "RLT-RL-002"), verdict=v, problems=kinds(r, "RLT-RL-002"))

d = clone("st7"); p = d / "RLT-RL-003A/SHA256SUMS"; p.write_text(p.read_text() + "0" * 64 + "  ./evidence/not-tracked.jsonl\n")
v, r = check(d, ("--skip-identity", "RLT-RL-003A"))
rec("ST-7 untracked manifest entry outside the generated pattern", v == "SEAL=DIFFERENT" and "untracked entry outside the registered generated pattern" in kinds(r, "RLT-RL-003A"),
    verdict=v, problems=kinds(r, "RLT-RL-003A"))

for x in SCR.glob("st*"):
    shutil.rmtree(x, ignore_errors=True)
print(json.dumps(rows, indent=1))
print("SEAL_TESTS=" + ("PASS" if all(r["pass"] for r in rows) else "FAIL"))

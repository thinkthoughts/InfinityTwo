"""Independent check for one program: run it from a fresh extraction of the pinned archive and compare with its published log,
by the rules of 002A (replay_lib.py). Prints RESULT <verdict>; exits 0 for IDENTICAL or EQUIVALENT."""
import sys, tarfile, tempfile, subprocess, os
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); import replay_lib as R
tar, kind, prog = sys.argv[1:4]
with tempfile.TemporaryDirectory() as t:
    root = Path(t) / "a"; tarfile.open(tar).extractall(root, filter="data")
    try:
        r = subprocess.run([sys.executable, "-I", str(root / "Scripts" / f"{prog}.py")], cwd=t, env=R.ENV, capture_output=True, text=True, timeout=R.TIMEOUT.get(prog, 1800)); code, so, se = r.returncode, r.stdout, r.stderr
    except subprocess.TimeoutExpired: code, so, se = "TIMEOUT", "", ""
    j = R.judge_one(kind, root, prog, so, code, 0, se)
print(f"first difference: {j['first_difference']}" if j["first_difference"] else "no difference")
print(f"RESULT {j['verdict']}" + (f" ({j['rule']})" if j.get("rule") else ""))
sys.exit(0 if j["verdict"] in ("IDENTICAL", "EQUIVALENT") else 1)

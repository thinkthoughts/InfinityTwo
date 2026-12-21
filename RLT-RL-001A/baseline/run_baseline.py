"""Replay the pinned upstream archive and compare it with its published logs (RLT-RL-001A, B-1 to B-3).

    python3 -I run_baseline.py SOURCE_TREE OUT_DIR [--skip-h] [--python EXE]

SOURCE_TREE is a checkout of the pinned revision; nothing is written into it. OUT_DIR receives stdout, stderr,
hashes, environment.json and result.json. Exits 0 only when every registered expectation holds."""
import argparse, hashlib, json, os, platform, re, subprocess, sys, time
from pathlib import Path

COMMIT = "b79c4275c2fe1aa81ced189aba3a7786e02d363b"
COUNTS = {"A_withdrawal": 52, "B_advection": 20, "C_wave": 36, "D_elliptic": 19, "E_heat": 24, "F_viscous": 21,
          "G_challenge": 30, "J_worked_examples": 32, "H_mutation_audit": 25}
sha = lambda b: hashlib.sha256(b).hexdigest()
HERE = Path(__file__).resolve().parent


def check_sources(src: Path, only: str = "") -> list[str]:
    """Every tracked upstream file against the registered digests. Returns the problems."""
    want = dict(reversed(l.split("  ", 1)) for l in (HERE / "SOURCE-SHA256SUMS").read_text().splitlines())
    bad = []
    for name, d in want.items():
        if not name.startswith(only): continue
        p = src / name
        if not p.is_file(): bad.append(f"missing {name}")
        elif sha(p.read_bytes()) != d: bad.append(f"changed {name}")
    return bad


def judge(name: str, rc: int, out: bytes, published: bytes) -> dict:
    t = out.decode()
    n_pass, n_fail = len(re.findall(r"^  \[PASS\] ", t, re.M)), len(re.findall(r"^  \[FAIL\] ", t, re.M))
    r = {"program": name, "exit": rc, "pass": n_pass, "fail": n_fail, "registered_pass": COUNTS[name],
         "stdout_sha256": sha(out), "published_sha256": sha(published), "log_identical": out == published}
    r["ok"] = rc == 0 and n_pass == COUNTS[name] and n_fail == 0 and r["log_identical"]
    return r


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--skip-h", action="store_true"); ap.add_argument("--candidate", action="store_true", help="a corrected tree: only the published logs must be the upstream files"); ap.add_argument("--python", default=sys.executable)
    a = ap.parse_args(); src, out = Path(a.src).resolve(), Path(a.out).resolve(); out.mkdir(parents=True, exist_ok=True)
    bad = check_sources(src, "Experiment Logs/" if a.candidate else "")
    ver = subprocess.run([a.python, "-c", "import platform;print(platform.python_implementation(),platform.python_version())"], capture_output=True, text=True).stdout.strip()
    env = {"upstream_commit": COMMIT, "tree_under_test": "candidate" if a.candidate else "upstream", "python": ver, "platform": platform.platform(), "machine": platform.machine(), "cpus": os.cpu_count(),
           "libc": " ".join(platform.libc_ver()), "source_problems": bad, "started_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}
    (out / "environment.json").write_text(json.dumps(env, indent=1) + "\n")
    rows = []
    for name in COUNTS:
        if name.startswith("H_") and a.skip_h: continue
        t0 = time.time()
        p = subprocess.run([a.python, "-I", "-B", str(src / "Scripts" / f"{name}.py")], cwd=out, capture_output=True)
        (out / f"{name}.stdout.log").write_bytes(p.stdout); (out / f"{name}.stderr.log").write_bytes(p.stderr)
        r = judge(name, p.returncode, p.stdout, (src / "Experiment Logs" / f"{name}.log").read_bytes())
        r["seconds"] = round(time.time() - t0, 1); r["stderr_bytes"] = len(p.stderr); rows.append(r)
        print(f"{name:20s} exit {r['exit']}  {r['pass']:3d}/{r['registered_pass']} PASS  {r['fail']} FAIL  log {'identical' if r['log_identical'] else 'DIFFERS'}  {r['seconds']}s", flush=True)
    h = (out / "H_mutation_audit.stdout.log").read_text() if not a.skip_h else ""
    res = {"format": "rlt-rl-001a/baseline/1", "source_problems": bad, "programs": rows, "checks_pass": sum(r["pass"] for r in rows),
           "faults_caught": None if a.skip_h else len(re.findall(r"-> caught$", h, re.M)),
           "faults_missed": None if a.skip_h else len(re.findall(r"-> (?:MISSED|NOT APPLIED)$", h, re.M))}
    want = 259 if not a.skip_h else 234
    res["ok"] = not bad and all(r["ok"] for r in rows) and res["checks_pass"] == want and (a.skip_h or (res["faults_caught"], res["faults_missed"]) == (65, 0))
    (out / "result.json").write_text(json.dumps(res, indent=1) + "\n")
    print(f"checks {res['checks_pass']}/{want}, faults caught {res['faults_caught']}, sources {'as registered' if not bad else bad} -> {'REPRODUCED' if res['ok'] else 'NOT REPRODUCED'}")
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())

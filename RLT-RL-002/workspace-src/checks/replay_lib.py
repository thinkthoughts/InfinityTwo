"""002A replay: run each program of an archive from a clean copy of its pin and compare with the published log.

    python3 -I replay.py ARCHIVE_REPO PIN KIND OUT_DIR [PROGRAM ...]
KIND: 3sat | pvnp | primitive. Writes OUT_DIR/<program>.out, .err and replay.json. Never writes inside ARCHIVE_REPO."""
import hashlib, json, os, platform, re, subprocess, sys, tarfile, io, time
from pathlib import Path
ENV = {"PATH": "/usr/bin:/bin:/usr/local/bin", "LC_ALL": "C.UTF-8", "LANG": "C.UTF-8", "TZ": "UTC", "PYTHONHASHSEED": "0", "PYTHONDONTWRITEBYTECODE": "1", "HOME": "/tmp"}
PROMPT = re.compile(r"^\(base\) \S+@\S+ .*% ")
TIMEOUT = {"H_mutation_audit": 7200}


def checkout(repo, pin, dest):
    blob = subprocess.run(["git", "-C", repo, "archive", pin], capture_output=True, check=True).stdout
    tarfile.open(fileobj=io.BytesIO(blob)).extractall(dest, filter="data")
    return hashlib.sha256(blob).hexdigest()


def programs(kind, root):
    if kind == "primitive": return sorted(p.stem for p in (root / "Scripts").glob("Appendix *.py"))
    if kind == "pvnp": return [p.stem for p in sorted((root / "Scripts").glob("[A-E]_*.py"))]
    order = [p.stem for p in sorted((root / "Scripts").glob("[A-Z]_*.py"))]
    return [p for p in order if p != "H_mutation_audit"] + ["H_mutation_audit"]


def log_for(kind, root, prog):
    d = root / "Experiment Logs"
    if kind == "primitive": return d / f"{prog}.log"
    if kind == "pvnp": return d / f"{prog}.log"
    return d / f"{prog.split('_')[0]}.log"


def expected(kind, root, prog):
    text = log_for(kind, root, prog).read_text(errors="replace")
    if kind != "primitive": return text
    src = (root / "Scripts" / f"{prog}.py").read_text(errors="replace")
    assert text.startswith(src[:2000]), "log does not begin with the script"
    sess = text[len(src):] if text.startswith(src) else text[text.index(src[-200:]) + 200:]
    lines = sess.splitlines(keepends=True); out, on, wrapped = [], False, False
    for l in lines:                                  # program output: between the first prompt that runs it and the next prompt
        if PROMPT.match(l):
            if on: break
            on = "python" in l; wrapped = on and not l.rstrip().endswith('.py"'); continue
        if on and wrapped:                           # the terminal wrapped the command line; its rest is not output
            wrapped = not l.rstrip().endswith('.py"'); continue
        if on: out.append(l)
    return "".join(out)


SECONDS = re.compile(r"\b\d+\.\d{3}\s*$")      # registered rule "timings": a trailing wall-clock figure in seconds


def equivalent(a, b):
    """Lines that differ only in a trailing seconds figure. Returns the rule that applied, or None."""
    if len(a) != len(b): return None
    diff = [(x, y) for x, y in zip(a, b) if x != y]
    if diff and all(SECONDS.search(x) and SECONDS.search(y) and SECONDS.sub("<s>", x) == SECONDS.sub("<s>", y) for x, y in diff): return f"timings ({len(diff)} lines)"
    return None


def judge_one(kind, work, p, so, code, wall, se):
    try: exp = expected(kind, work, p); exp_err = None
    except Exception as e: exp, exp_err = None, f"{type(e).__name__}: {e}"
    rule = None
    if exp is None: v, first = "NO_EXPECTATION", exp_err
    elif code == "TIMEOUT": v, first = "TIMEOUT", None
    elif so == exp: v, first = ("IDENTICAL" if code == 0 else "FAILED"), None
    else:
        a, b = exp.splitlines(), so.splitlines(); i = next((i for i in range(max(len(a), len(b))) if (a[i:i+1] != b[i:i+1])), None)
        first = dict(line=i + 1, published=a[i] if i < len(a) else None, replay=b[i] if i < len(b) else None, published_lines=len(a), replay_lines=len(b))
        rule = equivalent(a, b)
        v = "FAILED" if code != 0 else "EQUIVALENT" if rule else "DIFFERENT"
    return dict(verdict=v, rule=rule, exit=code, wall_s=wall, out_sha256=hashlib.sha256(so.encode()).hexdigest(), expected_sha256=hashlib.sha256(exp.encode()).hexdigest() if exp else None, first_difference=first, stderr_tail=se[-400:])


def rejudge(out):
    out = Path(out); d = json.load(open(out / "replay.json"))
    for p, r in d["programs"].items():
        d["programs"][p] = judge_one(d["archive"], out / "checkout", p, (out / f"{p}.out").read_text(), r["exit"], r["wall_s"], (out / f"{p}.err").read_text())
        print(f"{p:24} {d['programs'][p]['verdict']:15} {d['programs'][p]['rule'] or ''}")
    json.dump(d, open(out / "replay.json", "w"), indent=1)


def main():
    if sys.argv[1] == "judge": return rejudge(sys.argv[2])
    repo, pin, kind, out = sys.argv[1], sys.argv[2], sys.argv[3], Path(sys.argv[4]).resolve()
    out.mkdir(parents=True); work = out / "checkout"; tar_sha = checkout(repo, pin, work)
    progs = sys.argv[5:] or programs(kind, work); rows = {}
    for p in progs:
        t0 = time.time()
        try:
            r = subprocess.run([sys.executable, "-I", str(work / "Scripts" / f"{p}.py")], cwd="/tmp", env=ENV, capture_output=True, text=True, timeout=TIMEOUT.get(p, 1800))
            code, so, se = r.returncode, r.stdout, r.stderr
        except subprocess.TimeoutExpired as e:
            code, so, se = "TIMEOUT", (e.stdout or b"").decode(errors="replace") if isinstance(e.stdout, bytes) else (e.stdout or ""), ""
        wall = round(time.time() - t0, 1); (out / f"{p}.out").write_text(so); (out / f"{p}.err").write_text(se)
        rows[p] = judge_one(kind, work, p, so, code, wall, se)
        v = rows[p]["verdict"]
        print(f"{p:24} {v:15} exit {code} {wall}s", flush=True)
    files_after = subprocess.run(["git", "-C", repo, "status", "--porcelain"], capture_output=True, text=True).stdout
    json.dump(dict(format="rlt-rl-002/replay/1", archive=kind, pin=pin, archive_tar_sha256=tar_sha, python=platform.python_version(), platform=platform.platform(), env=ENV, upstream_unchanged=files_after == "", programs=rows), open(out / "replay.json", "w"), indent=1)


if __name__ == "__main__": main()

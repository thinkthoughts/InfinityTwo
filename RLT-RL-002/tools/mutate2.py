"""RLT-RL-002 Amendment 002 §1: re-run the registered 002A mutants and classify every run into one of six outcomes
(outcome.py). A mutant is caught only when some run is DETECTED.
    python3 -I mutate2.py REGISTRY OUT.json ARCHIVES.json [ID ...]"""
import io, json, subprocess, sys, tarfile, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); import outcome
ENV = {"PATH": "/usr/bin:/bin", "LC_ALL": "C.UTF-8", "TZ": "UTC", "PYTHONHASHSEED": "0", "PYTHONDONTWRITEBYTECODE": "1", "HOME": "/tmp"}
H_TIMEOUT, TIMEOUT = 60, 1200


def copy(repo, pin, dest):
    tarfile.open(fileobj=io.BytesIO(subprocess.run(["git", "-C", repo, "archive", pin], capture_output=True, check=True).stdout)).extractall(dest, filter="data")


def run(py, root, prog, timeout, cwd):
    return outcome.run([py, "-I", str(root / "Scripts" / f"{prog}.py")], cwd=cwd, timeout=timeout, env=ENV)


def main():
    reg = json.load(open(sys.argv[1])); arch = json.load(open(sys.argv[3])); only = set(sys.argv[4:]); res = {}; base = {}
    for m in reg:
        if only and m["id"] not in only: continue
        repo, pin, py = arch[m["archive"]]
        with tempfile.TemporaryDirectory() as t:
            root = Path(t) / "a"; copy(repo, pin, root); f = root / m["file"]; text = f.read_text()
            if text.count(m["old"]) != 1:
                res[m["id"]] = dict(outcome="ANCHOR", count=text.count(m["old"]), caught=False); print(m["id"], "ANCHOR", flush=True); continue
            h = m["detect"] == "h_scoring"; tl = H_TIMEOUT if h else TIMEOUT; cwd = str(root) if h else "/tmp"
            for p in m["run"]:
                if (m["archive"], p, h) not in base:
                    r = run(py, root, p, max(tl, 900), cwd); base[(m["archive"], p, h)] = (outcome.fail_lines(r["stdout"]), outcome.classify(r)["summary"], outcome.classify(r)["cls"])
            f.write_text(text.replace(m["old"], m["new"])); runs = {}
            for p in m["run"]:
                r = run(py, root, p, tl, cwd); b = base[(m["archive"], p, h)]; c = outcome.classify(r, b[0], b[1]); c["baseline"] = b[2]
                if m["detect"] == "exit_and_log":
                    c["log_identical"] = r["stdout"] == (root / "Experiment Logs" / f"{p.split('_')[0]}.log").read_text()
                runs[p] = c
            det = [p for p, c in runs.items() if c["cls"] == "DETECTED"]
            res[m["id"]] = dict(predict=m["predict"], runs=runs, detected_by=det, caught=bool(det),
                                classes=sorted({c["cls"] for c in runs.values()}))
            print(f"{m['id']:6} caught={bool(det)!s:5} " + " ".join(f"{p.split('_')[0][:12]}:{c['cls']}" for p, c in runs.items()), flush=True)
    json.dump(dict(format="rlt-rl-002/mutants/2", cap_bytes=outcome.CAP, results=res), open(sys.argv[2], "w"), indent=1)


if __name__ == "__main__": main()

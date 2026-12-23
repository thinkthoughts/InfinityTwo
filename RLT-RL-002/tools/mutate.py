"""Run the registered 002A mutants. python3 -I mutate.py REGISTRY OUT.json ARCHIVES.json [ID ...]
ARCHIVES.json: {"3sat": [repo, pin, python], "pvnp": [...], "primitive": [...]}. Scratch copies only."""
import ast, io, json, re, subprocess, sys, tarfile, tempfile, time
from pathlib import Path
ENV = {"PATH": "/usr/bin:/bin", "LC_ALL": "C.UTF-8", "TZ": "UTC", "PYTHONHASHSEED": "0", "PYTHONDONTWRITEBYTECODE": "1", "HOME": "/tmp"}
SUMMARY = re.compile(r"(\d+)\s*/\s*(\d+) structural checks passed")


def copy(repo, pin, dest):
    tarfile.open(fileobj=io.BytesIO(subprocess.run(["git", "-C", repo, "archive", pin], capture_output=True, check=True).stdout)).extractall(dest, filter="data")


def run(py, root, prog, timeout=1200):
    t = time.time()
    try: r = subprocess.run([py, "-I", str(root / "Scripts" / f"{prog}.py")], cwd="/tmp", env=ENV, capture_output=True, text=True, timeout=timeout); return r.returncode, r.stdout, round(time.time() - t, 1)
    except subprocess.TimeoutExpired: return "TIMEOUT", "", round(time.time() - t, 1)


def fails(out):
    n = SUMMARY.search(out); return sorted(l.strip() for l in out.splitlines() if re.search(r"\bFAIL\b", l)), (n.group(1), n.group(2)) if n else None


def h_run_protocol(root):
    """The unmodified run_protocol of 3SAT Appendix H, compiled from its own source."""
    tree = ast.parse((root / "Scripts/H_mutation_audit.py").read_text()); fn = next(x for x in tree.body if isinstance(x, ast.FunctionDef) and x.name == "run_protocol")
    ns = {"subprocess": subprocess, "sys": sys, "os": __import__("os")}; exec(compile(ast.Module([fn], []), "H_mutation_audit.py", "exec"), ns); return ns["run_protocol"], ast.unparse(fn)


def main():
    reg = json.load(open(sys.argv[1])); arch = json.load(open(sys.argv[3])); only = set(sys.argv[4:]); res = {}; base = {}
    for m in reg:
        if only and m["id"] not in only: continue
        repo, pin, py = arch[m["archive"]]
        with tempfile.TemporaryDirectory() as t:
            root = Path(t) / "a"; copy(repo, pin, root); f = root / m["file"]; text = f.read_text()
            if text.count(m["old"]) != 1: res[m["id"]] = dict(outcome="ANCHOR", count=text.count(m["old"])); print(m["id"], "ANCHOR"); continue
            if m["detect"] == "fail_text":
                for p in m["run"]:
                    if (m["archive"], p) not in base: base[(m["archive"], p)] = fails(run(py, root, p)[1])
            f.write_text(text.replace(m["old"], m["new"])); r = dict(predict=m["predict"], runs={})
            if m["detect"] == "h_scoring":
                rp, src = h_run_protocol(root); t0 = time.time(); code = rp(str(root), m["run"][0])
                r["runs"][m["run"][0]] = dict(h_run_protocol_exit=code, wall_s=round(time.time() - t0, 1), h_scores_caught=code != 0)
                r["outcome"] = "caught (by timeout)" if code == 124 else f"exit {code}"; r["h_function_sha"] = __import__("hashlib").sha256(src.encode()).hexdigest()
            else:
                caught = []
                for p in m["run"]:
                    code, out, wall = run(py, root, p); x = dict(exit=code, wall_s=wall)
                    if m["detect"] == "fail_text":
                        fl, sm = fails(out); b = base[(m["archive"], p)]; x.update(new_fail_lines=[l for l in fl if l not in b[0]][:5], summary=sm, baseline_summary=b[1]); hit = bool(x["new_fail_lines"]) or (sm != b[1])
                    else: hit = code != 0
                    if m["detect"] == "exit_and_log":
                        log = (root / "Experiment Logs" / f"{p.split('_')[0]}.log").read_text(); x["log_identical"] = out == log
                    x["caught"] = hit; r["runs"][p] = x
                    if hit: caught.append(p)
                r["caught_by"] = caught; r["outcome"] = ("caught by " + ",".join(c.split("_")[0].replace("Appendix ", "") for c in caught)) if caught else "not caught"
                if m["detect"] == "exit_and_log": r["outcome"] += "; log " + ("identical" if all(v.get("log_identical") for v in r["runs"].values()) else "differs")
            res[m["id"]] = r; print(f"{m['id']:5} predicted: {m['predict'][:60]:60} | observed: {r['outcome']}", flush=True)
    json.dump(res, open(sys.argv[2], "w"), indent=1)


if __name__ == "__main__": main()

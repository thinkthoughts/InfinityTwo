"""RLT-RL-002 Amendment 002 §1: re-run 3SAT Appendix H's fault matrix (H.2) and composition faults (H.2b) cell by cell,
with H's own mutation functions compiled from its unmodified source, and classify every cell.
    python3 -I h_matrix.py REPO PIN OUT.json [PYTHON]"""
import ast, io, json, os, re, shutil, subprocess, sys, tarfile, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); import outcome
ENV = {"PATH": "/usr/bin:/bin", "LC_ALL": "C.UTF-8", "TZ": "UTC", "PYTHONHASHSEED": "0", "PYTHONDONTWRITEBYTECODE": "1", "HOME": "/tmp"}


def h_namespace(src):
    """H's helpers, fault functions and fault lists, nothing else (no module-level run)."""
    tree = ast.parse(src); keep = []
    for x in tree.body:
        if isinstance(x, (ast.Import, ast.ImportFrom)): keep.append(x)
        if isinstance(x, ast.FunctionDef) and (x.name.startswith("f_") or x.name == "_patch"): keep.append(x)
        if isinstance(x, ast.Assign) and any(isinstance(t, ast.Name) and t.id in ("FAULTS", "COMPOSITION_FAULTS", "MATRIX", "PROTOCOLS") for t in x.targets): keep.append(x)
    ns = {"os": os, "re": re, "shutil": shutil}; exec(compile(ast.Module(keep, []), "H_mutation_audit.py", "exec"), ns); return ns


def main():
    repo, pin, out = sys.argv[1:4]; py = sys.argv[4] if len(sys.argv) > 4 else "/usr/bin/python3"
    with tempfile.TemporaryDirectory() as t:
        src = Path(t) / "src"; tarfile.open(fileobj=io.BytesIO(subprocess.run(["git", "-C", repo, "archive", pin], capture_output=True, check=True).stdout)).extractall(src, filter="data")
        H = h_namespace((src / "Scripts/H_mutation_audit.py").read_text())
        def fresh(tag):
            d = Path(t) / tag; shutil.copytree(src, d, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", "Experiment Logs", ".git")); return d
        def cell(repo_dir, prog, timeout):
            return outcome.run([py, "-I", str(repo_dir / "Scripts" / f"{prog}.py")], cwd=str(repo_dir), timeout=timeout, env=ENV)
        res = dict(format="rlt-rl-002/h-matrix/1", repo_pin=pin, cap_bytes=outcome.CAP, python=py, baseline={}, matrix={}, composition={})
        base = fresh("baseline"); bl = {}
        for p in H["MATRIX"] + ["S_lighthouse"]:
            r = cell(base, p, 900); c = outcome.classify(r); bl[p] = (outcome.fail_lines(r["stdout"]), c["summary"]); res["baseline"][p] = c
            print("baseline", p, c["cls"], c["wall_s"], c["peak_rss_mib"], flush=True)
        shutil.rmtree(base)
        for tag, desc, mut in H["FAULTS"]:
            d = fresh("m_" + tag); mut(str(d)); row = {}
            for p in H["PROTOCOLS"]:
                row[p] = outcome.classify(cell(d, p, 60), *bl[p])
            res["matrix"][tag] = row; shutil.rmtree(d)
            print(tag, " ".join(f"{p[0]}:{v['cls']}" for p, v in row.items()), flush=True)
        for tag, desc, mut in H["COMPOSITION_FAULTS"]:
            d = fresh("m_" + tag); mut(str(d)); c = outcome.classify(cell(d, "S_lighthouse", 900), *bl["S_lighthouse"])
            res["composition"][tag] = c; shutil.rmtree(d); print(tag, "S:" + c["cls"], c["wall_s"], c["peak_rss_mib"], flush=True)
    json.dump(res, open(out, "w"), indent=1)


if __name__ == "__main__": main()

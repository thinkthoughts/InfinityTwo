"""How each of the 65 registered faults is detected (RLT-RL-001A, B-4).

    python3 -I classify_faults.py SCRIPTS_DIR OUT.json

Appendix H counts any non-zero exit as caught. Here each named protocol's run is classified:
VERDICT (a check other than the protocol's own injected-fault section printed [FAIL]), SELF (only that section failed),
ANCHOR (the protocol stopped because its own fault anchor had been overwritten: no check spoke), CRASH (any other traceback),
TIMEOUT, or MISSED."""
import importlib.util, json, re, shutil, subprocess, sys, tempfile
from collections import Counter
from pathlib import Path


def classify(rc, out, err):
    if rc is None: return "TIMEOUT"
    if rc == 0: return "MISSED"
    failed = re.findall(r"^  \[FAIL\] .*$", out, re.M)
    if failed: return "VERDICT" if any(" fault caught: " not in l for l in failed) else "SELF"
    if "fault anchor not found once" in err: return "ANCHOR"
    return "CRASH" if "Traceback" in err else "OTHER"


def main():
    src, dest = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("H", src / "H_mutation_audit.py"); H = importlib.util.module_from_spec(spec); spec.loader.exec_module(H)
    rows = []
    for i, (desc, fname, old, new, prots) in enumerate(H.FAULTS, 1):
        d = Path(tempfile.mkdtemp(prefix="rl001a_"))
        for f in H.FILES: shutil.copy(src / f, d)
        applied = H.mutate(str(d), fname, old, new); det = {}
        for p in prots if applied else []:
            try:
                r = subprocess.run([sys.executable, "-I", "-B", H.PROT[p]], cwd=d, capture_output=True, text=True, timeout=900)
                det[p] = {"class": classify(r.returncode, r.stdout, r.stderr), "failed": re.findall(r"^  \[FAIL\] (.*?)(?:  \(.*)?$", r.stdout, re.M),
                          "error": r.stderr.strip().splitlines()[-1] if r.stderr.strip() else None}
            except subprocess.TimeoutExpired:
                det[p] = {"class": "TIMEOUT", "failed": [], "error": None}
        shutil.rmtree(d)
        cl = {v["class"] for v in det.values()}
        best = next((c for c in ("VERDICT", "CRASH", "TIMEOUT", "SELF", "ANCHOR", "OTHER") if c in cl), "MISSED" if applied else "NOT_APPLIED")
        rows.append({"fault": i, "description": desc, "file": fname, "detected_by": best, "protocols": det})
        print(f"F.{i:02d} {best:8s} " + " ".join(f"{p}:{v['class']}" for p, v in det.items()), flush=True)
    c = Counter(r["detected_by"] for r in rows)
    dest.write_text(json.dumps({"format": "rlt-rl-001a/fault-classes/1", "counts": dict(c), "faults": rows}, indent=1) + "\n")
    print(dict(c))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""RLT-RL-003A replay comparator.

usage: verify.py SEALED_EVIDENCE_DIR NEW_OUT_DIR            compare; prints a report, last line VERIFY=SAME|DIFFERENT
       verify.py --tamper SEALED_EVIDENCE_DIR SCRATCH_DIR  K-7: alter one sealed value in a copy; the comparison must say DIFFERENT

Compared on machine-independent fields only. MEASURED figures (CPU, wall, RSS, instructions), tracemalloc and
shim byte counts (interpreter-dependent), and solver statistics (build-dependent) are reported as INFO.
A run that finished on one machine and reached a time or memory limit on the other is MACHINE_DEPENDENT, not DIFFERENT.
"""
import json, shutil, sys
from pathlib import Path

LIMIT = {"TIMEOUT", "OOM"}


def load(p):
    return [json.loads(l) for l in open(p)] if p.exists() else []


def cls(r):
    return r.get("measured", {}).get("class", r.get("class"))


def strip(x, drop):
    if isinstance(x, dict):
        return {k: strip(v, drop) for k, v in x.items() if k not in drop}
    if isinstance(x, list):
        return [strip(v, drop) for v in x]
    return x


SPEC = {
    "oracle": (lambda r: r["id"], {"measured", "cpu_s"}),
    "sat": (lambda r: r["id"], {"measured", "decisions", "conflicts", "propagations", "witness", "proof_bytes", "proof_lines", "tail"}),
    "closing": (lambda r: r["id"], {"measured", "phases", "stderr"}),
    "c": (lambda r: (r["id"], r["method"]), {"measured", "stderr"}),
    "py": (lambda r: (r["id"], r["method"], r.get("mode")), {"measured", "phases", "stderr", "shim", "tracemalloc_peak_live_bytes"}),
    "controls": (lambda r: (r["control"], r.get("repo"), r.get("mutant")), {"construct_cpu_s", "raw", "baseline", "good", "corrupted", "head"}),
    "pvnp": (lambda r: (r["kind"], str(r["arg"]), r["mode"]), {"measured", "cpu_s", "tracemalloc_peak_live_bytes", "stderr"}),
    "prim": (lambda r: (r["kind"], str(r["arg"]), r["mode"]), {"measured", "stderr"}),
}


def compare(A, B):
    A, B = Path(A), Path(B)
    report = {}; overall = True
    for name, (key, drop) in SPEC.items():
        ra, rb = load(A / f"{name}.jsonl"), load(B / f"{name}.jsonl")
        if not ra and not rb:
            continue
        ia = {key(r): r for r in ra}; ib = {key(r): r for r in rb}
        same = diff = mach = 0; firsts = []; machs = []
        for k in sorted(set(ia) | set(ib), key=str):
            a, b = ia.get(k), ib.get(k)
            if a is None or b is None:
                diff += 1; firsts.append({"key": str(k), "why": "missing in " + ("sealed" if a is None else "replay")}); continue
            ca, cb = cls(a), cls(b)
            if ca != cb and (ca in LIMIT or cb in LIMIT or "series stopped" in str(a.get("reason", "")) + str(b.get("reason", ""))):
                mach += 1; machs.append({"key": str(k), "sealed": ca, "replay": cb}); continue
            if ca != cb:
                diff += 1; firsts.append({"key": str(k), "why": f"class {ca} vs {cb}"}); continue
            if strip(a, drop) != strip(b, drop):
                diff += 1; firsts.append({"key": str(k), "why": "field values differ"})
            else:
                same += 1
        report[name] = {"same": same, "different": diff, "machine_dependent": mach, "first_differences": firsts[:10], "machine_dependent_runs": machs[:50]}
        overall &= diff == 0
    sa, sb = A / "summary.json", B / "summary.json"
    if sa.exists() and sb.exists():
        ha = json.loads(sa.read_text())["hypotheses"]; hb = json.loads(sb.read_text())["hypotheses"]
        d = [k for k in sorted(set(ha) | set(hb)) if json.dumps(strip(ha.get(k), {"cpu_s", "cpu_s_max", "tracemalloc_peak", "slope_per_b", "max_abs_residual"}), sort_keys=True)
             != json.dumps(strip(hb.get(k), {"cpu_s", "cpu_s_max", "tracemalloc_peak", "slope_per_b", "max_abs_residual"}), sort_keys=True)]
        report["summary_hypotheses"] = {"different": d}
        overall &= not d
    return report, overall


def main():
    if sys.argv[1] == "--tamper":
        src, scratch = Path(sys.argv[2]), Path(sys.argv[3])
        shutil.rmtree(scratch, ignore_errors=True); shutil.copytree(src, scratch)
        p = scratch / "c.jsonl"; L = p.read_text().splitlines()
        for i, l in enumerate(L):
            r = json.loads(l)
            if r["method"].startswith("A-COMP") and r.get("result"):
                r["result"]["cubes"] += 1; L[i] = json.dumps(r, separators=(",", ":")); target = (r["id"], r["method"]); break
        p.write_text("\n".join(L) + "\n")
        rep, ok = compare(src, scratch)
        hit = rep["c"]["different"] == 1 and rep["c"]["first_differences"][0]["key"] == str(target)
        others = sum(v.get("different", 0) for k, v in rep.items() if k not in ("c", "summary_hypotheses"))
        print(json.dumps({"tampered": str(target), "c_different": rep["c"]["different"], "detected_exactly_there": hit, "other_files_different": others}))
        print("K7=" + ("PASS" if hit and not ok and others == 0 else "FAIL"))
        return
    rep, ok = compare(sys.argv[1], sys.argv[2])
    print(json.dumps(rep, indent=1))
    print("VERIFY=" + ("SAME" if ok else "DIFFERENT"))


if __name__ == "__main__":
    main()

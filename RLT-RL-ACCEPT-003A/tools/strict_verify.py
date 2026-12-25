#!/usr/bin/env python3
"""RLT-RL-ACCEPT-003A strict replay comparator.

usage: strict_verify.py SEALED_EVIDENCE_DIR REPLAY_OUT_DIR [--replay-python "Python 3.x.y"]
Prints a JSON report; the last line is VERDICT=SAME, VERDICT=REVIEW or VERDICT=DIFFERENT.

VERDICT=SAME only when, in every required file:
  - the replay file exists, every line parses, the file ends with a newline (no truncated record);
  - neither side has a duplicate key;
  - the key sets are equal (nothing missing, nothing extra);
  - every record is equal on machine-independent fields, with the same outcome class.
Records whose class differs because one side reached a time or memory limit (or a series stopped after one)
are MACHINE_DEPENDENT; records that differ only in interpreter-dependent fields while the Python versions differ
are INTERPRETER_DEPENDENT. Either one makes the verdict REVIEW, never SAME: the acceptor reads the list.
summary.json and certs.jsonl are required and compared.
"""
import json, sys
from collections import Counter
from pathlib import Path

LIMIT = {"TIMEOUT", "OOM"}
REQUIRED = ["oracle", "sat", "closing", "c", "py", "controls", "pvnp", "prim", "certs"]
# machine-dependent fields: measured execution, solver statistics, interpreter heap figures
DROP = {
    "oracle": {"measured", "cpu_s"},
    "sat": {"measured", "decisions", "conflicts", "propagations", "witness", "proof_bytes", "proof_lines", "tail"},
    "closing": {"measured", "phases", "stderr"},
    "c": {"measured", "stderr"},
    "py": {"measured", "phases", "stderr", "shim", "tracemalloc_peak_live_bytes"},
    "controls": {"construct_cpu_s", "raw", "baseline", "good", "corrupted", "head"},
    "pvnp": {"measured", "cpu_s", "tracemalloc_peak_live_bytes", "stderr"},
    "prim": {"measured", "stderr"},
    "certs": set(),
}
# fields whose values depend on the CPython version (line tracing, comprehension inlining)
INTERP = {"py": {"upstream_line_events", "calls"}, "controls": {"line_events", "extra_line_events"}}
KEY = {
    "oracle": lambda r: r["id"], "sat": lambda r: r["id"], "closing": lambda r: r["id"],
    "c": lambda r: (r["id"], r["method"]), "py": lambda r: (r["id"], r["method"], r.get("mode")),
    "controls": lambda r: (r["control"], r.get("repo"), r.get("mutant")),
    "pvnp": lambda r: (r["kind"], str(r["arg"]), r["mode"]), "prim": lambda r: (r["kind"], str(r["arg"]), r["mode"]),
    "certs": lambda r: (r["id"], r["meter"], r["method"], r.get("mode"), r["task"]),
}


def strip(x, drop):
    if isinstance(x, dict):
        return {k: strip(v, drop) for k, v in x.items() if k not in drop}
    if isinstance(x, list):
        return [strip(v, drop) for v in x]
    return x


def cls(r):
    return r.get("measured", {}).get("class", r.get("class"))


def read(path):
    """Return (records, problems). A problem is any condition under which SAME must not be reported."""
    probs = []
    if not path.exists():
        return None, ["file missing"]
    raw = path.read_bytes()
    if raw and not raw.endswith(b"\n"):
        probs.append("file does not end with a newline: last record may be truncated")
    recs = []
    for i, line in enumerate(raw.decode("utf-8", errors="replace").split("\n")):
        if line == "":
            if i < raw.count(b"\n"):
                probs.append(f"empty line {i + 1}")
            continue
        try:
            recs.append(json.loads(line))
        except Exception as e:
            probs.append(f"line {i + 1} does not parse: {type(e).__name__}")
    return recs, probs


def compare(A, B, replay_python=None):
    A, B = Path(A), Path(B)
    sealed_py = json.loads((A / "env.json").read_text()).get("python") if (A / "env.json").exists() else None
    interp_differs = replay_python is not None and replay_python != sealed_py
    rep = {"python": {"sealed": sealed_py, "replay": replay_python, "interpreter_fields_relaxed": interp_differs}}
    worst = "SAME"
    def lift(v):
        nonlocal worst
        order = {"SAME": 0, "REVIEW": 1, "DIFFERENT": 2}
        if order[v] > order[worst]: worst = v
    for name in REQUIRED:
        ra, pa = read(A / f"{name}.jsonl"); rb, pb = read(B / f"{name}.jsonl")
        f = {"sealed_problems": pa, "replay_problems": pb}
        if ra is None or rb is None or pa or pb:
            f["verdict"] = "DIFFERENT"; rep[name] = f; lift("DIFFERENT"); continue
        ka = Counter(KEY[name](r) for r in ra); kb = Counter(KEY[name](r) for r in rb)
        f["duplicates_sealed"] = [str(k) for k, v in ka.items() if v > 1][:10]
        f["duplicates_replay"] = [str(k) for k, v in kb.items() if v > 1][:10]
        ia = {KEY[name](r): r for r in ra}; ib = {KEY[name](r): r for r in rb}
        f["records_sealed"], f["records_replay"] = len(ra), len(rb)
        f["missing_in_replay"] = [str(k) for k in ia if k not in ib][:20]; f["n_missing"] = sum(1 for k in ia if k not in ib)
        f["extra_in_replay"] = [str(k) for k in ib if k not in ia][:20]; f["n_extra"] = sum(1 for k in ib if k not in ia)
        same = diff = mach = interp = 0; firsts, machs, interps = [], [], []
        for k in ia:
            if k not in ib: continue
            a, b = ia[k], ib[k]; ca, cb = cls(a), cls(b)
            if ca != cb:
                lim = ca in LIMIT or cb in LIMIT or "series stopped" in (str(a.get("reason", "")) + str(b.get("reason", "")))
                if lim: mach += 1; machs.append({"key": str(k), "sealed": ca, "replay": cb})
                else: diff += 1; firsts.append({"key": str(k), "why": f"class {ca} vs {cb}"})
                continue
            d = DROP[name]
            if strip(a, d) == strip(b, d):
                same += 1
            elif interp_differs and strip(a, d | INTERP.get(name, set())) == strip(b, d | INTERP.get(name, set())):
                interp += 1; interps.append(str(k))
            else:
                diff += 1; firsts.append({"key": str(k), "why": "field values differ"})
        f.update({"same": same, "different": diff, "machine_dependent": mach, "interpreter_dependent": interp,
                  "first_differences": firsts[:10], "machine_dependent_runs": machs[:100], "interpreter_dependent_runs": interps[:50]})
        bad = diff or f["n_missing"] or f["n_extra"] or f["duplicates_sealed"] or f["duplicates_replay"]
        f["verdict"] = "DIFFERENT" if bad else ("REVIEW" if (mach or interp) else "SAME")
        lift(f["verdict"]); rep[name] = f
    # summary.json: required on both sides
    sa, sb = A / "summary.json", B / "summary.json"
    if not (sa.exists() and sb.exists()):
        rep["summary"] = {"verdict": "DIFFERENT", "why": "summary.json missing on " + ("sealed" if not sa.exists() else "replay") + " side"}; lift("DIFFERENT")
    else:
        try:
            ha, hb = json.loads(sa.read_text())["hypotheses"], json.loads(sb.read_text())["hypotheses"]
            dropH = {"cpu_s", "cpu_s_max", "tracemalloc_peak", "slope_per_b", "max_abs_residual"}
            dk = [k for k in sorted(set(ha) | set(hb)) if json.dumps(strip(ha.get(k), dropH), sort_keys=True) != json.dumps(strip(hb.get(k), dropH), sort_keys=True)]
            rep["summary"] = {"verdict": "SAME" if not dk else "REVIEW", "hypotheses_different": dk}
            lift("SAME" if not dk else "REVIEW")
        except Exception as e:
            rep["summary"] = {"verdict": "DIFFERENT", "why": f"summary.json unreadable: {type(e).__name__}"}; lift("DIFFERENT")
    rep["verdict"] = worst
    return rep


if __name__ == "__main__":
    a = sys.argv[1:]
    rp = None
    if "--replay-python" in a:
        i = a.index("--replay-python"); rp = a[i + 1]; a = a[:i] + a[i + 2:]
    r = compare(a[0], a[1], rp)
    print(json.dumps(r, indent=1))
    print("VERDICT=" + r["verdict"])

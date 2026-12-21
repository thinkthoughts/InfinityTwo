"""Replay the exported theorems with independent checkers through RLT-RV's accepted, unmodified interfaces.

    python3 replay.py --rlt-rv CHECKOUT --exports DIR --out DIR --oxilean EXE --nanoda-pinned EXE --nanoda-patched EXE [--only RLCore]

Primary comparison: OxiLean and the pinned Nanoda on the same bytes. The patched Nanoda candidate is a separate sensitivity run.
Outcomes are RLT-RV's own (PASS, FAIL, UNSUPPORTED, TIMEOUT, ERROR, NOT_RUN); a missing engine is NOT_RUN, never acceptance.
Exit 0 means trustworthy evidence was recorded for every engine given, whatever the verdicts are. Exit 1: a permitted-axiom breach,
a target absent from its export, or control N-7 not behaving as registered. Exit 2: an identity mismatch."""
import argparse, gzip, hashlib, json, subprocess, sys, tempfile
from collections import Counter
from pathlib import Path

RV_COMMIT = "5b8a95e3541be478cee18e3a52305681daa41641"
AXIOMS = {"propext", "Classical.choice", "Quot.sound"}
OXI_SOURCE = "906967a92fe89636fbf6c03b4baba748c0d30345"
HERE = Path(__file__).resolve().parent
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    for a in ("--rlt-rv", "--exports", "--out"): ap.add_argument(a, required=True)
    for a in ("--oxilean", "--oxilean-provenance", "--nanoda-pinned", "--nanoda-patched", "--only"): ap.add_argument(a)
    ap.add_argument("--timeout", type=int, default=900); ap.add_argument("--memory-mib", type=int, default=4096)
    a = ap.parse_args(); rv = Path(a.rlt_rv).resolve(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    git = lambda *c: subprocess.run(["git", "-C", str(rv), *c], capture_output=True, text=True).stdout.strip()
    head, dirty = git("rev-parse", "HEAD"), git("status", "--porcelain", "--untracked-files=no")
    if head != RV_COMMIT or dirty: print(f"RLT-RV is {head} dirty={bool(dirty)}, registered {RV_COMMIT}"); return 2
    sys.path.insert(0, str(rv / "src"))
    from rlt_rv.backends import engines as En, lean_export, nanoda as Na
    ident = {"rlt_rv_commit": head, "outcome_spec": En.spec().identity(), "limits": {"timeout_s": a.timeout, "memory_mib": a.memory_mib}}
    if a.oxilean:
        prov = json.loads(Path(a.oxilean_provenance or Path(a.oxilean).parent / "build-provenance.json").read_text())
        if prov["executable_sha256"] != sha(a.oxilean) or prov["source_commit"] != OXI_SOURCE: print("OxiLean identity mismatch"); return 2
        ident["oxilean"] = {k: prov[k] for k in ("version", "source_commit", "executable_sha256", "cargo_lock_sha256", "rust_toolchain")}
    for v, exe in (("pinned", a.nanoda_pinned), ("patched-candidate", a.nanoda_patched)):
        if exe:
            i = Na.identify(exe)
            if i.variant != v: print(f"{exe} is {i.variant}, not {v}"); return 2
            ident[f"nanoda-{v}"] = i.to_dict()
    ok = True; summary = {"format": "rlt-rl-001a/replay/1", "identities": ident, "modules": {}}
    targets = json.loads((HERE.parent / "lean" / "theorems.json").read_text())
    for mod, names in targets.items():
        if a.only and mod != a.only: continue
        path = str(Path(a.exports) / f"{mod}.ndjson"); exp = lean_export.read(path); absent = [n for n in names if n not in exp.declarations]
        ok &= not absent; m = {"export_sha256": exp.sha256, "export_bytes": exp.size_bytes, "records": len(exp.records), "absent_targets": absent, "targets": {}, "engines": {}}
        for n in names:
            if n in absent: continue
            cl, missing = exp.closure({n}); ax = exp.axioms_in(cl); ok &= ax <= AXIOMS and not missing
            m["targets"][n] = {"axioms": sorted(ax), "closure_records": len({exp.record_of(x) for x in cl}), "statement_closure_sha256": exp.statement_closure_sha256(n)[0], "outcome": {}}
        for label, eng in (("primary", {k: v for k, v in (("oxilean", a.oxilean), ("nanoda", a.nanoda_pinned)) if v}),
                           ("sensitivity", {En.NANODA_PATCHED: a.nanoda_patched} if a.nanoda_patched else {})):
            if not eng: continue
            c = En.compare_engines(path, eng, timeout_s=a.timeout, memory_mib=a.memory_mib); c["export"]["path"] = f"{mod}.ndjson"
            with gzip.GzipFile(out / f"{mod}-{label}.json.gz", "wb", mtime=0) as f: f.write(json.dumps(c, sort_keys=True).encode())
            rows = {r["record"]: r for r in c["rows"]}
            for e in c["engines"]:
                k = e["engine"]; local = Counter(r["cells"][k]["outcome"] for r in c["rows"]); clo = Counter(r["closure"][k]["outcome"] for r in c["rows"])
                m["engines"][k] = {"status": e["status"], "detail": e["detail"][:300], "resources": e["resources"], "local": dict(local), "closure": dict(clo),
                                   "not_pass": [{"record": r["record"], "outcome": r["cells"][k]["outcome"], "diagnostic": (r["cells"][k]["diagnostic"] or "")[:200]} for r in c["rows"] if r["cells"][k]["outcome"] != "PASS"][:40]}
                for n in m["targets"]: m["targets"][n]["outcome"][k] = {"local": rows[n]["cells"][k]["outcome"], "closure": rows[n]["closure"][k]["outcome"]}
                print(f"{mod} {k}: {e['status']} local {dict(local)} closure {dict(clo)} {e['resources'].get('wall_s')}s", flush=True)
            if label == "primary": m["row_classes"] = c["classes"]; m["kernel_disagreements"] = [r["record"] for r in c["rows"] if r["class"] == "kernel_disagreement"]
        for n in m["targets"]:
            for k in ("oxilean", "nanoda", En.NANODA_PATCHED): m["targets"][n]["outcome"].setdefault(k, {"local": "NOT_RUN", "closure": "NOT_RUN"})
        summary["modules"][mod] = m
    if not a.only or a.only == "RLCore":                                       # N-7: one theorem's proof replaced by another's
        src = Path(a.exports) / "RLCore.ndjson"; T, S = "RL.alternating_persists", "RL.stages_add"; e0 = lean_export.read(str(src))
        lines = src.read_text().splitlines(); want = [e0.declarations[x].value_ie for x in (T, S)]; hit = 0
        for i, l in enumerate(lines):
            if l.startswith('{"thm"') or '"thm":' in l[:200]:
                d = json.loads(l)
                if "thm" in d and d["thm"].get("value") == want[0] and d["thm"].get("type") == e0.declarations[T].type_ie: d["thm"]["value"] = want[1]; lines[i] = json.dumps(d, separators=(",", ":")); hit += 1
        with tempfile.NamedTemporaryFile("w", suffix=".ndjson", delete=False) as f: f.write("\n".join(lines) + "\n")
        n7 = {"edited_records": hit, "target": T, "value_taken_from": S, "outcome": {}}
        for k, exe in (("oxilean", a.oxilean), ("nanoda", a.nanoda_pinned), (En.NANODA_PATCHED, a.nanoda_patched)):
            if not exe: n7["outcome"][k] = "NOT_RUN"; continue
            e = lean_export.read(f.name); r = En.run_oxilean(exe, f.name, e) if k == "oxilean" else En.run_nanoda(exe, f.name, e, name=k)
            c = r.records[T]; n7["outcome"][k] = c["outcome"]; n7.setdefault("diagnostic", {})[k] = (c["diagnostic"] or "")[:200]
        Path(f.name).unlink(); n7["as_registered"] = hit == 1 and "PASS" not in n7["outcome"].values(); ok &= n7["as_registered"]; summary["N-7"] = n7; print("N-7", n7["outcome"], n7["as_registered"])
    summary["ok"] = bool(ok); (out / "summary.json").write_text(json.dumps(summary, indent=1, sort_keys=True) + "\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

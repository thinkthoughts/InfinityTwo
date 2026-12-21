"""Replay the exported theorems with independent checkers through RLT-RV's accepted, unmodified interfaces.

    python3 replay.py --rlt-rv CHECKOUT --exports DIR --out DIR --oxilean EXE --nanoda-pinned EXE --nanoda-patched EXE [--only RLCore]

Primary comparison: OxiLean and the pinned Nanoda on the same bytes. The patched Nanoda candidate is a separate sensitivity run.
Outcomes are RLT-RV's own (PASS, FAIL, UNSUPPORTED, TIMEOUT, ERROR, NOT_RUN). An engine or module that is not run is declared so.
This program records; verify.py judges. Exit 0: the record is complete. Exit 2: an identity mismatch."""
import argparse, gzip, hashlib, json, subprocess, sys, tempfile
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import n7

RV_COMMIT = "5b8a95e3541be478cee18e3a52305681daa41641"
OXI_SOURCE = "906967a92fe89636fbf6c03b4baba748c0d30345"
HERE = Path(__file__).resolve().parent
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    for a in ("--rlt-rv", "--exports", "--out"): ap.add_argument(a, required=True)
    for a in ("--oxilean", "--oxilean-provenance", "--nanoda-pinned", "--nanoda-patched", "--only"): ap.add_argument(a)
    ap.add_argument("--timeout", type=int, default=900); ap.add_argument("--memory-mib", type=int, default=4096)
    a = ap.parse_args(); rv = Path(a.rlt_rv).resolve(); out = Path(a.out); out.mkdir(parents=True, exist_ok=False)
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
    KEYS = {"oxilean": a.oxilean, "nanoda": a.nanoda_pinned, En.NANODA_PATCHED: a.nanoda_patched}; NOT_RUN = {"status": "not_run", "detail": "no executable given"}
    kept = []; run_backend = En.run_backend                                    # as in RLT-OXI-001 O2: the accepted function runs unchanged, its streams are kept

    def recorder(argv, **kw): r = run_backend(argv, **kw); kept.append(r); return r
    En.run_backend = recorder; (out / "native").mkdir()

    def keep(key, engine):
        r = kept.pop(0); b = r.get("stdout") or b""; f = f"native/{key}-{engine}.gz"; (out / f).write_bytes(gzip.compress(b, mtime=0))
        return {"file": f, "bytes": len(b), "sha256": hashlib.sha256(b).hexdigest(), "exit_code": r.get("exit_code"), "timed_out": bool(r.get("timed_out"))}
    summary = {"format": "rlt-rl-001a/replay/2", "identities": ident, "modules": {}}; targets = json.loads((HERE.parent / "lean" / "theorems.json").read_text())
    for mod, names in targets.items():
        if a.only and mod != a.only: summary["modules"][mod] = {"status": "not_run", "detail": f"--only {a.only}"}; continue
        path = str(Path(a.exports) / f"{mod}.ndjson"); exp = lean_export.read(path)
        m = {"status": "run", "export_sha256": exp.sha256, "export_bytes": exp.size_bytes, "records": len(exp.records), "targets": {}, "engines": {}}
        for n in names:
            if n not in exp.declarations: continue                               # verify.py refuses its absence
            m["targets"][n] = {"axioms": sorted(exp.axioms_in(exp.closure({n})[0])), "statement_closure_sha256": exp.statement_closure_sha256(n)[0], "outcome": {}}
        for label, eng in (("primary", ("oxilean", "nanoda")), ("sensitivity", (En.NANODA_PATCHED,))):
            use = {k: KEYS[k] for k in eng if KEYS[k]}
            for k in eng:
                if not KEYS[k]:
                    m["engines"][k] = dict(NOT_RUN)
                    for t in m["targets"].values(): t["outcome"][k] = {"local": "NOT_RUN", "closure": "NOT_RUN"}
            if not use: continue
            c = En.compare_engines(path, use, timeout_s=a.timeout, memory_mib=a.memory_mib); c["export"]["path"] = f"{mod}.ndjson"
            (out / f"{mod}-{label}.json.gz").write_bytes(gzip.compress(json.dumps(c, sort_keys=True).encode(), mtime=0)); rows = {r["record"]: r for r in c["rows"]}
            for e in c["engines"]:
                k = e["engine"]; local = Counter(r["cells"][k]["outcome"] for r in c["rows"]); clo = Counter(r["closure"][k]["outcome"] for r in c["rows"])
                m["engines"][k] = {"status": e["status"], "detail": e["detail"][:300], "resources": e["resources"], "local": dict(local), "closure": dict(clo), "native": keep(mod, k)}
                for n in m["targets"]: m["targets"][n]["outcome"][k] = {"local": rows[n]["cells"][k]["outcome"], "closure": rows[n]["closure"][k]["outcome"]}
                print(f"{mod} {k}: {e['status']} local {dict(local)} closure {dict(clo)} {e['resources'].get('wall_s')}s", flush=True)
            if label == "primary": m["row_classes"] = c["classes"]
        summary["modules"][mod] = m
        if mod == "RLCore":                                                      # N-7
            text, hit = n7.alter(Path(path), exp)
            with tempfile.NamedTemporaryFile("wb", suffix=".ndjson", delete=False) as f: f.write(text)
            x = {"edited_records": hit, "export_sha256": hashlib.sha256(text).hexdigest(), "target": n7.TARGET, "value_taken_from": n7.SOURCE, "outcome": {}, "diagnostic": {}, "engines": {}}; alt = lean_export.read(f.name)
            for k, exe in KEYS.items():
                if not exe: x["outcome"][k] = "NOT_RUN"; x["engines"][k] = dict(NOT_RUN); continue
                kw = {"timeout_s": a.timeout, "memory_mib": a.memory_mib}
                r = En.run_oxilean(exe, f.name, alt, **kw) if k == "oxilean" else En.run_nanoda(exe, f.name, alt, name=k, **kw)
                c = r.records[n7.TARGET]; x["outcome"][k] = c["outcome"]; x["diagnostic"][k] = (c["diagnostic"] or "")[:200]
                x["engines"][k] = {"status": r.status, "detail": r.detail[:300], "native": keep("N-7", k)}
            Path(f.name).unlink(); summary["N-7"] = x; print("N-7", x["outcome"], flush=True)
    summary.setdefault("N-7", {"status": "not_run", "detail": "RLCore not run"}); assert not kept
    (out / "summary.json").write_text(json.dumps(summary, indent=1, sort_keys=True) + "\n"); return 0


if __name__ == "__main__":
    sys.exit(main())

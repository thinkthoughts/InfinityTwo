"""Build the Lean modules, check axiom dependencies and export digests, and run controls N-5 and N-6.

    python3 -I audit.py OUT_DIR [--core-only] [--expect-exports exports.json]

Needs lake, lean and leanexport 4.37.0-rc1 on PATH. Without --core-only, Mathlib at the pinned revision (lake exe cache get)."""
import hashlib, json, re, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent; AX = {"propext", "Classical.choice", "Quot.sound"}
VERSION = "0b77e12952ad39077d80d8bd6b66d601f225c321"


def sh(cmd, cwd): return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)


def axioms(names, module, cwd):
    with tempfile.NamedTemporaryFile("w", suffix=".lean", delete=False) as f: f.write(f"import {module}\n" + "".join(f"#print axioms {n}\n" for n in names))
    r = sh(["lake", "env", "lean", f.name], cwd); Path(f.name).unlink(); got = {}
    for n, a in re.findall(r"'([^']+)' depends on axioms: \[([^\]]*)\]", r.stdout): got[n] = [x.strip() for x in a.split(",")]
    for n in re.findall(r"'([^']+)' does not depend on any axioms", r.stdout): got[n] = []
    return r.returncode, got


def main():
    out = Path(sys.argv[1]).resolve(); out.mkdir(parents=True, exist_ok=True); core_only = "--core-only" in sys.argv
    want = json.loads(Path(sys.argv[sys.argv.index("--expect-exports") + 1]).read_text()) if "--expect-exports" in sys.argv else None
    T = json.loads((HERE / "theorems.json").read_text()); res = {"format": "rlt-rl-001a/lean-audit/1", "modules": {}, "controls": {}}; ok = True
    v = sh(["lean", "--version"], HERE / "core").stdout.strip(); res["lean"] = v; ok &= VERSION in v
    for mod, d in (("RLCore", "core"), ("RLHeat", "heat")):
        if mod == "RLHeat" and core_only: res["modules"][mod] = {"status": "NOT_RUN"}; continue
        cwd = HERE / d; b = sh(["lake", "build"], cwd); (out / f"{mod}.build.log").write_text(re.sub(r"(?m)^trace:.*\n", "", b.stdout + b.stderr))
        rc, ax = axioms(T[mod], mod, cwd); src = (cwd / f"{mod}.lean").read_text()
        m = {"build_exit": b.returncode, "source_sha256": hashlib.sha256(src.encode()).hexdigest(), "axioms": ax, "missing": [n for n in T[mod] if n not in ax],
             "beyond_permitted": {n: a for n, a in ax.items() if not set(a) <= AX}, "source_mentions": [w for w in ("sorry", "axiom ", "native_decide", "admit") if w in re.sub(r"/-.*?-/", "", src, flags=re.S)]}
        exp = out / f"{mod}.ndjson"
        with open(exp, "wb") as f: e = subprocess.run(["lake", "env", "leanexport", mod, "--", *T[mod]], cwd=cwd, stdout=f)
        m["export"] = {"exit": e.returncode, "bytes": exp.stat().st_size, "sha256": hashlib.sha256(exp.read_bytes()).hexdigest()}
        if want: m["export"]["as_registered"] = m["export"]["sha256"] == want[mod]["sha256"]; ok &= m["export"]["as_registered"]
        good = b.returncode == rc == e.returncode == 0 and not m["missing"] and not m["beyond_permitted"] and not m["source_mentions"]; m["status"] = "PASS" if good else "FAIL"; ok &= good
        res["modules"][mod] = m; print(mod, m["status"], len(ax), "theorems; export", m["export"])
    core = (HERE / "core" / "RLCore.lean").read_text()
    with tempfile.TemporaryDirectory() as t:
        p = Path(t) / "c.lean"
        # N-5: an admitted proof must show in the axiom list
        p.write_text("theorem admitted : (1 : Nat) = 2 := by sorry\n#print axioms admitted\n"); r = sh(["lean", str(p)], t)
        res["controls"]["N-5"] = {"detected": "sorryAx" in r.stdout and not {"sorryAx"} <= AX}
        # N-6: the uniqueness theorem with 1/4 in place of 1/2
        old = "    obtain ⟨h1, h2⟩ := (family_iff hM a b c).2 ⟨1 / 2, by rw [h, T_half]⟩"; assert core.count("      ↔ rule a b c = step := by") == 1 and old in core
        p.write_text(core.replace("      ↔ rule a b c = step := by", "      ↔ rule a b c = T (1 / 4) := by")); r = sh(["lean", str(p)], t)
        bad = r.stdout + r.stderr; line = 1 + p.read_text()[:p.read_text().index("theorem exchange_unique")].count("\n")
        errs = [int(x) for x in re.findall(r"c\.lean:(\d+):\d+: error", bad)]
        res["controls"]["N-6"] = {"detected": r.returncode != 0 and bool(errs) and all(line <= x <= line + 25 for x in errs), "errors": len(errs)}
    ok &= all(c["detected"] for c in res["controls"].values()); res["ok"] = bool(ok); print(res["controls"], "ok" if ok else "NOT OK")
    (out / "lean-audit.json").write_text(json.dumps(res, indent=1) + "\n"); return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

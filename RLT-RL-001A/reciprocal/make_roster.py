"""Make roster.json.gz, the registered replay result, from the exports and RLT-RV's reader. Developer tool; the roster is sealed.

    python3 make_roster.py RLT_RV_CHECKOUT EXPORTS_DIR"""
import gzip, hashlib, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(Path(sys.argv[1]) / "src")); sys.path.insert(0, str(HERE))
from rlt_rv.backends import lean_export
import n7
T = json.loads((HERE.parent / "lean" / "theorems.json").read_text()); reg = json.loads((HERE.parent / "evidence" / "exports.json").read_text()); out = {"format": "rlt-rl-001a/roster/1", "modules": {}}
for mod, names in T.items():
    e = lean_export.read(str(Path(sys.argv[2]) / f"{mod}.ndjson")); assert e.sha256 == reg[mod]["sha256"], mod
    mem = {}
    for n in e.declarations: mem.setdefault(e.record_of(n), []).append(n)
    m = {"export_sha256": e.sha256, "records": [[r, k, sorted(mem[r])] for r, k in e.records], "theorems": {}}
    for n in names:
        cl, missing = e.closure({n}); assert not missing and e.record_of(n) == n
        m["theorems"][n] = {"statement_closure_sha256": e.statement_closure_sha256(n)[0], "axioms": sorted(e.axioms_in(cl))}
    out["modules"][mod] = m
    if mod == "RLCore":
        text, edited = n7.alter(Path(sys.argv[2]) / "RLCore.ndjson", e)
        dependents = sorted(r for r, _ in e.records if r != n7.TARGET and n7.TARGET in e.closure({r})[0]); assert edited == 1
        out["N-7"] = {"target": n7.TARGET, "value_taken_from": n7.SOURCE, "export_sha256": hashlib.sha256(text).hexdigest(), "dependents": dependents,
                      "diagnostic": {"oxilean": r"^TypeMismatch \{", "nanoda": r"^RL\.alternating_persists: assertion failed: self\.def_eq\(u, v\)", "nanoda-patched-candidate": r"^RL\.alternating_persists: assertion failed: self\.def_eq\(u, v\)"}}
b = json.dumps(out, separators=(",", ":"), sort_keys=True).encode(); (HERE / "roster.json.gz").write_bytes(gzip.compress(b, mtime=0))
print({m: (len(v["records"]), len(v["theorems"])) for m, v in out["modules"].items()}, out["N-7"], hashlib.sha256(b).hexdigest())

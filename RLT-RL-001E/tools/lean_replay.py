"""Replay a Lean export with OxiLean and both Nanoda builds through RLT-RV's accepted adapters (5b8a95e), then a control:
the proof of TARGET exchanged for the proof of SOURCE, which every engine must reject at TARGET and nowhere else.
    python3 lean_replay.py RLT_RV_DIR EXPORT OXILEAN NANODA_PINNED NANODA_PATCHED TARGET SOURCE OUT.json"""
import json, sys, tempfile
rv, path, oxi, npin, npat, T, S, out = sys.argv[1:9]; sys.path.insert(0, rv + "/src")
from rlt_rv.backends import engines, lean_export


def run(p):
    e = lean_export.read(p); res = {}
    for k, x in (("oxilean", oxi), ("nanoda", npin), ("nanoda-patched-candidate", npat)):
        r = engines.run_oxilean(x, p, e, timeout_s=3600, memory_mib=4096) if k == "oxilean" else engines.run_nanoda(x, p, e, name=k, timeout_s=3600, memory_mib=4096)
        res[k] = dict(status=r.status, outcomes={n: r.records[n]["outcome"] for n, _ in e.records})
    return e, res


e, res = run(path); old, new = e.declarations[T], e.declarations[S].value_ie; lines, n = [], 0
for l in open(path):
    if l.startswith('{"thm":'):
        d = json.loads(l)
        if (d["thm"]["type"], d["thm"]["value"]) == (old.type_ie, old.value_ie): d["thm"]["value"] = new; l = json.dumps(d, separators=(",", ":")) + "\n"; n += 1
    lines.append(l)
assert n == 1
with tempfile.NamedTemporaryFile("w", suffix=".ndjson", delete=False) as f: f.writelines(lines)
_, ctl = run(f.name)
summary = dict(export_sha256=e.sha256, records=len(e.records), target=T, swapped_in=S,
               export={k: dict(status=v["status"], all_pass=all(o == "PASS" for o in v["outcomes"].values()),
                               nonpass=sorted((x, o) for x, o in v["outcomes"].items() if o != "PASS")[:10]) for k, v in res.items()},
               control={k: dict(status=v["status"], nonpass=sorted((x, o) for x, o in v["outcomes"].items() if o != "PASS")[:10], rejected_exactly_target=[x for x, o in v["outcomes"].items() if o != "PASS"] == [T] and v["outcomes"][T] == "FAIL") for k, v in ctl.items()})
json.dump(summary, open(out, "w"), indent=1); print(json.dumps(summary))
ok = all(v["all_pass"] for v in summary["export"].values()) and all(v["rejected_exactly_target"] for v in summary["control"].values()); sys.exit(not ok)

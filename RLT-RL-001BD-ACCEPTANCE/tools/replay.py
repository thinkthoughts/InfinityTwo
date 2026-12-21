"""S11 and S12. Replay the 001B-001D2 export with independent checkers, through RLT-RV's accepted, unmodified interfaces.

    python3 replay.py run    RLT_RV EXPORT OUT OXILEAN NANODA_PINNED NANODA_PATCHED     record; judges nothing
    python3 replay.py verify OUT [--control]                                            judge against roster.json.gz; prints REPLAY_VERDICT=
    python3 replay.py roster RLT_RV EXPORT                                              developer: write the roster

OxiLean and the pinned Nanoda are the comparison; the patched Nanoda is a sensitivity run. Same pins and limits as 001A."""
import copy, gzip, hashlib, json, subprocess, sys, tempfile
from pathlib import Path
H = Path(__file__).resolve().parents[1]; RV = "5b8a95e3541be478cee18e3a52305681daa41641"; OXI = "906967a92fe89636fbf6c03b4baba748c0d30345"
TARGET, SOURCE = "QC.rational_one", "QC.rational_eight"; ENG = ("oxilean", "nanoda", "nanoda-patched-candidate"); KW = dict(timeout_s=900, memory_mib=4096)
sha = lambda b: hashlib.sha256(b).hexdigest(); load = lambda p: json.loads(gzip.decompress(Path(p).read_bytes()))
save = lambda p, d: Path(p).write_bytes(gzip.compress(json.dumps(d, sort_keys=True).encode(), mtime=0))


def reader(rv):
    git = lambda *c: subprocess.run(["git", "-C", rv, *c], capture_output=True, text=True).stdout.strip()
    if git("rev-parse", "HEAD") != RV or git("status", "--porcelain", "--untracked-files=no"): sys.exit("RLT-RV is not the clean pin")
    sys.path.insert(0, str(Path(rv).resolve() / "src")); from rlt_rv.backends import engines, lean_export, nanoda; return engines, lean_export, nanoda


def alter(path, exp):
    """The export with the proof of TARGET replaced by the proof of SOURCE: one record changed."""
    old, new = exp.declarations[TARGET], exp.declarations[SOURCE].value_ie; out, n = [], 0
    for l in Path(path).read_text().splitlines():
        if l.startswith('{"thm":'):
            d = json.loads(l)
            if (d["thm"]["type"], d["thm"]["value"]) == (old.type_ie, old.value_ie): d["thm"]["value"] = new; l = json.dumps(d, separators=(",", ":")); n += 1
        out.append(l)
    assert n == 1; return ("\n".join(out) + "\n").encode()


def roster(rv, path):
    _, L, _ = reader(rv); e = L.read(path); alt = alter(path, e)
    dep = sorted(r for r, _ in e.records if r != TARGET and TARGET in e.closure({r})[0]); assert not dep
    save(H / "roster.json.gz", dict(export_sha256=e.sha256, records=[r for r, _ in e.records], control_sha256=sha(alt), target=TARGET)); print(e.sha256, len(e.records), sha(alt))


def run(rv, path, out, *exe):
    E, L, Na = reader(rv); out = Path(out); out.mkdir(parents=True); ids = {}
    prov = json.loads((Path(exe[0]).parent / "build-provenance.json").read_text())
    if prov["executable_sha256"] != sha(Path(exe[0]).read_bytes()) or prov["source_commit"] != OXI: sys.exit("OxiLean identity mismatch")
    ids["oxilean"] = {k: prov[k] for k in ("version", "source_commit", "executable_sha256", "rust_toolchain")}
    for k, x, v in ((ENG[1], exe[1], "pinned"), (ENG[2], exe[2], "patched-candidate")):
        i = Na.identify(x)
        if i.variant != v: sys.exit(f"{x} is {i.variant}")
        ids[k] = i.to_dict()
    exp = L.read(path); res = dict(identities=ids, rlt_rv=RV, runs={})
    with tempfile.TemporaryDirectory() as t:
        a = Path(t) / "control.ndjson"; a.write_bytes(alter(path, exp)); kept = []; real = E.run_backend
        def rec(argv, **kw): r = real(argv, **kw); kept.append(r); return r           # as in O2 and 001A: unchanged call, streams kept
        E.run_backend = rec
        for name, p, e in (("export", path, exp), ("control", str(a), L.read(str(a)))):
            res["runs"][name] = dict(export_sha256=e.sha256, engines={})
            for k, x in zip(ENG, exe):
                r = E.run_oxilean(x, p, e, **KW) if k == "oxilean" else E.run_nanoda(x, p, e, name=k, **KW); b = kept.pop().get("stdout") or b""
                f = f"native-{name}-{k}.gz"; (out / f).write_bytes(gzip.compress(b, mtime=0))
                res["runs"][name]["engines"][k] = dict(status=r.status, native=f, native_sha256=sha(b), records=[[n, r.records[n]["outcome"], (r.records[n]["diagnostic"] or "")[:200] if r.records[n]["outcome"] != "PASS" else ""] for n, _ in e.records])
                print(name, k, r.status, r.resources.get("wall_s"), flush=True)
    save(out / "replay.json.gz", res)


def native(engine, b):
    """The verdicts in an engine's own report, read again without RLT-RV."""
    if engine == "oxilean": return {d["name"]: d["verdict"] == "verified" for d in json.loads(b)["decls"]}
    return {d["name"]: d["verdict"] == "verified" for d in map(json.loads, b.decode().splitlines())}


def judge(res, ros, which, out=None):
    r = res.get("runs", {}).get(which)
    if not r or r["export_sha256"] != ros["export_sha256" if which == "export" else "control_sha256"]: return "EVIDENCE"
    if tuple(r["engines"]) != ENG and set(r["engines"]) != set(ENG): return "EVIDENCE"
    worst = []
    for k, e in r["engines"].items():
        if [x[0] for x in e["records"]] != ros["records"] or e["status"] != "completed": return "EVIDENCE"
        if out:
            b = gzip.decompress((Path(out) / e["native"]).read_bytes()); own = native(k, b)
            if sha(b) != e["native_sha256"] or any(own.get(n) != (o == "PASS") for n, o, _ in e["records"]): return "EVIDENCE"
        for n, o, d in e["records"]:
            if which == "control" and n == ros["target"]:
                if o != "FAIL" or not d: return "CONTROL"
            elif o != "PASS": worst.append(o)
    return "VERIFIED" if not worst else next((o for o in ("FAIL", "ERROR", "TIMEOUT", "UNSUPPORTED", "NOT_RUN") if o in worst), "EVIDENCE")


def self_test(res, ros, which):
    """The judge must refuse each of these."""
    def mut(f): r = copy.deepcopy(res); f(r["runs"][which]["engines"], r["runs"][which]); return judge(r, ros, which)
    def cell(o): return lambda e, r: e["nanoda"]["records"][7].__setitem__(1, o)
    t = {"engine missing": mut(lambda e, r: e.pop("oxilean")), "record missing": mut(lambda e, r: e["nanoda"]["records"].pop(5)), "record renamed": mut(lambda e, r: e["oxilean"]["records"][3].__setitem__(0, "x")),
         "one FAIL": mut(cell("FAIL")), "one ERROR": mut(cell("ERROR")), "one NOT_RUN": mut(cell("NOT_RUN")), "unknown outcome": mut(cell("OK")), "other export": mut(lambda e, r: r.__setitem__("export_sha256", "0"))}
    if which == "control": t["fault accepted"] = mut(lambda e, r: [x.__setitem__(1, "PASS") for x in e["oxilean"]["records"] if x[0] == TARGET])
    return t


def verify(out, which):
    res, ros = load(Path(out) / "replay.json.gz"), load(H / "roster.json.gz"); v = judge(res, ros, which, out); t = self_test(res, ros, which)
    for k, e in res["runs"][which]["engines"].items():
        c = {}
        for _, o, _ in e["records"]: c[o] = c.get(o, 0) + 1
        print(k, c, [x for x in e["records"] if x[1] != "PASS"][:3])
    print("judge self-test", t); v = "EVIDENCE" if v == "VERIFIED" and "VERIFIED" in t.values() else v
    print(f"REPLAY_VERDICT={v}"); return {"VERIFIED": 0, "TIMEOUT": 3, "UNSUPPORTED": 3, "NOT_RUN": 3}.get(v, 1)


a = sys.argv[1:]
sys.exit(roster(*a[1:]) if a[0] == "roster" else run(*a[1:]) if a[0] == "run" else verify(a[1], "control" if "--control" in a else "export"))

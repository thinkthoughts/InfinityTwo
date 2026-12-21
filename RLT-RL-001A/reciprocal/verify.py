"""Hold a replay record to the registered result (roster.json.gz): every module, engine, record, theorem, outcome, and N-7.

    python3 -I verify.py REPLAY_DIR [--json OUT]

Prints REPLAY_VERDICT=VERIFIED | EVIDENCE | CONTROL | FAIL | ERROR | TIMEOUT | UNSUPPORTED | NOT_RUN; the first that applies in that
order after VERIFIED. Exit 0 VERIFIED; 1 EVIDENCE, CONTROL, FAIL, ERROR; 3 the rest. Every outcome is derived again from the
engine's own kept report, without RLT-RV. It holds a record to its registration; it cannot show that the engines were honest."""
import gzip, hashlib, json, re, sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent; ENGINES = {"oxilean": "primary", "nanoda": "primary", "nanoda-patched-candidate": "sensitivity"}
VOCAB = ("FAIL", "ERROR", "TIMEOUT", "UNSUPPORTED", "NOT_RUN", "PASS"); ORDER = ("EVIDENCE", "CONTROL") + VOCAB[:-1]
IDENT = {"rlt_rv_commit": "5b8a95e3541be478cee18e3a52305681daa41641", "limits": {"timeout_s": 900, "memory_mib": 4096}}
SPEC = "dc77329df900cfbcdd7ae556afd5290df44db9af3913b699e7d40da5cc05ec0c"
OXI = {"version": "0.1.7", "source_commit": "906967a92fe89636fbf6c03b4baba748c0d30345", "cargo_lock_sha256": "7a4e22b0d38ae539912aac04c33d82465f021f342ac673616ee5bc5e365c6a13", "rust_toolchain": "1.97.0"}
NAN = {"nanoda": ("nanoda-pinned", "pinned", "cf94c44954e71bc4085c49337491d23f49513b08"), "nanoda-patched-candidate": ("nanoda-patched-candidate", "patched-candidate", "7fa75d0c7ee002e5c472e831088308d71f6d14aa")}
NATIVE = {"verified": "PASS", "rejected": "FAIL", "unsupported": "UNSUPPORTED", "error": "ERROR"}


class Judge:
    def __init__(s, d, roster): s.d, s.R, s.found, s.counts = Path(d), roster, {k: [] for k in ORDER}, {}
    def note(s, kind, text): s.found[kind].append(text)
    def same(s, what, got, want, kind="EVIDENCE"):
        if got != want: s.note(kind, f"{what}: {str(got)[:120]} registered {str(want)[:120]}")
        return got == want

    def native(s, where, eng, x, records, export_sha):
        """record -> (outcome, detail) from the engine's report; a record it does not settle is absent."""
        n = x["native"]; b = gzip.decompress((s.d / n["file"]).read_bytes())
        if hashlib.sha256(b).hexdigest() != n["sha256"] or len(b) != n["bytes"]: s.note("EVIDENCE", f"{where}: the engine report differs from its digest"); return {}
        got, stopped = {}, x["status"] != "completed"
        if eng == "oxilean":
            try: doc = json.loads(b)
            except ValueError:
                if not stopped: s.note("EVIDENCE", f"{where}: unreadable report")
                return {}
            s.same(f"{where} report input", doc["input"]["sha256"], export_sha); names = [q["name"] for q in doc["decls"]]
            if names != [r[0] for r in records]: s.note("EVIDENCE", f"{where}: the report's records are not the registered ones, in order")
            return {q["name"]: (NATIVE[q["verdict"]], q["detail"]) for q in doc["decls"]}
        seen = {}
        lines = b.decode().splitlines()
        for i, l in enumerate(lines):
            try: q = json.loads(l)
            except ValueError:
                if stopped and i == len(lines) - 1: break
                s.note("EVIDENCE", f"{where}: unreadable report line {i + 1}"); return {}
            if q["name"] in seen: s.note("EVIDENCE", f"{where}: {q['name']} reported twice")
            seen[q["name"]] = (NATIVE[q["verdict"]], q["detail"])
        members = {m for r in records for m in r[2]}
        if set(seen) - members or (not stopped and set(seen) != members): s.note("EVIDENCE", f"{where}: the report's declarations are not the registered ones")
        for name, _, mem in records:
            v = [seen.get(m) for m in mem]
            if None in v: continue
            i = next((i for o in ("FAIL", "ERROR", "UNSUPPORTED") for i, y in enumerate(v) if y[0] == o), 0); got[name] = (v[i][0], f"{mem[i]}: {v[i][1]}")
        return got

    def module(s, mod, m, r):
        s.same(f"{mod} export", m["export_sha256"], r["export_sha256"]); names = [x[0] for x in r["records"]]; s.same(f"{mod} record count", m["records"], len(names))
        s.same(f"{mod} engines", sorted(m["engines"]), sorted(ENGINES)); s.same(f"{mod} theorems", sorted(m["targets"]), sorted(r["theorems"]))
        for t, w in r["theorems"].items():
            x = m["targets"].get(t, {}); s.same(f"{t} statement", x.get("statement_closure_sha256"), w["statement_closure_sha256"]); s.same(f"{t} axioms", x.get("axioms"), w["axioms"]); s.same(f"{t} engines", sorted(x.get("outcome", {})), sorted(ENGINES))
        for label in ("primary", "sensitivity"):
            on = [k for k, l in ENGINES.items() if l == label and m["engines"].get(k, {}).get("status") != "not_run"]; f = s.d / f"{mod}-{label}.json.gz"
            for k in (k for k, l in ENGINES.items() if l == label and k not in on):
                s.note("NOT_RUN", f"{mod} {k}: declared not run")
                for t in m["targets"]: s.same(f"{t} {k}", m["targets"][t]["outcome"].get(k), {"local": "NOT_RUN", "closure": "NOT_RUN"})
            if not on:
                if f.exists(): s.note("EVIDENCE", f"{f.name} exists for engines declared not run")
                continue
            c = json.loads(gzip.decompress(f.read_bytes())); s.same(f"{f.name} export", c["export"]["sha256"], r["export_sha256"]); s.same(f"{f.name} engines", sorted(e["engine"] for e in c["engines"]), sorted(on))
            s.same(f"{f.name} specification", c["outcome_spec"]["sha256"], SPEC); rows = c["rows"]
            if [[q["record"], q["kind"]] for q in rows] != [x[:2] for x in r["records"]]: s.note("EVIDENCE", f"{f.name}: the records are not the registered ones, in order")
            by = {q["record"]: q for q in rows}; run = {e["engine"]: e for e in c["engines"]}
            for k in on:
                x = m["engines"][k]; w = f"{mod} {k}"; nat = s.native(w, k, x, r["records"], r["export_sha256"]); loc, clo = Counter(), Counter()
                s.same(f"{w} status", x["status"], run[k]["status"]); done = x["status"] == "completed"
                for name in names:
                    q = by.get(name)
                    if q is None: continue
                    if sorted(q["cells"]) != sorted(on) or sorted(q["closure"]) != sorted(on): s.note("EVIDENCE", f"{w} {name}: engines {sorted(q['cells'])}"); continue
                    l, z = q["cells"][k].get("outcome"), q["closure"][k].get("outcome"); loc[l] += 1; clo[z] += 1
                    if l not in VOCAB or z not in VOCAB: s.note("EVIDENCE", f"{w} {name}: outcome missing or unknown: {l} / {z}"); continue
                    n = nat.get(name, (None,))[0]
                    if n is None and (l in ("PASS", "FAIL") or done): s.note("EVIDENCE", f"{w} {name}: {l} without a verdict in the engine's report")
                    elif n is not None and n != l and not (x["status"] == "failed" and l == "ERROR"): s.note("EVIDENCE", f"{w} {name}: {l} recorded, the engine's report says {n}")
                    if (l != "PASS" and z == "PASS") or (l == "FAIL" and z != "FAIL"): s.note("EVIDENCE", f"{w} {name}: closure {z} with local {l}")
                    if l != "PASS": s.note(l, f"{w} {name}")
                if set(loc) == {"PASS"}:
                    if set(clo) != {"PASS"}: s.note("EVIDENCE", f"{w}: closure {dict(clo)} although every record is PASS")
                    if not done or x["native"]["exit_code"] != 0 or x["native"]["timed_out"]: s.note("EVIDENCE", f"{w}: all PASS from a run that did not complete cleanly")
                s.same(f"{w} summary local", x["local"], dict(loc)); s.same(f"{w} summary closure", x["closure"], dict(clo)); s.counts[w] = {"local": dict(loc), "closure": dict(clo)}
                for t in r["theorems"]:
                    if t in by and t in m["targets"]: s.same(f"{t} {k} summary", m["targets"][t]["outcome"].get(k), {"local": by[t]["cells"].get(k, {}).get("outcome"), "closure": by[t]["closure"].get(k, {}).get("outcome")})
            if label == "primary": s.same(f"{mod} row classes", m["row_classes"], dict(Counter(q["class"] for q in rows)))

    def n7(s, x, core):
        w = s.R["N-7"]; r = s.R["modules"]["RLCore"]["records"]
        if core.get("status") == "not_run":
            if x.get("status") != "not_run": s.note("CONTROL", "N-7 recorded although RLCore was not run")
            return
        for k in ("target", "value_taken_from", "export_sha256"): s.same(f"N-7 {k}", x.get(k), w[k], "CONTROL")
        s.same("N-7 edited records", x.get("edited_records"), 1, "CONTROL")
        if not (s.same("N-7 engines", sorted(x.get("engines", {})), sorted(ENGINES), "CONTROL") and s.same("N-7 outcomes", sorted(x.get("outcome", {})), sorted(ENGINES), "CONTROL")): return
        for k in ENGINES:
            e = x["engines"][k]; skipped = core["engines"].get(k, {}).get("status") == "not_run"
            if skipped or e["status"] == "not_run":
                if not (skipped and e["status"] == "not_run" and x["outcome"][k] == "NOT_RUN"): s.note("CONTROL", f"N-7 {k}: not run here and run on RLCore, or the reverse")
                continue
            before = len(s.found["EVIDENCE"]); got = s.native(f"N-7 {k}", k, e, r, w["export_sha256"])
            if len(s.found["EVIDENCE"]) > before: s.note("CONTROL", f"N-7 {k}: its report is not usable"); s.found["CONTROL"] += s.found["EVIDENCE"][before:]; del s.found["EVIDENCE"][before:]
            o, d = got.get(w["target"], (None, "")); s.same(f"N-7 {k} recorded", x["outcome"][k], "FAIL", "CONTROL"); s.same(f"N-7 {k} report", o, "FAIL", "CONTROL"); s.same(f"N-7 {k} status", (e["status"], e["native"]["exit_code"]), ("completed", 1), "CONTROL")
            for text in (d or "", x["diagnostic"].get(k, "")):
                if not re.search(w["diagnostic"][k], text): s.note("CONTROL", f"N-7 {k}: rejected for another reason: {text[:100]}")
            other = sorted(q[0] for q in r if q[0] != w["target"] and got.get(q[0], (None,))[0] != "PASS"); s.same(f"N-7 {k} other records not PASS", other, [], "CONTROL")

    def run(s):
        S = json.loads((s.d / "summary.json").read_text()); s.same("format", S["format"], "rlt-rl-001a/replay/2"); s.same("modules", sorted(S["modules"]), sorted(s.R["modules"])); I = S["identities"]
        for k, v in IDENT.items(): s.same(k, I.get(k), v)
        s.same("specification", I["outcome_spec"]["sha256"], SPEC); used = {k for m in S["modules"].values() if m["status"] == "run" for k, e in m["engines"].items() if e["status"] != "not_run"}
        if "oxilean" in used: s.same("OxiLean identity", {k: I.get("oxilean", {}).get(k) for k in OXI}, OXI)
        for k, (key, variant, tree) in NAN.items():
            if k in used: s.same(f"{key} identity", [I.get(key, {}).get(f) for f in ("variant", "nanoda_tree", "toolchain", "nanoda_commit")], [variant, tree, "1.97.0", "7aa17cf6d5aca6a298db935f5a317076db2d1e25"])
        for mod, r in s.R["modules"].items():
            m = S["modules"].get(mod)
            if m is None: continue
            if m["status"] == "not_run": s.note("NOT_RUN", f"{mod}: declared not run")
            else: s.module(mod, m, r)
        if "N-7" not in S: s.note("CONTROL", "N-7 absent")
        elif "RLCore" in S["modules"]: s.n7(S["N-7"], S["modules"]["RLCore"])


def verify(d, roster=None):
    j = Judge(d, roster or json.loads(gzip.decompress((HERE / "roster.json.gz").read_bytes())))
    try: j.run()
    except (OSError, KeyError, TypeError, ValueError, AttributeError, EOFError) as e: j.note("EVIDENCE", f"record incomplete or malformed: {type(e).__name__}: {e}")
    verdict = next((k for k in ORDER if j.found[k]), "VERIFIED")
    return {"format": "rlt-rl-001a/replay-verdict/1", "verdict": verdict, "problem_counts": {k: len(v) for k, v in j.found.items() if v}, "problems": {k: v[:20] for k, v in j.found.items() if v}, "outcomes": j.counts}


if __name__ == "__main__":
    v = verify(sys.argv[1])
    if "--json" in sys.argv: Path(sys.argv[sys.argv.index("--json") + 1]).write_text(json.dumps(v, indent=1) + "\n")
    for k, p in v["problems"].items(): print("\n".join(f"{k}: {t}" for t in p))
    for w, c in v["outcomes"].items(): print(f"{w}: local {c['local']} closure {c['closure']}")
    print(f"REPLAY_VERDICT={v['verdict']}"); sys.exit(0 if v["verdict"] == "VERIFIED" else 3 if v["verdict"] in ("TIMEOUT", "UNSUPPORTED", "NOT_RUN") else 1)

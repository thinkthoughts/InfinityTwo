#!/usr/bin/env python3
"""Correction 005: reproduction controls R5-*, adversarial regression controls A5-*, positive controls P5-04 ... P5-06.

usage: gaps005.py REPO OUT_JSON [--drivers UPSTREAM]
REPO is a clean clone at the commit under test. Base-commit tools are taken with git show 093bfdd:...
--drivers runs the shell-level cases (G-06, G-07, G-07b) once each against verify004.sh and verify005.sh, using
pristine clones made from UPSTREAM (about four minutes); without it those cases are listed as NOT_RUN.
Every fixture is synthetic and lives in a private temporary folder; a fixture's ACCEPTED_SCOPED is evidence
of the tool's logic only. Last line: CONTROLS005=PASS | FAIL.
"""
import hashlib, json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

REPO, OUTJ = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
UPSRC = Path(sys.argv[sys.argv.index("--drivers") + 1]).resolve() if "--drivers" in sys.argv else None
BASE = "093bfddb7fcd38ff460ae36ba18a49f9da6f3183"
CAND = "8a02d03d1263282fca0ff7a45af7e63d76fcbbb6"
RECON_COMMIT = "7e6f4b7e6c9b08e2393b16f6b52d801244e383fb"
A3 = REPO / "RLT-RL-ACCEPT-003A"; E4 = A3 / "correction-004/evidence"; C5 = A3 / "correction-005"
T = Path(tempfile.mkdtemp(prefix="gaps005."))
sha_b = lambda b: hashlib.sha256(b).hexdigest()
sha_f = lambda p: sha_b(Path(p).read_bytes())
git = lambda *a: subprocess.run(["git", "-C", str(REPO), *a], capture_output=True, check=True).stdout
results = []


def record(cid, gap, expect, got, ok):
    results.append({"control": cid, "gap": gap, "expected": expect, "observed": got, "pass": bool(ok)})
    print(f"{cid:8} {gap:6} {'PASS' if ok else 'FAIL'}  observed: {got}")


def run(cmd, **kw):
    p = subprocess.run(cmd, capture_output=True, text=True, **kw)
    last = (p.stdout.strip().splitlines() or [""])[-1]
    return p, last


# ---------------------------------------------------------------- verifier cases
old_v = T / "verify004_base.py"; old_v.write_bytes(git("show", f"{BASE}:RLT-RL-ACCEPT-003A/correction-004/tools/verify004.py"))
new_v = C5 / "tools/verify005.py"; FULL = C5 / "rosters/full.json"; QUICK = C5 / "rosters/quick.json"
FILES = ("c004.jsonl", "c004-ce1-noenum.jsonl", "py004.jsonl", "pvnp_ast.jsonl")


def fresh(name, mutate=None, files=FILES, extra=None):
    d = T / name; d.mkdir()
    for f in files:
        shutil.copy(E4 / f, d / f)
    if mutate:
        mutate(d)
    if extra:
        (d / extra).write_text("{}\n")
    return d


def old(committed, fr):
    p, last = run([sys.executable, "-I", "-B", str(old_v), str(committed), str(fr)])
    return last if last.startswith("VERIFY004=") else ("TRACEBACK " + (p.stderr.strip().splitlines() or ["?"])[-1][:120])


def new(fr, roster=FULL, committed=E4):
    p, last = run([sys.executable, "-I", "-B", str(new_v), str(roster), str(committed), str(fr)])
    return last


def lines_edit(path, fn):
    L = path.read_text().splitlines(); L = fn(L); path.write_text("\n".join(L) + "\n")


cases = [
    ("01", "G-01", fresh("v01", files=FILES[:2] + FILES[3:]), E4),
    ("02", "G-02", fresh("v02", lambda d: lines_edit(d / "c004.jsonl", lambda L: L[:100])), E4),
    ("03", "G-03", fresh("v03", lambda d: lines_edit(d / "c004.jsonl", lambda L: L + [L[0]])), E4),
    ("04", "G-04", fresh("v04", lambda d: lines_edit(d / "py004.jsonl", lambda L: L + ['{"id":"F1-m1","method":"A-PROD","result":{}}'])), E4),
    ("05", "G-05", fresh("v05", extra="c004-extra.jsonl"), E4),
]


def drop_certify(d):
    def f(L):
        i = next(i for i, x in enumerate(L) if '"certify"' in x)
        r = json.loads(L[i]); r["result"]["phases"].pop("certify"); L[i] = json.dumps(r, separators=(",", ":")); return L
    lines_edit(d / "py004.jsonl", f)


cases.append(("08", "G-08", fresh("v08", drop_certify), E4))
for n, gap, fr, cm in cases:
    o, nw = old(cm, fr), new(fr, committed=cm)
    record(f"R5-{n}", gap, "base tool misses the breach (SAME or traceback)", o, o == "VERIFY004=SAME" or o.startswith("TRACEBACK"))
    record(f"A5-{n}", gap, "VERIFY005=INVALID or DIFFERENT", nw, nw in ("VERIFY005=INVALID", "VERIFY005=DIFFERENT"))
# malformed line (not JSON) as a second G-04 case, and a duplicated committed record (G-03 on the committed side)
fr = fresh("v04b", lambda d: lines_edit(d / "pvnp_ast.jsonl", lambda L: L + ["{not json"]))
o, nw = old(E4, fr), new(fr)
record("R5-04b", "G-04", "traceback, no verdict", o, o.startswith("TRACEBACK")); record("A5-04b", "G-04", "VERIFY005=INVALID", nw, nw == "VERIFY005=INVALID")
cm = fresh("v03c", lambda d: lines_edit(d / "pvnp_ast.jsonl", lambda L: L + [L[0]])); fr = fresh("v03f")
o, nw = old(cm, fr), new(fr, committed=cm)
record("R5-03c", "G-03", "base tool misses a committed duplicate", o, o == "VERIFY004=SAME"); record("A5-03c", "G-03", "VERIFY005=INVALID", nw, nw == "VERIFY005=INVALID")
# positive and quick-roster cases
nw = new(fresh("p01")); record("P5-01", "-", "committed evidence against itself, full roster: VERIFY005=SAME", nw, nw == "VERIFY005=SAME")
q = json.loads(QUICK.read_text())["files"]


def to_quick(d, drop=0):
    for f in FILES:
        want = {tuple(k) for k in q[f]}
        keep = []
        for line in (d / f).read_text().splitlines():
            r = json.loads(line)
            k = (r["base"], r["b"]) if f == "pvnp_ast.jsonl" else ((r["id"], r["method"], r["variant"]) if f == "c004-ce1-noenum.jsonl" else (r["id"], r["method"]))
            if k in want:
                keep.append(line)
        if f == "c004.jsonl" and drop:
            keep = keep[:-drop]
        (d / f).write_text("\n".join(keep) + "\n")


nw = new(fresh("pq", to_quick), roster=QUICK)
record("P5-02s", "-", "quick roster, exact subset: VERIFY005=SAME", nw, nw == "VERIFY005=SAME")
nw = new(fresh("aq", lambda d: to_quick(d, drop=1)), roster=QUICK)
record("A5-02q", "G-02", "quick roster less one record: VERIFY005=INVALID", nw, nw == "VERIFY005=INVALID")
nw = new(fresh("aq2"), roster=QUICK)
record("A5-02u", "G-02", "full evidence against quick roster (unexpected records): VERIFY005=INVALID", nw, nw == "VERIFY005=INVALID")

# ---------------------------------------------------------------- scoped receipt cases
old_s = T / "scoped_receipt_base.py"; old_s.write_bytes(git("show", f"{BASE}:RLT-RL-ACCEPT-003A/tools/scoped_receipt.py"))
new_s = A3 / "tools/scoped_receipt.py"
HEADC = git("rev-parse", "HEAD").decode().strip()
at = lambda rel: git("show", f"HEAD:{rel}")
DEVFP = json.loads(at("RLT-RL-ACCEPT-003A/correction-005/evidence/developer-host.json"))["host_fingerprints"]


def fixture(name, adopt="good", book="good", fp="f" * 64, mode="full"):
    base = T / name; out, rep, vr = base / "out", base / "rep", base / "vr"
    for d in (out / "work/out", rep, vr):
        d.mkdir(parents=True)
    (out / "receipt.tsv").write_text(f"candidate\t{CAND}\nacceptance_commit\t{RECON_COMMIT}\n\nREPRODUCTION\tDIFFERENT\nANSWER_CORRECTNESS\tCERTIFIED\n"
                                     "CONTROL_COMPLETENESS\tINCOMPLETE_AS_REGISTERED\nBOOKKEEPING\tAGREED\nACCEPTANCE\tNOT_SAME\n")
    (out / "receipt.json").write_text(json.dumps({"ACCEPTANCE": "NOT_SAME", "REPRODUCTION": {"status": "DIFFERENT"}, "ANSWER_CORRECTNESS": {"status": "CERTIFIED"},
                                                  "CONTROL_COMPLETENESS": {"status": "INCOMPLETE_AS_REGISTERED"}, "BOOKKEEPING": {"status": "AGREED"}}))
    (out / "compare-strict.json").write_text('{"verdict":"DIFFERENT"}\n'); (out / "work/out/c.jsonl").write_text('{"fixture":1}\n')
    (out / "work/out/summary.json").write_text('{"fixture":1}\n')
    ins = {rel: sha_f(out / rel) for rel in ("receipt.tsv", "compare-strict.json", "work/out/c.jsonl", "work/out/summary.json")}
    cats = {"E-1": list(range(414)), "E-2": list(range(4)), "MACHINE_DEPENDENT": list(range(140)), "H-derived": list(range(3))}
    (rep / "reconciliation.json").write_text(json.dumps({"inputs_sha256": ins, "categories": cats, "unexplained": [],
                                                          "counts": {k: len(v) for k, v in cats.items()} | {"UNEXPLAINED": 0}, "RECONCILIATION": "RECONCILED"}))
    steps = {"checkout-before": "CLEAN", "python": "SAME", "seal": "SAME", "seal-tests": "PASS", "reconcile-tests": "PASS", "e1-rederive": "SAME",
             "reconcile": "RECONCILED", "checkout-after": "CLEAN"}
    (rep / "reconciliation-receipt.tsv").write_text(f"candidate\t{CAND}\nacceptance_commit\t{RECON_COMMIT}\nreplay_out\t{out}\n\n"
        + "".join(f"{k}\t{v}\n" for k, v in steps.items()) + f"\nreplay receipt, unchanged\t{ins['receipt.tsv']}\n\nRECONCILIATION\tRECONCILED\n")
    c4 = at("RLT-RL-ACCEPT-003A/correction-004/evidence/controls004.json"); (vr / "controls004.json").write_bytes(c4)
    (vr / "verify-report.json").write_text(json.dumps({"mode": mode, "roster_sha256": sha_b(at("RLT-RL-ACCEPT-003A/correction-005/rosters/full.json")),
        "acceptance_commit": HEADC, "candidate": CAND, "upstream_heads": {"3SAT": "348d7a258546cbcd83fa00bd0e8013d37cedd1d5", "pvnp": "1c6810de094eb55497c94e315417175d88ae46fa"},
        "host_fingerprint": fp, "checks": {"pins": "OK", "checkout-before": "OK", "checkout-after": "OK"}, "VERIFY005": "SAME", "CONTROLS004": "PASS",
        "VERIFY005_REPORT": "SAME", "controls004_sha256": sha_b(c4)}))
    if book == "good":
        (out / "bookkeeping-verdict.txt").write_text(f"AGREED\nacceptor: fixture acceptor\ndate: 2026-12-27\nreviewed: CORRECTION-004.md {sha_b(at('RLT-RL-ACCEPT-003A/CORRECTION-004.md'))}\n")
    elif book:
        (out / "bookkeeping-verdict.txt").write_text(book)
    if adopt == "good":
        (out / "amendment-001-adopted.txt").write_text(f"ADOPTED\nacceptor: fixture acceptor\ndate: 2026-12-27\namendment_sha256: {sha_b(at('RLT-RL-ACCEPT-003A/ACCEPTANCE-AMENDMENT-001.md'))}\n")
    elif adopt:
        (out / "amendment-001-adopted.txt").write_text(adopt)
    return out, rep, vr


def run_new(out, rep, vr, tag):
    dest = T / f"dest-{tag}"
    p, last = run([sys.executable, "-I", "-B", str(new_s), str(out), str(rep), str(vr / "verify-report.json"), str(dest)])
    doc = json.loads((dest / "scoped-receipt.json").read_text()) if (dest / "scoped-receipt.json").is_file() else {}
    failing = sorted(k.split()[0] for k, v in doc.get("conditions", {}).items() if not v["holds"])
    return last, failing, doc


def run_old(out, rep, vr):
    o2 = out.parent / "out-old"; shutil.copytree(out, o2)
    p, last = run([sys.executable, "-I", "-B", str(old_s), str(o2), str(rep), str(vr / "controls004.json")])
    return last if last.startswith("SCOPED_ACCEPTANCE=") else ("TRACEBACK " + (p.stderr.strip().splitlines() or ["?"])[-1][:120])


# positive
f = fixture("p04"); last, failing, _ = run_new(*f, "p04")
record("P5-04", "-", "honest synthetic fixture: ACCEPTED_SCOPED (fixture only)", f"{last} failing={failing}", last == "SCOPED_ACCEPTANCE=ACCEPTED_SCOPED")
f = fixture("p05", adopt=None); last, failing, _ = run_new(*f, "p05")
record("P5-05", "-", "adoption file absent: NOT_ADOPTED", last, last == "SCOPED_ACCEPTANCE=NOT_ADOPTED")


def breaker(cid):
    out, rep, vr = fixture(f"p06-{cid}")
    if cid == "C-1":
        (rep / "reconciliation-receipt.tsv").write_text((rep / "reconciliation-receipt.tsv").read_text().replace("seal-tests\tPASS", "seal-tests\tFAIL"))
    if cid == "C-2":
        r = json.loads((rep / "reconciliation.json").read_text()); r["counts"]["E-2"] = 5; (rep / "reconciliation.json").write_text(json.dumps(r))
    if cid == "C-3":
        j = json.loads((out / "receipt.json").read_text()); j["ANSWER_CORRECTNESS"]["status"] = "FAILURES"; (out / "receipt.json").write_text(json.dumps(j))
    if cid == "C-4":
        c = json.loads((vr / "controls004.json").read_text()); c["controls"] = c["controls"][:7]; (vr / "controls004.json").write_text(json.dumps(c))
    if cid == "C-5":
        (out / "bookkeeping-verdict.txt").write_text("OBJECTION see notes\nacceptor: x\ndate: 2026-12-27\nreviewed: none\n")
    if cid == "C-7":
        v = json.loads((vr / "verify-report.json").read_text()); v["checks"]["checkout-after"] = "FAILED"; (vr / "verify-report.json").write_text(json.dumps(v))
    return out, rep, vr


for cid in ("C-1", "C-2", "C-3", "C-4", "C-5", "C-7"):
    last, failing, _ = run_new(*breaker(cid), f"p06-{cid}")
    record(f"P5-06{cid[-1]}", "-", f"only {cid} broken: NOT_ACCEPTED_SCOPED with exactly {cid} failing", f"{last} failing={failing}",
           last == "SCOPED_ACCEPTANCE=NOT_ACCEPTED_SCOPED" and failing == [cid])

# reproductions and adversarial cases
def case(n, gap, expect_old, build, expect_new, extra_old=True):
    out, rep, vr = build()
    o = run_old(out, rep, vr) if extra_old else None
    last, failing, doc = run_new(out, rep, vr, f"a{n}")
    if o is not None:
        record(f"R5-{n}", gap, expect_old, o, o == "SCOPED_ACCEPTANCE=ACCEPTED_SCOPED" or o.startswith("TRACEBACK"))
    ok = expect_new(last, failing, doc)
    record(f"A5-{n}", gap, "condition fails with its reason, receipt written", f"{last} failing={failing}", ok and (T / f"dest-a{n}/scoped-receipt.tsv").is_file())


case("09", "G-09", "base tool adopts on 'ADOPTED WITH CHANGES'", lambda: fixture("a09", adopt="ADOPTED WITH CHANGES: keep C-5 open\n"),
     lambda l, f, d: l == "SCOPED_ACCEPTANCE=NOT_ADOPTED")
case("09b", "G-09", "base tool adopts on 'ADOPTEDX'", lambda: fixture("a09b", adopt="ADOPTEDX\n"), lambda l, f, d: l == "SCOPED_ACCEPTANCE=NOT_ADOPTED")
case("10", "G-10", "base tool takes AGREED from receipt.json over the acceptor's file", lambda: fixture("a10", book="AGREED? to be decided\n"),
     lambda l, f, d: "C-5" in f)
case("11", "G-11", "base tool accepts an unbound reconciliation", lambda: (lambda o, r, v: ((r / "reconciliation.json").write_text(
    json.dumps({"RECONCILIATION": "RECONCILED", "counts": {"E-1": 414, "E-2": 4, "MACHINE_DEPENDENT": 140, "H-derived": 3, "UNEXPLAINED": 0}})),
    (r / "reconciliation-receipt.tsv").unlink(), (o, r, v))[-1])(*fixture("a11")), lambda l, f, d: "C-1" in f)
case("12", "G-12", "base tool accepts a forged one-line control report", lambda: (lambda o, r, v: ((v / "controls004.json").write_text('{"controls":[{"pass":true}]}'),
    (o, r, v))[-1])(*fixture("a12")), lambda l, f, d: "C-4" in f)
case("13", "G-13", "base tool accepts with no verification report", lambda: (lambda o, r, v: ((v / "verify-report.json").unlink(), (o, r, v))[-1])(*fixture("a13")),
     lambda l, f, d: "C-7" in f)
case("14", "G-14", "base tool raises on malformed reconciliation.json", lambda: (lambda o, r, v: ((r / "reconciliation.json").write_text("{not json"), (o, r, v))[-1])(*fixture("a14")),
     lambda l, f, d: "C-1" in f and "C-2" in f)
case("15", "S-R5", "-", lambda: fixture("a15", mode="quick"), lambda l, f, d: "C-7" in f, extra_old=False)
case("16", "S-R5", "-", lambda: fixture("a16", fp=DEVFP[0]), lambda l, f, d: "C-7" in f, extra_old=False)
case("17", "S-R3", "-", lambda: (lambda o, r, v: ((r / "reconciliation-receipt.tsv").write_text((r / "reconciliation-receipt.tsv").read_text().replace(CAND, "0" * 40)),
    (o, r, v))[-1])(*fixture("a17")), lambda l, f, d: "C-1" in f, extra_old=False)
case("18", "S-R1", "-", lambda: fixture("a18", adopt="ADOPTED\nacceptor: x\ndate: 2026-12-27\namendment_sha256: " + "0" * 64 + "\n"),
     lambda l, f, d: l == "SCOPED_ACCEPTANCE=NOT_ADOPTED", extra_old=False)
case("19", "S-R3", "-", lambda: (lambda o, r, v: ((o / "work/out/c.jsonl").write_text('{"fixture":2}\n'), (o, r, v))[-1])(*fixture("a19")),
     lambda l, f, d: "C-1" in f, extra_old=False)

# ---------------------------------------------------------------- driver cases (G-06, G-07, G-07b)
if UPSRC:
    def pristine(name):
        u = T / name / "up"
        for d, pin in (("3SAT", "348d7a258546cbcd83fa00bd0e8013d37cedd1d5"), ("pvnp", "1c6810de094eb55497c94e315417175d88ae46fa")):
            subprocess.run(["git", "clone", "-q", str(UPSRC / d), str(u / d)], check=True)
            subprocess.run(["git", "-C", str(u / d), "checkout", "-q", "--detach", pin], check=True)
        return u.parent

    def ignored(u):
        return sorted(subprocess.run(["git", "-C", str(u / d), "status", "--porcelain", "--ignored"], capture_output=True, text=True).stdout.split("\n") for d in ("3SAT", "pvnp"))

    w = pristine("w-old"); before = ignored(w / "up")
    p, _ = run(["sh", str(A3 / "correction-004/verify004.sh"), str(w), "--ful"], cwd=str(REPO))
    ran_quick = "== recompute (--ful)" in p.stdout or "recompute (quick)" in p.stdout or "VERIFY004=SAME" in p.stdout
    record("R5-06", "G-06", "base driver runs on '--ful' without refusing", f"exit {p.returncode}, verdict line {'VERIFY004=SAME' in p.stdout}", p.returncode == 0 and ran_quick)
    record("R5-07", "G-07", "base driver writes WORK/tmp004", f"tmp004 exists: {(w / 'tmp004').exists()}", (w / "tmp004").exists())
    after = ignored(w / "up")
    record("R5-07b", "G-07b", "base driver leaves __pycache__ in the upstream clone", f"ignored entries before {sum(len([x for x in s if x]) for s in before)}, after {sum(len([x for x in s if x]) for s in after)}",
           after != before and any("__pycache__" in x for s in after for x in s))
    w2 = pristine("w-new"); before = ignored(w2 / "up"); lst = lambda: subprocess.run(["sh", "-c", f"cd {w2} && find . -path '*/.git' -prune -o -print | LC_ALL=C sort"], capture_output=True, text=True).stdout
    l0 = lst()
    p, last = run(["sh", str(C5 / "verify005.sh"), "--ful", str(w2 / "up"), str(T / "rep-ful")])
    record("A5-06", "G-06", "mode '--ful' refused, exit nonzero, no report folder", f"exit {p.returncode}, {last}, report folder exists {(T / 'rep-ful').exists()}",
           p.returncode == 2 and last == "VERIFY005_REPORT=REFUSED" and not (T / "rep-ful").exists())
    p, last = run(["sh", str(C5 / "verify005.sh"), "quick", str(w2 / "up"), str(T / "rep-q")])
    record("P5-02", "-", "fresh quick recomputation: VERIFY005_REPORT=SAME", last, last == "VERIFY005_REPORT=SAME")
    record("A5-07", "G-07", "the folder holding the upstream clones is unchanged", f"listing equal {lst() == l0}", lst() == l0)
    record("A5-07b", "G-07b", "no ignored entries appear in the upstream clones", f"ignored before == after: {ignored(w2 / 'up') == before}", ignored(w2 / "up") == before)
else:
    for cid in ("R5-06", "R5-07", "R5-07b", "A5-06", "P5-02", "A5-07", "A5-07b"):
        results.append({"control": cid, "pass": None, "observed": "NOT_RUN (no --drivers)"})

shutil.rmtree(T, ignore_errors=True)
ran = [r for r in results if r["pass"] is not None]
ok = all(r["pass"] for r in ran)
OUTJ.write_text(json.dumps({"base": BASE, "controls": results, "ran": len(ran), "passed": sum(r["pass"] for r in ran),
                            "CONTROLS005": "PASS" if ok else "FAIL"}, indent=1) + "\n")
print(f"ran {len(ran)}, passed {sum(r['pass'] for r in ran)}")
print("CONTROLS005=" + ("PASS" if ok else "FAIL"))

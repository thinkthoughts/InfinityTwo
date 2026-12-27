#!/usr/bin/env python3
"""Correction 006: controls R6-*, P6-*, A6-* for scoped_receipt.py revision 3, on genuine fixtures (rule R6-4).

usage: gaps006.py REPO OUT_JSON
REPO is a clean clone at the commit under test. The fixture's replay is the sealed evidence with errata E-1 and E-2
applied, finished by the real writers: strict_verify.py (compare-strict.json), receipt.py (receipt.tsv, receipt.json)
and reconcile.sh (the reconciliation report). The verification report is Correction 005's committed developer full
report, written by verify005.sh, with its host fingerprint replaced. Only the acceptor's two files and the stage result
tokens (written by accept.sh in a real replay) are written by hand; python.lock comes from accept.sh's own pylock. Fixture verdicts show the tool's logic only.
Starts no measurement. Last line: CONTROLS006=PASS | FAIL.
"""
import copy, hashlib, json, re, shutil, subprocess, sys, tempfile
from pathlib import Path

REPO, OUTJ = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
CAND = "8a02d03d1263282fca0ff7a45af7e63d76fcbbb6"
REV2 = "fa6d629131a5d6728a72a2b3576a914c217731a1"
A3 = REPO / "RLT-RL-ACCEPT-003A"; EV = REPO / "RLT-RL-003A/evidence"; ER = A3 / "errata"; H = A3 / "tools"
STAGES = "preflight seal seal-tests build gen run controls pvnp summarize compare k7 comparator-tests correction-tests bookkeeping".split()
T = Path(tempfile.mkdtemp(prefix="gaps006."))
sha_b = lambda b: hashlib.sha256(b).hexdigest()
sha_f = lambda p: sha_b(Path(p).read_bytes())
git = lambda *a, cwd=REPO: subprocess.run(["git", "-C", str(cwd), *a], capture_output=True, check=True).stdout
HEAD = git("rev-parse", "HEAD").decode().strip()
at = lambda rel: git("show", f"HEAD:{rel}")
results = []


def record(cid, expect, got, ok):
    results.append({"control": cid, "expected": expect, "observed": got, "pass": bool(ok)})
    print(f"{cid:9} {'PASS' if ok else 'FAIL'}  observed: {got}")


def L(p): return [json.loads(l) for l in open(p)]
def W(p, rs): p.write_text("".join(json.dumps(r, separators=(",", ":")) + "\n" for r in rs))


# ------------------------------------------------------------- the genuine fixture, built once
def build_base():
    out = T / "base/out"; w = out / "work/out"
    shutil.copytree(EV, w, ignore=shutil.ignore_patterns("superseded"))
    e1 = {json.loads(l)["id"]: json.loads(l)["result"] for l in open(ER / "E-1-dpll-first.jsonl")}
    e2 = {(r["id"], r["method"], r["mode"]): r["uninterrupted_reason"] for r in (json.loads(l) for l in open(ER / "E-2-series-stop-reason.jsonl"))}
    c = L(w / "c.jsonl")
    for r in c:
        if r["method"] == "O-DPLL:first": r["result"] = copy.deepcopy(e1[r["id"]])
    W(w / "c.jsonl", c)
    p = L(w / "py.jsonl")
    for r in p:
        k = (r["id"], r["method"], r.get("mode"))
        if k in e2: r["reason"] = e2[k]
    W(w / "py.jsonl", p)
    for s in STAGES:
        if s != "bookkeeping": (out / f"{s}.result").write_text("SAME\n")       # as accept.sh writes a stage that passed
    # I-6: python.lock, written by accept.sh's own pylock function (its preflight writes it into every replay)
    pyl = next(l for l in at("RLT-RL-ACCEPT-003A/accept.sh").decode().splitlines() if l.startswith("pylock() {"))
    (out / "python.lock").write_text(subprocess.run(["sh", "-c", pyl + "\npylock"], capture_output=True, text=True, check=True).stdout)
    cs = subprocess.run([sys.executable, "-I", "-B", str(H / "strict_verify.py"), str(EV), str(w)], capture_output=True, text=True).stdout
    (out / "compare-strict.json").write_text(cs)
    subprocess.run([sys.executable, "-I", "-B", str(H / "receipt.py"), str(out), CAND, HEAD, *STAGES], capture_output=True, text=True, check=True)
    rep = T / "base/rep"
    p = subprocess.run(["sh", str(A3 / "reconcile.sh"), str(out), str(rep)], capture_output=True, text=True, cwd=str(REPO))
    vr = T / "base/vr"; vr.mkdir()
    v = json.loads(at("RLT-RL-ACCEPT-003A/correction-005/evidence/developer-full/verify-report.json"))
    v["host_fingerprint"] = "f" * 64                                             # the one edit: a non-developer machine
    (vr / "verify-report.json").write_text(json.dumps(v, indent=1) + "\n")
    (vr / "controls004.json").write_bytes(at("RLT-RL-ACCEPT-003A/correction-005/evidence/developer-full/controls004.json"))
    return out, rep, vr, p.stdout


def acceptor_files(out, adopt=True, book=True):
    if book:
        (out / "bookkeeping-verdict.txt").write_text(f"AGREED\nacceptor: fixture acceptor\ndate: 2026-12-27\nreviewed: CORRECTION-004.md {sha_b(at('RLT-RL-ACCEPT-003A/CORRECTION-004.md'))}\n")
    if adopt:
        (out / "amendment-001-adopted.txt").write_text(f"ADOPTED\nacceptor: fixture acceptor\ndate: 2026-12-27\namendment_sha256: {sha_b(at('RLT-RL-ACCEPT-003A/ACCEPTANCE-AMENDMENT-001.md'))}\n")


BOUT, BREP, BVR, recon_log = build_base()
print(recon_log.strip())
n = [0]


def case(adopt=True, book=True):
    n[0] += 1; d = T / f"case{n[0]}"
    out, rep, vr = d / "out", d / "rep", d / "vr"
    for a, b in ((BOUT, out), (BREP, rep), (BVR, vr)):
        shutil.copytree(a, b)
    # reconcile.sh hashed the replay at its own path; a copy keeps every byte, so the digests still bind
    acceptor_files(out, adopt, book)
    return out, rep, vr


def run_tool(tool, out, rep, vr, repo=REPO):
    dest = Path(tempfile.mkdtemp(dir=T)) / "dest"
    p = subprocess.run([sys.executable, "-I", "-B", str(tool), str(out), str(rep), str(vr / "verify-report.json"), str(dest)], capture_output=True, text=True)
    last = (p.stdout.strip().splitlines() or ["NO OUTPUT " + p.stderr[-200:]])[-1]
    doc = json.loads((dest / "scoped-receipt.json").read_text()) if (dest / "scoped-receipt.json").is_file() else {}
    failing = sorted(k.split()[0] for k, v in doc.get("conditions", {}).items() if not v["holds"])
    return last, failing, doc


NEW = H / "scoped_receipt.py"


def edit_json(p, fn):
    j = json.loads(p.read_text()); fn(j); p.write_text(json.dumps(j))


def edit_text(p, a, b):
    s = p.read_text(); assert a in s, (p, a); p.write_text(s.replace(a, b))


# ------------------------------------------------------------- P6-04 conformance (first: the fixture must be genuine)
r = json.loads((BREP / "reconciliation.json").read_text())
row = next(l for l in (BOUT / "receipt.tsv").read_text().splitlines() if l.startswith("ANSWER_CORRECTNESS\t"))
writer_cat = b'report["categories"] = {k: {"count": len(v), "items": v} for k, v in cat.items()}' in at("RLT-RL-ACCEPT-003A/tools/reconcile.py")
writer_row = b"\\tcertified {correctness['certified']}\\tagreement-only {correctness['agreement_only_not_certified']}\\tfailures" in at("RLT-RL-ACCEPT-003A/tools/receipt.py")
shapes = all(isinstance(v, dict) and set(v) == {"count", "items"} for v in r.get("categories", {}).values())
rowok = re.fullmatch(r"ANSWER_CORRECTNESS\tCERTIFIED\tcertified \d+\tagreement-only \d+\tfailures 0", row) is not None
record("P6-04", "fixture shapes are the writers' shapes; writer lines present at HEAD",
       {"categories_objects": shapes, "row": row, "writer_reconcile": writer_cat, "writer_receipt": writer_row, "reconciliation": r.get("RECONCILIATION"), "counts": r.get("counts")},
       shapes and rowok and writer_cat and writer_row and r.get("RECONCILIATION") == "RECONCILED")

# ------------------------------------------------------------- reproductions with revision 2
rev2 = H / ".scoped_receipt_rev2.py"; rev2.write_bytes(git("show", f"{REV2}:RLT-RL-ACCEPT-003A/tools/scoped_receipt.py"))
try:
    out, rep, vr = case()
    edit_json(vr / "verify-report.json", lambda v: v.__setitem__("acceptance_commit", HEAD))   # isolate D-1 and D-2 from the C-7 binding
    last, failing, doc = run_tool(rev2, out, rep, vr)
    c2r = doc.get("conditions", {}).get(next((k for k in doc.get("conditions", {}) if k.startswith("C-2")), ""), {}).get("reasons", [])
    record("R6-01", "revision 2 fails C-2 on the genuine schema (counts read as 2)", {"last": last, "failing": failing, "C-2": c2r[:2]},
           "C-2" in failing and any("against 2 entries" in x for x in c2r))
    record("R6-02", "revision 2 fails C-3 on the detailed row", {"failing": failing}, "C-3" in failing)
    record("R6-01b", "revision 2 holds C-1 and C-4 on the genuine fixture (else a further finding)", {"failing": failing}, "C-1" not in failing and "C-4" not in failing)
    out, rep, vr = case()
    last, failing, doc = run_tool(rev2, out, rep, vr)
    c7r = doc.get("conditions", {}).get(next((k for k in doc.get("conditions", {}) if k.startswith("C-7")), ""), {}).get("reasons", [])
    record("R6-03", "revision 2 fails C-7 on a completed report from an earlier commit", {"failing": failing, "C-7": c7r[:1]},
           "C-7" in failing and any("verification ran at" in x for x in c7r))
finally:
    rev2.unlink()

# ------------------------------------------------------------- positive, revision 3
last, failing, doc = run_tool(NEW, *case())
record("P6-01", "genuine fixture, adopted, AGREED, report reused under R6-3: ACCEPTED_SCOPED (fixture only)",
       {"last": last, "failing": failing, "binding": doc.get("verification_binding")},
       last == "SCOPED_ACCEPTANCE=ACCEPTED_SCOPED" and doc.get("verification_binding", {}).get("rule") == "R6-3 reuse")
last, failing, doc = run_tool(NEW, *case(adopt=False))
record("P6-02", "without adoption: NOT_ADOPTED", last, last == "SCOPED_ACCEPTANCE=NOT_ADOPTED")


# ------------------------------------------------------------- adversarial, revision 3
def adv(cid, expect, mutate, want, adopt=True):
    out, rep, vr = case(adopt=adopt); mutate(out, rep, vr)
    last, failing, doc = run_tool(NEW, out, rep, vr)
    record(cid, expect, {"last": last, "failing": failing}, want(last, failing))


def cat_count(o, r, v):
    edit_json(r / "reconciliation.json", lambda j: j["categories"]["E-2"].__setitem__("count", 5))
def cat_lists(o, r, v):
    edit_json(r / "reconciliation.json", lambda j: j.__setitem__("categories", {k: x["items"] for k, x in j["categories"].items()}))
def e1_413(o, r, v):
    def f(j):
        j["categories"]["E-1"]["items"] = j["categories"]["E-1"]["items"][:413]; j["categories"]["E-1"]["count"] = 413; j["counts"]["E-1"] = 413
    edit_json(r / "reconciliation.json", f)


def row_sub(pattern, repl):
    def m(o, r, v):
        s = (o / "receipt.tsv").read_text(); s2 = re.sub(pattern, repl, s, count=1); assert s2 != s; (o / "receipt.tsv").write_text(s2)
    return m


adv("A6-01", "category count differs from its items: C-2 fails", cat_count, lambda l, f: "C-2" in f)
adv("A6-02", "categories as lists: C-2 fails (schema)", cat_lists, lambda l, f: "C-2" in f)
adv("A6-03", "E-1 with 413 consistent items: C-2 fails", e1_413, lambda l, f: "C-2" in f)
adv("A6-04", "row certified number differs from receipt.json: C-3 fails", row_sub(r"\tcertified (\d+)", lambda m: f"\tcertified {int(m.group(1)) + 1}"), lambda l, f: "C-3" in f)
adv("A6-05", "CERTIFIED with failures 1: C-3 fails", row_sub(r"\tfailures 0", "\tfailures 1"), lambda l, f: "C-3" in f)
adv("A6-06", "bare CERTIFIED: C-3 fails", row_sub(r"(ANSWER_CORRECTNESS\tCERTIFIED)\t[^\n]*", r"\1"), lambda l, f: "C-3" in f)
adv("A6-07", "status FAILURES: C-3 fails", row_sub(r"ANSWER_CORRECTNESS\tCERTIFIED", "ANSWER_CORRECTNESS\tFAILURES"), lambda l, f: "C-3" in f)
adv("A6-08", "malformed token: C-3 fails", row_sub(r"\tcertified \d+", "\tcertified twelve"), lambda l, f: "C-3" in f)
adv("A6-10", "report commit that is no ancestor: C-7 fails", lambda o, r, v: edit_json(v / "verify-report.json", lambda j: j.__setitem__("acceptance_commit", "0" * 40)),
    lambda l, f: "C-7" in f)

# A6-09: a commit after the report's commit that changes a verification path
cl = T / "clone-a609"; subprocess.run(["git", "clone", "-q", str(REPO), str(cl)], check=True)
subprocess.run(["git", "-C", str(cl), "checkout", "-q", "--detach", HEAD], check=True)
(cl / "RLT-RL-ACCEPT-003A/correction-004/CONCLUSIONS.md").write_text((cl / "RLT-RL-ACCEPT-003A/correction-004/CONCLUSIONS.md").read_text() + "\nA6-09 mutation\n")
subprocess.run(["git", "-C", str(cl), "-c", "user.name=a609", "-c", "user.email=a609@example.invalid", "commit", "-q", "-am", "A6-09 mutation"], check=True)
out, rep, vr = case()
last, failing, doc = run_tool(cl / "RLT-RL-ACCEPT-003A/tools/scoped_receipt.py", out, rep, vr)
record("A6-09", "a verification path changed after the report's commit: C-7 fails, naming it",
       {"last": last, "failing": failing, "binding": doc.get("verification_binding")},
       failing == ["C-7"] and "RLT-RL-ACCEPT-003A/correction-004" in (doc.get("verification_binding") or {}).get("verification_paths_changed", []))

# ------------------------------------------------------------- P6-03: Correction 005's scoped cases on the genuine fixture
def write(p, s):
    return lambda o, r, v: Path(str(p(o, r, v))).write_text(s)


A4 = sha_b(at("RLT-RL-ACCEPT-003A/correction-004/evidence/controls004.json"))
DEVFP = json.loads(at("RLT-RL-ACCEPT-003A/correction-005/evidence/developer-host.json"))["host_fingerprints"]
c5 = [
    ("P5-04", lambda o, r, v: None, lambda l, f: l == "SCOPED_ACCEPTANCE=ACCEPTED_SCOPED"),
    ("P5-06/C-1", lambda o, r, v: edit_text(r / "reconciliation-receipt.tsv", "seal-tests\tPASS", "seal-tests\tFAIL"), lambda l, f: f == ["C-1"]),
    ("P5-06/C-2", lambda o, r, v: edit_json(r / "reconciliation.json", lambda j: j["counts"].__setitem__("E-2", 5)), lambda l, f: f == ["C-2"]),
    ("P5-06/C-3", lambda o, r, v: edit_json(o / "receipt.json", lambda j: j["ANSWER_CORRECTNESS"].__setitem__("certified", j["ANSWER_CORRECTNESS"]["certified"] + 1)), lambda l, f: f == ["C-3"]),
    ("P5-06/C-4", lambda o, r, v: edit_json(v / "controls004.json", lambda j: j.__setitem__("controls", j["controls"][:7])), lambda l, f: f == ["C-4"]),
    ("P5-06/C-5", lambda o, r, v: (o / "bookkeeping-verdict.txt").write_text("OBJECTION see notes\nacceptor: x\ndate: 2026-12-27\nreviewed: none\n"), lambda l, f: f == ["C-5"]),
    ("P5-06/C-7", lambda o, r, v: edit_json(v / "verify-report.json", lambda j: j["checks"].__setitem__("checkout-after", "FAILED")), lambda l, f: f == ["C-7"]),
    ("A5-09", lambda o, r, v: (o / "amendment-001-adopted.txt").write_text("ADOPTED WITH CHANGES: keep C-5 open\n"), lambda l, f: l == "SCOPED_ACCEPTANCE=NOT_ADOPTED"),
    ("A5-09b", lambda o, r, v: (o / "amendment-001-adopted.txt").write_text("ADOPTEDX\n"), lambda l, f: l == "SCOPED_ACCEPTANCE=NOT_ADOPTED"),
    ("A5-10", lambda o, r, v: (o / "bookkeeping-verdict.txt").write_text("AGREED? to be decided\n"), lambda l, f: "C-5" in f),
    ("A5-11", lambda o, r, v: ((r / "reconciliation.json").write_text(json.dumps({"RECONCILIATION": "RECONCILED", "counts": json.loads((r / "reconciliation.json").read_text())["counts"]})),
                               (r / "reconciliation-receipt.tsv").unlink()), lambda l, f: "C-1" in f),
    ("A5-12", lambda o, r, v: (v / "controls004.json").write_text('{"controls":[{"pass":true}]}'), lambda l, f: "C-4" in f),
    ("A5-13", lambda o, r, v: (v / "verify-report.json").unlink(), lambda l, f: "C-7" in f),
    ("A5-14", lambda o, r, v: (r / "reconciliation.json").write_text("{not json"), lambda l, f: "C-1" in f),
    ("A5-15", lambda o, r, v: edit_json(v / "verify-report.json", lambda j: j.__setitem__("mode", "quick")), lambda l, f: "C-7" in f),
    ("A5-16", lambda o, r, v: edit_json(v / "verify-report.json", lambda j: j.__setitem__("host_fingerprint", DEVFP[0])), lambda l, f: "C-7" in f),
    ("A5-17", lambda o, r, v: edit_text(r / "reconciliation-receipt.tsv", f"candidate\t{CAND}", "candidate\t" + "0" * 40), lambda l, f: "C-1" in f),
    ("A5-18", lambda o, r, v: (o / "amendment-001-adopted.txt").write_text("ADOPTED\nacceptor: x\ndate: 2026-12-27\namendment_sha256: " + "0" * 64 + "\n"),
     lambda l, f: l == "SCOPED_ACCEPTANCE=NOT_ADOPTED"),
    ("A5-19", lambda o, r, v: (o / "work/out/c.jsonl").write_text((o / "work/out/c.jsonl").read_text() + "\n"), lambda l, f: "C-1" in f),
]
for cid, mut, want in c5:
    adv(f"P6-03 {cid}", f"Correction 005 case {cid} on the genuine fixture: its registered verdict", mut, want)

shutil.rmtree(T, ignore_errors=True)
ok = all(r["pass"] for r in results)
OUTJ.write_text(json.dumps({"commit_under_test": HEAD, "controls": results, "ran": len(results), "passed": sum(r["pass"] for r in results),
                            "CONTROLS006": "PASS" if ok else "FAIL"}, indent=1) + "\n")
print(f"ran {len(results)}, passed {sum(r['pass'] for r in results)}")
print("CONTROLS006=" + ("PASS" if ok else "FAIL"))

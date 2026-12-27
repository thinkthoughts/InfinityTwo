#!/usr/bin/env python3
"""ACCEPTANCE-AMENDMENT-001, revision 3 (Correction 005 rules S-R1 ... S-R6; Correction 006 rules R6-1 ... R6-3).

usage: scoped_receipt.py OUT RECON_REPORT_DIR VERIFY_REPORT DEST
  OUT               the strict replay's output folder, read only: receipt.tsv, receipt.json, compare-strict.json,
                    work/out/*, and the acceptor's own files bookkeeping-verdict.txt and amendment-001-adopted.txt
  RECON_REPORT_DIR  reconcile.sh's report folder: reconciliation.json and reconciliation-receipt.tsv
  VERIFY_REPORT     verify-report.json written by correction-005/verify005.sh full, with controls004.json beside it
  DEST              new folder (must not exist) for scoped-receipt.json and scoped-receipt.tsv
The commit under acceptance is HEAD of the repository holding this script; every digest is taken at that commit.
Last line: SCOPED_ACCEPTANCE=ACCEPTED_SCOPED | NOT_ACCEPTED_SCOPED | NOT_ADOPTED. The receipt is always written.
Revision 1 of this tool is at commit 093bfdd and revision 2 at fa6d629; the reproduction controls run them from there.
"""
import hashlib, json, re, subprocess, sys
from pathlib import Path

CAND = "8a02d03d1263282fca0ff7a45af7e63d76fcbbb6"
PINS = {"3SAT": "348d7a258546cbcd83fa00bd0e8013d37cedd1d5", "pvnp": "1c6810de094eb55497c94e315417175d88ae46fa"}
CONTROLS = ["A4-1", "A4-2", "A4-3", "A4-4", "P4-1", "P4-2", "P4-3", "P4-4"]
RECON_STEPS = {"checkout-before": "CLEAN", "python": "SAME", "seal": "SAME", "seal-tests": "PASS", "reconcile-tests": "PASS",
               "e1-rederive": "SAME", "reconcile": "RECONCILED", "checkout-after": "CLEAN"}
CATS = {"E-1", "E-2", "MACHINE_DEPENDENT", "H-derived"}
EXACT = {"E-1": 414, "E-2": 4, "UNEXPLAINED": 0}
DATE = re.compile(r"\d{4}-\d{2}-\d{2}$")
SHA = re.compile(r"[0-9a-f]{64}$")
# R6-2: the row receipt.py writes (line 118) when the replay's certificates exist
CORRECT_ROW = re.compile(r"(CERTIFIED|FAILURES)\tcertified (\d+)\tagreement-only (\d+)\tfailures (\d+)")
# R6-3: the paths a full verification depends on; a report from an ancestor commit is reused when these are byte-identical
VERIFY_PATHS = ["RLT-RL-003A", "RLT-RL-ACCEPT-003A/correction-004", "RLT-RL-ACCEPT-003A/correction-005/rosters",
                "RLT-RL-ACCEPT-003A/correction-005/verify005.sh", "RLT-RL-ACCEPT-003A/correction-005/tools/verify005.py",
                "RLT-RL-ACCEPT-003A/correction-005/evidence/developer-host.json"]

HERE = Path(__file__).resolve().parent
REPO = Path(subprocess.run(["git", "-C", str(HERE), "rev-parse", "--show-toplevel"], capture_output=True, text=True).stdout.strip())
HEAD = subprocess.run(["git", "-C", str(REPO), "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()


def at_head(rel):
    """Bytes of a file at the commit under acceptance, or None."""
    p = subprocess.run(["git", "-C", str(REPO), "show", f"HEAD:{rel}"], capture_output=True)
    return p.stdout if p.returncode == 0 else None


sha_b = lambda b: hashlib.sha256(b).hexdigest()
sha_f = lambda p: sha_b(p.read_bytes()) if p.is_file() else None


class Bad(Exception):
    pass


def text(p):
    if not p.is_file():
        raise Bad(f"missing: {p.name}")
    try:
        return p.read_text()
    except UnicodeDecodeError:
        raise Bad(f"not text: {p.name}")


def jload(p):
    try:
        v = json.loads(text(p))
    except ValueError as e:
        raise Bad(f"malformed JSON: {p.name}: {e}")
    if not isinstance(v, dict):
        raise Bad(f"not a JSON object: {p.name}")
    return v


def tsv(p):
    d = {}
    for line in text(p).splitlines():
        if "\t" in line and not line.startswith(" "):
            k, v = line.split("\t", 1)
            d.setdefault(k.strip(), v.strip())
    return d


def kv_lines(lines, keys):
    d = {}
    for line in lines:
        if ":" in line:
            k, v = line.split(":", 1); d[k.strip()] = v.strip()
    return {k: d.get(k, "") for k in keys}


def check(fn):
    try:
        reasons = fn()
        return {"holds": not reasons, "reasons": reasons}
    except Bad as e:
        return {"holds": False, "reasons": [str(e)]}
    except Exception as e:                                   # S-R6: any unexpected shape is a failure with its reason
        return {"holds": False, "reasons": [f"unreadable input: {type(e).__name__}: {e}"]}


def main(argv):
    if len(argv) != 5:
        print(__doc__); return 2
    OUT, REP, VR, DEST = (Path(a) for a in argv[1:5])
    if DEST.exists():
        print("DEST exists: choose a new one"); return 2
    DEST.mkdir(parents=True)
    ctx = {}

    def c1():                                                # S-R3: reconciliation bound to this replay and candidate
        r, rr = jload(REP / "reconciliation.json"), tsv(REP / "reconciliation-receipt.tsv")
        why = []
        if rr.get("candidate") != CAND: why.append(f"reconciliation candidate {rr.get('candidate')!r}")
        ac = rr.get("acceptance_commit", "")
        anc = re.fullmatch(r"[0-9a-f]{40}", ac) is not None and subprocess.run(["git", "-C", str(REPO), "merge-base", "--is-ancestor", ac, HEAD], capture_output=True).returncode == 0
        if not anc: why.append(f"reconciliation acceptance commit {ac!r} is not an ancestor of {HEAD}")
        for s, want in RECON_STEPS.items():
            if rr.get(s) != want: why.append(f"step {s}: {rr.get(s)!r}, expected {want}")
        if rr.get("RECONCILIATION") != "RECONCILED" or r.get("RECONCILIATION") != "RECONCILED": why.append("RECONCILIATION is not RECONCILED")
        ins = r.get("inputs_sha256")
        if not isinstance(ins, dict) or "receipt.tsv" not in ins: why.append("inputs_sha256 missing")
        else:
            for rel, h in ins.items():
                if sha_f(OUT / rel) != h: why.append(f"replay file changed since reconciliation: {rel}")
        if rr.get("replay receipt, unchanged") != sha_f(OUT / "receipt.tsv"): why.append("recorded replay receipt digest differs from receipt.tsv")
        ctx["recon"] = r
        return why

    def c2():                                                # S-R3: categories and counts
        r = ctx.get("recon") or jload(REP / "reconciliation.json")
        counts, cats = r.get("counts"), r.get("categories")
        if not isinstance(counts, dict) or not isinstance(cats, dict): raise Bad("counts or categories missing")
        why = [f"unregistered category {k}" for k in counts if k not in CATS | {"UNEXPLAINED"}]
        why += [f"unregistered category {k} in categories" for k in cats if k not in CATS]
        for k in sorted(CATS):                                # R6-1: {"count": n, "items": [...]}, as reconcile.py writes it
            v = cats.get(k)
            if not (isinstance(v, dict) and set(v) == {"count", "items"} and type(v["count"]) is int and isinstance(v["items"], list)):
                why.append(f"category {k}: schema (expected an object with integer count and list items, found {type(v).__name__})"); continue
            if not (v["count"] == len(v["items"]) == counts.get(k)):
                why.append(f"category {k}: count {v['count']}, items {len(v['items'])}, counts {counts.get(k)}")
        if counts.get("UNEXPLAINED") != len(r.get("unexplained", [])): why.append("UNEXPLAINED count against its list")
        why += [f"{k}: {counts.get(k)}, registered {v}" for k, v in EXACT.items() if counts.get(k) != v]
        return why

    def strict():
        t = tsv(OUT / "receipt.tsv")
        if t.get("candidate") != CAND: raise Bad(f"strict receipt candidate {t.get('candidate')!r}")
        return t

    def c3():                                                # R6-2: parse the row and validate it against receipt.json
        row = strict().get("ANSWER_CORRECTNESS", "")
        m = CORRECT_ROW.fullmatch(row)
        if not m:
            return [f"ANSWER_CORRECTNESS row {row!r} matches no row receipt.py writes for a replay with certificates"]
        status, cert, agree, fail = m.group(1), int(m.group(2)), int(m.group(3)), int(m.group(4))
        why = [] if status == "CERTIFIED" else [f"ANSWER_CORRECTNESS {status}"]
        if fail != 0: why.append(f"failures {fail}")
        a = jload(OUT / "receipt.json").get("ANSWER_CORRECTNESS")
        if not isinstance(a, dict): raise Bad("receipt.json ANSWER_CORRECTNESS missing")
        jf = a.get("failures")
        pairs = {"status": (status, a.get("status")), "certified": (cert, a.get("certified")),
                 "agreement-only": (agree, a.get("agreement_only_not_certified")),
                 "failures": (fail, sum(jf.values()) if isinstance(jf, dict) and all(type(x) is int for x in jf.values()) else None)}
        why += [f"receipt.tsv {k} {x!r} against receipt.json {y!r}" for k, (x, y) in pairs.items() if x != y]
        ctx["correctness"] = {"status": status, "certified": cert, "agreement_only": agree, "failures": fail}
        return why

    def c4():                                                # S-R4: the eight named Correction 004 controls, bound by digest
        t = strict(); why = []
        if t.get("CONTROL_COMPLETENESS") not in ("COMPLETE", "INCOMPLETE_AS_REGISTERED"): why.append(f"CONTROL_COMPLETENESS {t.get('CONTROL_COMPLETENESS')!r}")
        cp = VR.parent / "controls004.json"; c = jload(cp)
        items = c.get("controls") if isinstance(c.get("controls"), list) else []
        names = [x.get("control") for x in items if isinstance(x, dict)]
        if sorted(names) != CONTROLS: why.append(f"controls present {sorted(map(str, names))}, required exactly {CONTROLS}")
        if not items or not all(isinstance(x, dict) and x.get("pass") is True for x in items): why.append("a control does not pass")
        committed = at_head("RLT-RL-ACCEPT-003A/correction-004/evidence/controls004.json")
        if committed is None or sha_f(cp) != sha_b(committed): why.append("control report digest differs from the committed controls004.json")
        if jload(VR).get("controls004_sha256") != sha_f(cp): why.append("control report digest differs from the verification report's")
        return why

    def c5():                                                # S-R2: the acceptor's own bookkeeping file
        lines = text(OUT / "bookkeeping-verdict.txt").splitlines()
        first = lines[0].strip() if lines else ""
        why = []
        if first not in ("AGREED", "AGREED WITH NOTES"):
            why.append(f"bookkeeping first line {first!r}" + ("" if first.startswith("OBJECTION") else ", which matches no registered verdict"))
        f = kv_lines(lines[1:], ("acceptor", "date", "reviewed"))
        if not f["acceptor"]: why.append("bookkeeping acceptor missing")
        if not DATE.match(f["date"]): why.append("bookkeeping date missing or not YYYY-MM-DD")
        c4md = at_head("RLT-RL-ACCEPT-003A/CORRECTION-004.md")
        m = re.fullmatch(r"CORRECTION-004\.md\s+([0-9a-f]{64})", f["reviewed"])
        if not m or c4md is None or m.group(1) != sha_b(c4md): why.append("bookkeeping 'reviewed' line does not bind CORRECTION-004.md at the commit under acceptance")
        st = strict().get("BOOKKEEPING")
        ctx["book_receipt_mismatch"] = st != {"AGREED": "AGREED", "AGREED WITH NOTES": "AGREED_WITH_NOTES"}.get(first, "other")
        return why

    def c6():                                                # S-R1: adoption grammar, bound to the amendment text
        lines = [l.rstrip() for l in text(OUT / "amendment-001-adopted.txt").splitlines() if l.strip()]
        why = []
        if not lines or lines[0] != "ADOPTED":
            why.append(f"adoption first line {lines[0] if lines else ''!r}" + (" (a request for a new amendment)" if lines and lines[0].startswith("ADOPTED WITH CHANGES") else ""))
        if len(lines) != 4: why.append(f"adoption file has {len(lines)} lines, registered 4")
        f = kv_lines(lines[1:], ("acceptor", "date", "amendment_sha256"))
        if not f["acceptor"]: why.append("adoption acceptor missing")
        if not DATE.match(f["date"]): why.append("adoption date missing or not YYYY-MM-DD")
        am = at_head("RLT-RL-ACCEPT-003A/ACCEPTANCE-AMENDMENT-001.md")
        if am is None or f["amendment_sha256"] != sha_b(am): why.append("amendment_sha256 differs from ACCEPTANCE-AMENDMENT-001.md at the commit under acceptance")
        return why

    def c7():                                                # S-R5: independent full verification
        v = jload(VR); why = []
        if v.get("mode") != "full": why.append(f"verification mode {v.get('mode')!r}")
        full = at_head("RLT-RL-ACCEPT-003A/correction-005/rosters/full.json")
        if full is None or v.get("roster_sha256") != sha_b(full): why.append("roster digest differs from the full roster at the commit under acceptance")
        if v.get("VERIFY005") != "SAME" or v.get("CONTROLS004") != "PASS" or v.get("VERIFY005_REPORT") != "SAME": why.append("verification verdicts are not SAME / PASS")
        if v.get("candidate") != CAND: why.append("verification candidate")
        vc = str(v.get("acceptance_commit", ""))
        if vc == HEAD:
            ctx["verification_binding"] = {"verification_commit": vc, "rule": "same commit"}
        elif re.fullmatch(r"[0-9a-f]{40}", vc) and subprocess.run(["git", "-C", str(REPO), "merge-base", "--is-ancestor", vc, HEAD], capture_output=True).returncode == 0:
            changed = [p for p in VERIFY_PATHS if subprocess.run(["git", "-C", str(REPO), "diff", "--quiet", vc, HEAD, "--", p], capture_output=True).returncode != 0]
            ctx["verification_binding"] = {"verification_commit": vc, "rule": "R6-3 reuse", "verification_paths_changed": changed}
            if changed: why.append(f"verification ran at {vc}; these verification paths differ at {HEAD}: {changed}")
        else:
            why.append(f"verification commit {vc!r} is neither {HEAD} nor an ancestor of it")
        if v.get("upstream_heads") != PINS: why.append("verification upstream heads differ from the pins")
        ch = v.get("checks")
        if not isinstance(ch, dict) or not ch or any(x != "OK" for x in ch.values()): why.append(f"verification checks {ch}")
        dev = at_head("RLT-RL-ACCEPT-003A/correction-005/evidence/developer-host.json")
        devfps = json.loads(dev).get("host_fingerprints") if dev else None
        if not SHA.match(str(v.get("host_fingerprint", ""))): why.append("verification host fingerprint missing")
        elif not devfps or v["host_fingerprint"] in devfps: why.append("verification host fingerprint is one of the developer's (or the developer's record is missing)")
        return why

    cond = {"C-1 reconciliation RECONCILED and bound to this replay and candidate": check(c1),
            "C-2 differences in registered categories, counts consistent, E-1 414, E-2 4, UNEXPLAINED 0": check(c2),
            "C-3 ANSWER_CORRECTNESS CERTIFIED": check(c3),
            "C-4 no executed control failing; the eight Correction 004 controls bound by digest": check(c4),
            "C-5 BOOKKEEPING AGREED or AGREED WITH NOTES in the acceptor's file, bound to CORRECTION-004.md": check(c5),
            "C-7 independent full verification of Correction 004": check(c7)}
    adoption = check(c6)
    held = all(c["holds"] for c in cond.values())
    status = "NOT_ADOPTED" if not adoption["holds"] else ("ACCEPTED_SCOPED" if held else "NOT_ACCEPTED_SCOPED")
    try:
        st = strict()
    except Bad:
        st = {}
    doc = {"amendment": "ACCEPTANCE-AMENDMENT-001 revision 3", "commit_under_acceptance": HEAD,
           "verification_binding": ctx.get("verification_binding"), "answer_correctness_row": ctx.get("correctness"),
           "C-6 adoption": adoption, "conditions": cond,
           "strict_acceptance_unchanged": st.get("ACCEPTANCE"), "strict_reproduction_unchanged": st.get("REPRODUCTION"),
           "strict_receipt_sha256": sha_f(OUT / "receipt.tsv"), "bookkeeping_receipt_disagrees_with_file": ctx.get("book_receipt_mismatch"),
           "SCOPED_ACCEPTANCE": status}
    (DEST / "scoped-receipt.json").write_text(json.dumps(doc, indent=1) + "\n")
    vb = ctx.get("verification_binding") or {}
    L = ["amendment\tACCEPTANCE-AMENDMENT-001 revision 3", f"commit under acceptance\t{HEAD}",
         f"verification commit\t{vb.get('verification_commit')}\t{vb.get('rule')}",
         f"ACCEPTANCE (strict, unchanged)\t{doc['strict_acceptance_unchanged']}", f"REPRODUCTION (strict, unchanged)\t{doc['strict_reproduction_unchanged']}", "",
         f"C-6 adoption\t{'HOLDS' if adoption['holds'] else 'FAILS'}"] + [f"  {r}" for r in adoption["reasons"]]
    for k, v in cond.items():
        L += [f"{k}\t{'HOLDS' if v['holds'] else 'FAILS'}"] + [f"  {r}" for r in v["reasons"][:12]]
    L += ["", f"SCOPED_ACCEPTANCE\t{status}"]
    (DEST / "scoped-receipt.tsv").write_text("\n".join(L) + "\n")
    print("\n".join(L)); print(f"SCOPED_ACCEPTANCE={status}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))

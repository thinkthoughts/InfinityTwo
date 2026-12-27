#!/usr/bin/env python3
"""ACCEPTANCE-AMENDMENT-001 (prepared, not adopted): the scoped acceptance line, written beside the strict receipt.

usage: scoped_receipt.py OUT REPORT_DIR C004_REPORT
  OUT          the replay's output folder (receipt.json, bookkeeping-verdict.txt; adoption file, if any)
  REPORT_DIR   reconcile.sh's report folder (reconciliation.json)
  C004_REPORT  controls004.py's JSON report
Writes OUT/scoped-receipt.json and OUT/scoped-receipt.tsv. The strict receipt files are read and left as they are.
Last line: SCOPED_ACCEPTANCE=ACCEPTED_SCOPED | NOT_ACCEPTED_SCOPED | NOT_ADOPTED.
NOT_ADOPTED is the result until the acceptor writes OUT/amendment-001-adopted.txt, whose first line begins ADOPTED.
"""
import hashlib, json, sys
from pathlib import Path

OUT, REP, C4 = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
rd = lambda p: p.read_text() if p.exists() else None
strict = json.loads(rd(OUT / "receipt.json") or "{}")
recon = json.loads(rd(REP / "reconciliation.json") or "{}")
c4 = json.loads(rd(C4) or "{}")
adopt = rd(OUT / "amendment-001-adopted.txt")
book_v = rd(OUT / "bookkeeping-verdict.txt")

ALLOWED = {"E-1", "E-2", "MACHINE_DEPENDENT", "H-derived"}
counts = recon.get("counts", {})
cond = {
    "C-1 reconciliation RECONCILED, UNEXPLAINED empty": recon.get("RECONCILIATION") == "RECONCILED" and not counts.get("UNEXPLAINED"),
    "C-2 every reconciled difference in a registered category": set(k for k, v in counts.items() if v) <= ALLOWED | {"UNEXPLAINED"} and not counts.get("UNEXPLAINED"),
    "C-3 ANSWER_CORRECTNESS CERTIFIED": strict.get("ANSWER_CORRECTNESS", {}).get("status") == "CERTIFIED",
    "C-4 no executed control failing (receipt and Correction 004)": strict.get("CONTROL_COMPLETENESS", {}).get("status") in ("COMPLETE", "INCOMPLETE_AS_REGISTERED")
        and bool(c4.get("controls")) and all(c["pass"] for c in c4.get("controls", [])),
    "C-5 BOOKKEEPING AGREED or AGREED WITH NOTES, written by the acceptor after Correction 004": strict.get("BOOKKEEPING", {}).get("status") in ("AGREED", "AGREED_WITH_NOTES"),
}
adopted = bool(adopt) and adopt.splitlines()[0].strip().startswith("ADOPTED")
status = "NOT_ADOPTED" if not adopted else ("ACCEPTED_SCOPED" if all(cond.values()) else "NOT_ACCEPTED_SCOPED")
refuted = [p["prediction"] for p in c4.get("predictions", []) if p["verdict"] == "REFUTED"]
doc = {
    "amendment": "ACCEPTANCE-AMENDMENT-001", "adopted": adopted, "adoption_line": adopt.splitlines()[0] if adopt else None,
    "strict_acceptance_unchanged": strict.get("ACCEPTANCE"), "strict_reproduction_unchanged": strict.get("REPRODUCTION", {}).get("status"),
    "strict_receipt_sha256": hashlib.sha256((OUT / "receipt.json").read_bytes()).hexdigest() if (OUT / "receipt.json").exists() else None,
    "conditions": cond, "reconciliation_counts": counts,
    "scope_included": ["answer correctness as certified", "reproduction as reconciled (E-1, E-2, machine-dependent, derived hypotheses)",
                       "MODEL-tier cost comparisons under Correction 004 rules R-01 ... R-05", "MEASURED figures as observations of the machines that produced them"],
    "scope_excluded": ["strict byte-level reproduction", "controls withdrawn or not run (K-1 C half, K-2, K-5 halves)",
                       "author specifications S-1 ... S-8, D-1, D-2, D-4", "any asymptotic or complexity-class claim"],
    "correction_004_refuted_predictions": refuted,
    "SCOPED_ACCEPTANCE": status,
}
(OUT / "scoped-receipt.json").write_text(json.dumps(doc, indent=1))
L = ["amendment\tACCEPTANCE-AMENDMENT-001", f"adopted\t{adopted}", f"ACCEPTANCE (strict, unchanged)\t{doc['strict_acceptance_unchanged']}",
     f"REPRODUCTION (strict, unchanged)\t{doc['strict_reproduction_unchanged']}", ""]
L += [f"{k}\t{'HOLDS' if v else 'FAILS'}" for k, v in cond.items()]
L += ["", "Correction 004 refuted predictions\t" + ("; ".join(refuted) or "none"), "", f"SCOPED_ACCEPTANCE\t{status}"]
(OUT / "scoped-receipt.tsv").write_text("\n".join(L) + "\n")
print("\n".join(L))
print(f"SCOPED_ACCEPTANCE={status}")

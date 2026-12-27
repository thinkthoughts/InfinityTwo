# RLT-RL-ACCEPT-003A — Acceptance Amendment 001: scoped acceptance with reconciled reproduction

**Revision 3** (Correction 006, rules R6-1 … R6-3). Revision 1 is at commit `093bfdd` and revision 2 at `fa6d629`.
- Revision 2 bound every input to the commit under acceptance and added condition C-7.
- Revision 3 reads the reconciliation categories and the correctness row in the shapes their writers produce.
- Revision 3 also lets a completed full verification be reused at a later commit when every verification path is byte-identical.

**Status: PREPARED, NOT ADOPTED.** Adoption is the acceptor's act alone. The acceptor may also reject the amendment, ask for changes, or leave it unadopted.

## Adoption

Adoption takes effect when the acceptor writes `OUT/amendment-001-adopted.txt` with exactly these four lines:

```
ADOPTED
acceptor: <name>
date: YYYY-MM-DD
amendment_sha256: <SHA-256 of this file at the commit under acceptance>
```

- `NOT ADOPTED`, or any other first line, gives NOT_ADOPTED.
- `ADOPTED WITH CHANGES: …` is recorded as a request for a new amendment, and also gives NOT_ADOPTED.

## What stays exactly as it is

- **The strict verdict.** The independent VPS replay's strict comparison is REPRODUCTION = DIFFERENT, and its receipt reads ACCEPTANCE = NOT_SAME. Both remain the record of that replay. This amendment adds a second, separately named line beside them.
- **The strict definition.** Correction 001 D-1 still defines ACCEPTANCE = SAME, and `receipt.py` keeps computing it unchanged.
- **Every earlier file.** This includes the candidate `8a02d03`, both failed VPS attempts, the receipts, errata E-1 and E-2, the reconciliation report, the negative findings and Corrections 001–005. All of them stay as committed.

## The scoped line

```
python3 -I -B RLT-RL-ACCEPT-003A/tools/scoped_receipt.py OUT RECON_REPORT VERIFY_REPORT DEST
```

`tools/scoped_receipt.py` reads three things:
- the strict replay folder OUT, read only, including the acceptor's two files;
- the reconciliation report folder;
- the `verify-report.json` written by `correction-005/verify005.sh full`, with `controls004.json` beside it.

It writes `scoped-receipt.json` and `scoped-receipt.tsv` into a new folder, DEST. The commit under acceptance is the HEAD of the clone that holds the tool, and every committed digest is read at that commit. A missing or malformed input makes its condition fail, with the reason recorded, and the receipt is still written.

**SCOPED_ACCEPTANCE = ACCEPTED_SCOPED** requires adoption (C-6) and all six of these conditions:

| | Condition | Rests on |
|---|---|---|
| C-1 | RECONCILIATION = RECONCILED, bound to this replay. The candidate is `8a02d03…`. The acceptance commit reconciled is an ancestor of the commit under acceptance. All eight reconciliation steps hold. Every replay input digest equals the current file, and the recorded replay receipt digest equals `receipt.tsv` | `reconciliation.json`, `reconciliation-receipt.tsv`, OUT |
| C-2 | every category is an object `{"count": n, "items": [...]}`, as `reconcile.py` writes it, with `count` equal to its items and to `counts`; only registered categories; E-1 = 414, E-2 = 4 and UNEXPLAINED = 0 | `reconciliation.json` |
| C-3 | the `receipt.tsv` row reads `CERTIFIED`, then `certified N`, `agreement-only M` and `failures 0`, tab-separated, as `receipt.py` writes it. Status and each number equal `receipt.json` | the strict receipt |
| C-4 | CONTROL_COMPLETENESS is COMPLETE or INCOMPLETE_AS_REGISTERED. The Correction 004 report holds exactly P4-1 … P4-4 and A4-1 … A4-4, all passing. Its digest equals both the committed `controls004.json` and the verification report's | strict receipt, `controls004.json` |
| C-5 | the acceptor's `bookkeeping-verdict.txt` reads exactly `AGREED` or `AGREED WITH NOTES`, with lines `acceptor:`, `date:` and `reviewed: CORRECTION-004.md <sha256>`, the digest taken at the commit under acceptance | `bookkeeping-verdict.txt` |
| C-7 | independent full verification: mode `full`, the full-roster digest, VERIFY005 = SAME, CONTROLS004 = PASS, every check OK, the candidate and the upstream pins. The report's commit is either the commit under acceptance, or an ancestor of it at which every verification path is byte-identical. Those paths are the candidate folder, `correction-004/`, the rosters, `verify005.sh`, `verify005.py` and the developer host record. The host fingerprint differs from every fingerprint in `correction-005/evidence/developer-host.json` | `verify-report.json` |

The other values are:
- **NOT_ACCEPTED_SCOPED**: the amendment is adopted and at least one condition fails.
- **NOT_ADOPTED**: adoption is absent or malformed. This is the value today.

The host fingerprint is self-reported. It separates machines, and cannot show who ran a command; the acceptor's own run of `verify005.sh full` is the evidence of independence.

## Scope of a scoped acceptance

**Included:**
1. Answer correctness, as certified by the oracle, DRAT and `check_model` certificates.
2. Reproduction, as reconciled. Every difference from the sealed evidence is assigned to one of four registered causes:
   - E-1: stale O-DPLL:first peaks in the sealed file;
   - E-2: doubled resume-reason text;
   - machine-dependent measurement;
   - hypotheses derived from those figures.
3. MODEL-UNIT, MODEL-LOG and MODEL-WORD cost comparisons, under the accounting rules R-01 … R-05 of Correction 004, with Correction 004's recomputed values.
4. MEASURED figures (CPU, wall time, RSS, tracemalloc, shim), as observations of the machine that produced them. They are kept separate from the MODEL tiers and never summed with them.

**Reported beside it, outside its scope:**
1. Strict byte-level reproduction, which stays DIFFERENT.
2. Controls withdrawn or run in part as registered: the C half of K-1, and the halves of K-2 and K-5.
3. Correction 004 predictions recorded as REFUTED, each listed in the scoped receipt.
4. The open author specifications: S-1 … S-8, plus D-1, D-2 and D-4 inherited from RLT-RL-002.
5. Asymptotic and complexity-class statements. The work states measurements at registered sizes only, and makes no claim about P versus NP.

## Correction 004 values and the replay

The VPS replay ran the sealed meters, so its reconciliation compares like with like: sealed against replay. Correction 004's values form a separate layer in `correction-004/evidence/`, stored beside the sealed evidence. Both are reproducible:

- **MODEL-tier recomputations** (C meter `mc004`, AST instrument) are deterministic. A fresh clone reproduces them exactly, and `correction-005/verify005.sh` checks this against exact rosters.
- **M-PY reruns under R-01/R-02** are MEASURED for their CPU phases. They are deterministic for counts, hashes and witnesses, and those are compared exactly.

Condition C-7 asks for the Correction 004 layer to be replayed independently with `correction-005/verify005.sh full`. It takes about 15 minutes of C and 10 of Python on two cores.

## Adoption record

The record is the acceptor's file `OUT/amendment-001-adopted.txt`, in the four-line form given under Adoption. Nothing in this repository records an adoption.

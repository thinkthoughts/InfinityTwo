# RLT-RL-ACCEPT-003A — Acceptance Amendment 001: scoped acceptance with reconciled reproduction

**Status: PREPARED, NOT ADOPTED.** Adoption is the acceptor's act alone. It takes effect only when the acceptor writes `OUT/amendment-001-adopted.txt` with a first line beginning `ADOPTED`, followed by their name and the date. The acceptor may also reject it, amend it, or leave it unadopted.

## What stays exactly as it is

- **The strict verdict.** The independent VPS replay's strict comparison is REPRODUCTION = DIFFERENT, and its receipt reads ACCEPTANCE = NOT_SAME. Both remain the record of that replay. This amendment adds a second, separately named line beside them.
- **The strict definition.** Correction 001 D-1 still defines ACCEPTANCE = SAME, and `receipt.py` keeps computing it unchanged.
- **Every earlier file.** This includes the candidate `8a02d03`, both failed VPS attempts, the receipts, errata E-1 and E-2, the reconciliation report, the negative findings and Corrections 001–004. All of them stay as committed.

## The scoped line

`tools/scoped_receipt.py` reads three inputs: the strict receipt, the reconciliation report and the Correction 004 control report. It writes `OUT/scoped-receipt.json` and `OUT/scoped-receipt.tsv`, and leaves the strict receipt files as they are, recording the strict receipt's SHA-256.

**SCOPED_ACCEPTANCE = ACCEPTED_SCOPED** requires all five conditions:

| | Condition | Rests on |
|---|---|---|
| C-1 | RECONCILIATION = RECONCILED, with UNEXPLAINED = 0 | `reconciliation.json` |
| C-2 | every reconciled difference falls in a category registered in Correction 003: E-1, E-2, MACHINE_DEPENDENT, H-derived | `reconciliation.json` counts |
| C-3 | ANSWER_CORRECTNESS = CERTIFIED | the strict receipt |
| C-4 | every executed control passes, including Correction 004's P4-1 … P4-4 and A4-1 … A4-4 | the strict receipt and `controls004.py` |
| C-5 | BOOKKEEPING = AGREED or AGREED WITH NOTES, written by the acceptor after reading Correction 004 | `bookkeeping-verdict.txt` |

The other values are:
- **NOT_ACCEPTED_SCOPED**: the amendment is adopted and at least one condition fails.
- **NOT_ADOPTED**: the adoption file is absent. This is the value today.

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

- **MODEL-tier recomputations** (C meter `mc004`, AST instrument) are deterministic. A fresh clone reproduces them exactly, and `correction-004/verify004.sh` checks this.
- **M-PY reruns under R-01/R-02** are MEASURED for their CPU phases. They are deterministic for counts, hashes and witnesses, and those are compared exactly.

An acceptor who wants the Correction 004 layer replayed independently can run `correction-004/verify004.sh --full`. It takes about 15 minutes of C and 10 of Python on two cores.

## Adoption record

```
ADOPTED | NOT ADOPTED | ADOPTED WITH CHANGES: ...
acceptor:
date:
```

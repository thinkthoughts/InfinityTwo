# RLT-RL-ACCEPT-003A — Independent acceptance of RLT-RL-003A

**Candidate:** `8a02d03d1263282fca0ff7a45af7e63d76fcbbb6`, branch `rlt-rl-003a`, sealed.

This branch adds only this folder. `RLT-RL-003A/` stays byte-identical to the candidate; the seal stage checks it, the four superseded evidence files included. Every earlier folder stays unchanged since `28ae1ca`.

| File | Content |
|---|---|
| [accept.sh](accept.sh) | resumable acceptance procedure: preflight, seal, seal-tests, build, gen, run, controls, pvnp, summarize, compare, k7, comparator-tests, bookkeeping; then the receipt and an archive with its SHA-256 |
| [tools/strict_verify.py](tools/strict_verify.py) | the acceptance comparator |
| [tools/comparator_tests.py](tools/comparator_tests.py) | fourteen adversarial tests of both comparators |
| [COMPARATOR-AUDIT.md](COMPARATOR-AUDIT.md) | the sealed comparator reports SAME on five defects; the strict one on none |
| [CONTROLS.md](CONTROLS.md) | registered controls reconciled: passed, withdrawn and not-run halves kept apart |
| [BOOKKEEPING-REVIEW.md](BOOKKEEPING-REVIEW.md) | the bookkeeping rule and seven review points, for the acceptor's verdict |
| [FINDINGS.md](FINDINGS.md) | draft findings report for independent review: certified correctness, reconciled reproduction, validated cost comparisons, incomplete controls, author specifications, foundational commitments |
| [ACCEPTANCE-AMENDMENT-001.md](ACCEPTANCE-AMENDMENT-001.md) | scoped acceptance with reconciled reproduction, beside the strict verdict; PREPARED, NOT ADOPTED ([tools/scoped_receipt.py](tools/scoped_receipt.py)) |
| [CORRECTION-006.md](CORRECTION-006.md) | `scoped_receipt.py` revision 3: C-2 reads `reconcile.py`'s category objects; C-3 parses `receipt.py`'s correctness row against `receipt.json`; C-7 may reuse a completed full verification when every verification path is byte-identical. Genuine-fixture controls in [correction-006/tools/gaps006.py](correction-006/tools/gaps006.py); [results](correction-006/RESULTS.md) |
| [CORRECTION-005.md](CORRECTION-005.md) | acceptance-tool hardening: gaps G-01 … G-14 and G-07b reproduced on the base-commit tools, then corrected. Exact rosters and INVALID verdicts in [correction-005/verify005.sh](correction-005/verify005.sh); `scoped_receipt.py` revision 2 binds adoption, bookkeeping, reconciliation, controls and independent full verification. [Results](correction-005/RESULTS.md) |
| [sensitivity-001/REGISTRATION.md](sensitivity-001/REGISTRATION.md) | O-BDD table-size sensitivity experiment, registered only; the sealed comparator stays as it is |
| [CORRECTION-004.md](CORRECTION-004.md) | the five bookkeeping objections B-01 … B-05: rules R-01 … R-05 registered before testing; recomputation, controls P4-1 … P4-4 and A4-1 … A4-4, and [conclusions](correction-004/CONCLUSIONS.md) in [correction-004/](correction-004/); fresh-clone check [correction-004/verify004.sh](correction-004/verify004.sh) |
| [CORRECTION-003.md](CORRECTION-003.md) | reconciliation of the independent replay: E-1 and E-2 errata beside the evidence ([errata/](errata/)), [reconcile.sh](reconcile.sh) on the existing replay with no measurement run, controls RC-0 to RC-11 |
| [CORRECTION-002.md](CORRECTION-002.md) | portable seal: verified against the files git tracks at each folder's sealing commit; the candidate's one generated cache entry excluded by name; negative controls ST-0 to ST-7 ([tools/seal_check.py](tools/seal_check.py), [tools/seal_tests.py](tools/seal_tests.py)) |
| [CORRECTION-001.md](CORRECTION-001.md) | five-section receipt, validation of reused records on resume, interpreter lock; tests CT-0 to CT-8 ([tools/correction_tests.py](tools/correction_tests.py)) |

## Preserved as found; not to be resolved in this acceptance

| Item | State |
|---|---|
| H-4, registered selector-last clause ("one or two cubes") | REFUTED: 2^k cubes |
| H-4′c, F10b selector family with auxiliary variables | BOUNDED: every instance beyond the registered size limits; never measured |
| H-14, ceiling-reaching assertions | NOT MEASURED: the registered source family has none at the pin |
| K-1, M-C half | WITHDRAWN (Amendment 002 §5) |
| K-2 and K-5, second halves | NOT RUN |
| corrections C-1, C-2, C-3, S-1; procedure fixes P-1, P-2 | recorded in RESULTS.md; superseded records kept |

Acceptance replays the registered experiment as it stands. It extends no family and adds no instance.

## Acceptance outcome

`ACCEPTANCE=SAME` is defined in [CORRECTION-001.md](CORRECTION-001.md), D-1. The receipt reports reproduction, answer correctness, control completeness, bookkeeping approval and outstanding author specifications as five separate sections.

Developer machine for scale: 2 cores, 8 GB, Python 3.13.18. The measurement stages took about 9 hours there, of which the tracing subset took about 6.

# RLT-RL-003A — Instrument controls, reconciled

**Correction.** The developer report said that all 17 instrument controls passed. The figure 17 counts **records** in `RLT-RL-003A/evidence/controls.jsonl`, not controls:
- two of those records are baseline measurements;
- K-6 is written once per archive, and K-1 once per mutant;
- K-3, K-7 and K-8 are evaluated elsewhere and have no record in that file.

The table below counts each registered control once and keeps each of its halves in its own state. `RLT-RL-003A/RESULTS.md` is sealed and stays as written. Its controls table lists K-2 and K-5 as "pass", which overstates them; this file is the reconciliation.

States:
- **PASSED**: run, and the expected outcome observed.
- **WITHDRAWN**: removed by a registered amendment as ill-posed.
- **NOT RUN**: registered, no test written.
- **BLOCKED**: waiting on an input.

## Registered controls

| Control | Registered expectation | Half | State | Evidence |
|---|---|---|---|---|
| K-1 | the three A-4 mutants are charged ≥ 2^n operations, n = 12 | M-PY (line events) | **PASSED** | records K-1 ×3: +4,099, +4,098, +139,281 line events over the 117,180 of record `K-1-baseline`; threshold 4,096 |
| | | M-C | **WITHDRAWN** | Amendment 002 §5: M-C transcribes the published functions, so a mutant in the Python source never reaches it |
| K-2 | a function with a known operation count; both meters report it exactly | M-C | **PASSED** | record K-2: unit 10, word 10, expected 10 |
| | | M-PY | **NOT RUN** | no known-count test was written for the M-PY meters |
| K-3 | M-C against M-PY, identical outputs and call counts | — | **PASSED** | `summary.json`, `controls.K-3`: 711 comparisons, no mismatch |
| K-4 | 64, 6,400, 640,000 bits charged 1, 100, 10,000 | MODEL-WORD, M-C | **PASSED** | record K-4-word |
| | Amendment 001 adds the Cook–Reckhow tier | MODEL-LOG, M-C | **PASSED** | record K-4-log-mc: 65, expected 65 |
| | | MODEL-LOG, `CInt` | **PASSED** | record K-4-log-cint: 128, 12,800, 1,280,000 |
| K-5 | a container copy of known length is counted in T and in C | C (charge), M-C | **PASSED** | record K-5: 37, expected 37 |
| | | T (storage), M-C | **NOT RUN** | the selftest checks the charge counter only |
| | | M-PY | **NOT RUN** | — |
| K-6 | upstream clones byte-identical to their pins after the runs | — | **PASSED** | records K-6 ×3, one per archive, from the rerun after every measurement; the earlier pre-run copy is in `superseded/controls-pre-run-superseded.jsonl` |
| K-7 | a sealed value altered in one record gives DIFFERENT there | — | **PASSED** in the developer dry run | `RLT-RL-003A/accept/developer-receipt.tsv`; no `controls.jsonl` record; rerun at acceptance |
| K-8 | `CInt` inputs give outputs identical to `int` inputs | — | **PASSED** | `summary.json`, `controls.K-8`: 66 runs |
| K-9 | the shim reports a known allocation exactly | — | **PASSED**, with a limit | record K-9: 1,000,000 bytes exactly. The control calls the shim directly, not through the runner, so it missed the deployment defect corrected as C-3 |
| K-10 | `check_model` rejects a non-model | — | **PASSED** | record K-10 |
| K-11 | `drat-trim` rejects a corrupted proof | — | **PASSED** | record K-11: `s NOT VERIFIED` |
| K-12 | normalization rejects a repeated literal | — | **PASSED** | record K-12; it also rejects a complementary pair |

**Tally, controls counted once:**
- 9 fully PASSED: K-3, K-4, K-6, K-7, K-8, K-9, K-10, K-11, K-12.
- 1 PASSED with its other half WITHDRAWN: K-1.
- 2 PASSED in one half with the other half NOT RUN: K-2, K-5.
- No control is BLOCKED.

## Records in controls.jsonl that are not controls

| Record | What it is |
|---|---|
| SHIM-BASELINE | the shim's cumulative figure for an empty interpreter, 2,622,692 bytes; a reference value, `pass` written as true by construction |
| K-1-baseline | the unmutated line-event count that K-1 is measured against; `pass` written as true by construction |

## Gates that are not controls

| Gate | State |
|---|---|
| bookkeeping rule, independent reading (Amendment 002 §1) | **BLOCKED**: waiting for the acceptor's verdict on [BOOKKEEPING-REVIEW.md](BOOKKEEPING-REVIEW.md) |
| replay comparator | sealed `verify.py` reports SAME on five defects ([COMPARATOR-AUDIT.md](COMPARATOR-AUDIT.md)); acceptance uses `tools/strict_verify.py` |

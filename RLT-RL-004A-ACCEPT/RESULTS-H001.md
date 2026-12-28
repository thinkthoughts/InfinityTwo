# RLT-RL-004A — Acceptance hardening 001: results

2026-12-28. The [registration](HARDENING-001.md) (`211e8e9`) was committed before any new tool, with gaps G-1 to G-3 reproduced on the frozen candidate's own tools. Addendum 1 follows test run 1.

**Frozen candidate:** `6bb6878dcc60962349ab2d1ff564fb0a0687b9b4`, byte-identical. The driver checks this with `git diff` before anything else. Every developer measurement, prediction, refutation and incomplete run stays as sealed, and nothing was measured again.

## 1. The gaps, before and after

| Gap | Case | Candidate tools | Hardened tools |
|---|---|---|---|
| G-1 | oracle lost on one cell (T-A1) | CERTIFIED | INCOMPLETE_COVERAGE |
| | one cell NO_OUTPUT (T-A2) | CERTIFIED | INCOMPLETE_COVERAGE |
| | one cell absent (T-A3) | CERTIFIED | INCOMPLETE_COVERAGE |
| | an extra cell (T-A4) | CERTIFIED | INCOMPLETE_COVERAGE |
| G-2 | replay ERROR where the developer had TIMEOUT (T-A6) | SAME | EXECUTION_ERRORS (3: the error and two stops that lose their cause) |
| | the same ERROR on both sides (T-A7) | SAME | EXECUTION_ERRORS |
| | replay ERROR where the developer had OK (T-A8) | DIFFERENT | EXECUTION_ERRORS |
| | an unsupported STOPPED (T-A9) | SAME | EXECUTION_ERRORS |
| | NONCANONICAL (T-A10) | DIFFERENT | EXECUTION_ERRORS |
| G-3 | a registered control absent (T-A15) | COMPLETE | INCOMPLETE |
| | an outcome contradicting its label (T-A16) | COMPLETE | FAILED |
| | a failing control with an emptied summary (T-A17) | COMPLETE | FAILED |

## 2. Tests (HARDENING-001 §3)

**29 of 29 pass.** 27 pass against the registration as first written. The other 2 (T-A6, T-A13) pass against Addendum 1, which corrects their execution-error count from 1 to 3. Their categories are as registered. Run 1 is kept as `evidence/tests-run1.json`, and the current run is `evidence/tests.json`.

### Positive

| Test | Outcome |
|---|---|
| T-P1 | developer evidence against itself: SAME, 3,887 EXACT; CERTIFIED 199 of 199; controls COMPLETE; SAME_VERDICTS |
| T-P2 | dry-run quick replay against the developer's quick subset: SAME, 2,132 EXACT; CERTIFIED 108 of 108; COMPLETE; SAME_VERDICTS |
| T-P3 | an earlier TIMEOUT with the runner's STOPPED records after it: SAME, MACHINE_DEPENDENT 2; CERTIFIED |
| T-P4 | the developer's TIMEOUT completing on the replay: SAME, MACHINE_DEPENDENT ≥ 1 |

### Adversarial

| Tests | Outcome |
|---|---|
| T-A11, T-A12 | value differences: DIFFERENT, with no execution error |
| T-A13 | a value difference plus an execution error: DIFFERENT, with the execution errors beside it |
| T-A14 | a malformed line: NOT_COMPARED |
| T-A18 to T-A23 | an extra control, P-8 relabelled, a method missing from P-2, a prediction table altered to match a changed catch, an inconsistent summary, and the original P-5 recount removed: each FAILED |
| T-A24, T-A25 | H-9′ absent: INCOMPLETE. A verdict changed: VERDICTS_DIFFER |

## 3. What changed

All new files are under `RLT-RL-004A-ACCEPT/tools/`.

| File | Rule | Effect |
|---|---|---|
| `compare_h.py` | R-2 | four categories: EXACT, MACHINE_DEPENDENT, EXECUTION_ERROR, DIFFERENT. Each STOPPED record is checked for its cause in the same file. REPRODUCTION is SAME, EXECUTION_ERRORS, DIFFERENT or NOT_COMPARED |
| `receipt_h.py` | R-1, R-3, R-4, R-5 | certified coverage is checked against the plan; every control is revalidated from its fields against `controls_roster.json`; the hypothesis roster must be exact; the SHA-256 of every input is recorded |
| `controls_roster.json` | R-3 | the registered roster and predictions, read from the candidate's `controls.py` by syntax tree, never executed |
| `accept-h001.sh` | §4 | the candidate's stages 2 to 8 unchanged, then the hardening tests, R-2 and the receipt |

The candidate's own `verify.py` still performs roster verification. Its `compare.py` and `receipt.py` stay in place, sealed, and the tests read them for comparison.

## 4. Fresh-clone verification

The driver ran from a fresh GitHub clone of `719d4541635a60e5f86a8345db0ae5bfd247bcce` in quick mode. It reused the genuine dry-run replay records, with SHA-256 `ea007ef6…a5e92`, the same file written by the original dry run, so nothing was measured. Stages 0 to 10 passed:
- candidate unchanged;
- both seals PASS;
- plan SAME;
- roster verification PASS;
- CERTIFIED 108;
- controls COMPLETE;
- tests 29 of 29;
- REPRODUCTION SAME, with 2,132 EXACT, 0 EXECUTION_ERROR and 0 MACHINE_DEPENDENT.

The receipt reads:

| Section | Status |
|---|---|
| REPRODUCTION | SAME |
| ANSWER_CORRECTNESS | CERTIFIED |
| CONTROL_COMPLETENESS | COMPLETE |
| COST_FINDINGS | SAME_VERDICTS |
| AUTHOR_SPECIFICATIONS | OPEN |

The stage record and receipt are in `evidence/fresh-clone-verify-stages.txt` and `evidence/fresh-clone-verify-receipt.json`.

This ran on the developer machine, so it checks the procedure. Independent acceptance is the full VPS run.

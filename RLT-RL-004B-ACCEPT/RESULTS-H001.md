# RLT-RL-004B — Acceptance hardening 001: results

The frozen candidate `5909125` and its folder `RLT-RL-004B/` are byte-identical in this commit: every measurement,
verdict, refutation, incomplete run, control finding, tool and seal. The registration (`HARDENING-001.md`) and the
reproduction of the weaknesses were committed at `0555ade`, before the corrected tools were written. No experiment
ran again: every input below is a file the candidate's own tools already wrote (the sealed developer evidence and the
developer's quick dry run of `accept4b.sh` at `5909125`, kept unchanged in `fixtures/dryrun-quick/`).

## 1. Weaknesses reproduced on the candidate's tools (`evidence/gaps-reproduced.json`)

Every registered prediction held.

| Case | Doctored input | Candidate outcome |
|---|---|---|
| W-1a | one replay record removed | STRICT PASS (same = 2,174) |
| W-1b | one replay record written twice | STRICT PASS (same = 2,176) |
| W-1c | a wrong developer copy of one key, shadowed by the sealed copy | STRICT PASS |
| W-2a | replay OK → TIMEOUT | STRICT PASS, machine_dependent = 1 |
| W-2b | the developer's TIMEOUT faced by a replay ERROR | STRICT PASS, machine_dependent = 1 |
| W-2c | replay OK → STOPPED with nothing stopped before it | STRICT PASS, machine_dependent = 1 |
| W-3a | H-12 removed | receipt written, exit 0, no H-12 row, no defect |
| W-3b | N-12 removed | CONTROL_COMPLETENESS unchanged |
| W-3c | summary true while P-5 and N-12 are false | CONTROL_COMPLETENESS = ALL |
| W-3d | one exhaustive cell removed | gate PASS |
| W-3e | the D-WAVE slice removed | transfer slices complete PASS |
| W-3f | verdict "PROBABLY" | printed as H-12's verdict |
| W-4 | sealed H-25 | PROVED, beside H-25′ and H-25″, although B3:M6:T-5:R64 (R-RED against R-INT, constant increments) has equal totals at R = 47 |
| W-5 | sealed H-20 | one entry, REFUTED by the B-16 rule; the as-written criteria only in a note |

## 2. Corrections

| Rule | Tool | What changed |
|---|---|---|
| R-1, R-2 | `tools/compare_h.py` | the roster comes from the candidate's plan; every key must occur once per side; seven categories; ERROR, NONCANONICAL and REFUSED never count as machine-dependent; STOPPED counts only after a TIMEOUT or OOM earlier in its series; three separate verdicts (EXACT_REPRODUCTION, REPRODUCED_WITH_MACHINE_DEPENDENT_OUTCOMES, NOT_REPRODUCED); keyed experiment files checked for missing, extra and duplicate keys |
| R-3 | `tools/receipt_h.py` | runs, experiments (E-0 to E-10), hypotheses (49) and controls (31) checked against the candidate's registration and plan; verdict vocabulary enforced; agreement recomputed from the records; the controls summary recomputed from the entries; exit 1 on any roster failure |
| R-4, R-5 | `tools/reevaluate_h.py` | four entries added beside the preserved candidate entries, computed from records already written |

The hardened hypotheses, from the sealed evidence:

| Entry | Verdict | Basis |
|---|---|---|
| H-25 (as written: strict saving from ⌈ΔC/Δs⌉) | **REFUTED** | counterexample ΔC = 2, Δs = 1 (equal at R* = 2, strict from 3); observed with constant increments: B3:M6:T-5:R64 R-RED against R-INT (equal at 47, strict from 48), and RL against RL-R in both T-5 series (equal at 1, strict from 2) |
| H-25 (accounting identity) | PROVED | T_a − T_b = ΔC − RΔs |
| H-25′, H-25″ | PROVED (unchanged) | the corrected statements |
| H-20 (as-written criteria) | CONFIRMED | 96 cells: no DISAGREE, no two graphs with equal node and edge counts |
| H-20 (B-16 rule) | REFUTED (unchanged) | equal node counts in 12 cells |

The candidate's own H-25 and H-20 entries stay in place, each with a note pointing to its split entries.

## 3. Adversarial controls of the corrected layer (`evidence/tests.json`)

All 20 behaved as predicted.

| ID | Outcome |
|---|---|
| AH-1 to AH-4 | missing, duplicate (replay side and developer side) and extra keys: NOT_REPRODUCED, each key named |
| AH-5 | OK → TIMEOUT: REPRODUCED_WITH_MACHINE_DEPENDENT_OUTCOMES |
| AH-6, AH-7 | ERROR against TIMEOUT; STOPPED with no stop before it: NOT_REPRODUCED, MISMATCH |
| AH-8 | TIMEOUT then STOPPED in one series: both MACHINE_DEPENDENT, never EXACT |
| AH-9 to AH-14 | hypothesis, control, exhaustive cell or slice removed; inconsistent summary; unregistered verdict: roster FAIL or FINDINGS, each item named |
| AH-15, AH-16 | H-20 or H-25 reported with one criterion: hypotheses roster FAIL |
| AH-17 | an exhaustive cell listed twice: NOT_REPRODUCED, DUPLICATE |
| AH-P1 | the dry-run replay against the sealed evidence: EXACT_REPRODUCTION (2,175 keys) |
| AH-P2 | the sealed evidence against itself: EXACT_REPRODUCTION (3,654 keys) |
| AH-P3 | hardened receipts of the sealed evidence (full) and of the dry run (quick): every roster complete; control findings N-2 and N-20, recomputed |

## 4. Fresh-clone verification and VPS procedure

`tools/verify-h001.sh COMMIT OUT` verifies from a fresh clone, running no experiment: the candidate seal, the candidate
folder identical to `5909125`, the hardening seal, the gap reproduction (byte-identical to the sealed record), the 20
controls, the dry-run comparison and both receipts. Its record from the fresh clone is in
`evidence/fresh-clone-verify/`.

For the VPS: `bash RLT-RL-004B-ACCEPT/tools/accept-h001.sh <hardening commit> quick|full WORKDIR`. It runs the
candidate's pipeline unchanged and replaces only the comparison and the receipt.

# RLT-RL-001A — Findings register

2026-12-20, developer evidence, awaiting independent VPS acceptance. Upstream pin `b79c4275c2fe1aa81ced189aba3a7786e02d363b`. Expectations were [registered](../REGISTRATION.md) in `a26d561`, before any claim below was run. X marks a finding formed later.

**Summary.** The archive replays exactly, and its finite formulas are correct: no mathematical error was found in them. Six implementation or test defects are corrected without changing a byte of the published logs. The finite heat problem is not the classical one; it converges to it. The coefficient 1/2 needs one premise beyond the four usually listed. Two general claims, on cost and on outcomes, reach further than the evidence.

## 1. Author results confirmed

| ID | Result | Evidence |
|---|---|---|
| B-1, B-2 | 259 of 259 checks; all nine logs byte-identical on CPython 3.13. A–G and J also identical on 3.8, 3.10, 3.12 and 3.14 | [baseline](../evidence/baseline/), [python-versions](../evidence/python-versions/) |
| B-3 | 65 of 65 faults reported caught. With the audit corrected (D-6), all 65 are still caught | [baseline](../evidence/baseline/), [candidate](../evidence/candidate/) |
| F-1, F-3 | k stages of exchange equal the binomial path sum over 2^k for every rational configuration, and the archive's own loop computes those weights on every ring | Lean `stages_eq_pathSum`, `loop_eq_folded`, `heat_read_correct` |
| F-2 | total, bounds, reflection, composition and period are kept at every stage | Lean `total_stages`, `stages_bounds`, `stages_reflect`, `stages_add`, `stages_periodic` |
| F-4 | only uniform configurations are read the same at every stage. E.6 tests one-unit bumps; the general statement is now proved | Lean `fixed_iff_const` |
| C-4 | for a fixed mode the exchange converges to the heat equation, with error at most (2/3) n⁴ t h² | Lean `mode_convergence` |
| — | the README's cost ratios (365 to 109,579 and so on) follow from the published tables | recomputed from the logs |
| P | against exact stepping and exact squaring, the reading has the fewest charged operations in 15 of 40 cells, among them M = 256 for k = 10 to 10,000. Counting 64-bit words, it needs less work than schoolbook squaring in 19 cells, more in 16, the same in 5 | [comparators.json](../evidence/comparators.json) |

`heat_read_correct` covers the weights and the sum over all displacements. The grouping of mirrored weights and Python's `Fraction` are covered by the archive's exact tests, not by the proof.

## 2. Implementation and test defects, corrected

Each has a regression test in `tests/test_contracts.py` that fails on upstream and passes on this branch.

| ID | Defect | Reproduction | Correction |
|---|---|---|---|
| D-1 (H-1) | `heat_read` with a negative stage returns all zeros | (8,0,0,0,0,0) at stage -1 gives (0,0,0,0,0,0) | `ValueError` |
| D-2 (H-2) | `wave_split` accepts a longer stage 1, which shifts the chain means | one surplus count of 60 turns (0,3,0,0,0,3) into (198/7,3,0,0,0,177/7) | `ValueError` |
| D-3 (X-1) | `advect_read` silently drops surplus counts | total 13 asserted, 4 returned | `ValueError` |
| D-4 (H-3) | `certify_classical` in C, D, E and F reads only the first name of an import | `import math, wave_core` is certified independent | every name is read. `classical.py` itself was and is independent |
| D-5 (H-4) | no verdict guards the operations charged for the path weights | charging 0 leaves A, E, F and J passing | E.9's recount includes them. The published charge was right |
| D-6 (B-4, X) | 10 of the 65 faults (F.01–07, 19, 28, 29) were counted as caught because the protocol tripped over its own source anchor before any verdict was printed. A whitespace edit was "caught" the same way | [fault classes](../evidence/fault-classes-upstream.json) | a missing anchor is a failed verdict, and H asks for a failure outside the self-test section. All 10 are then caught by real checks |

Three more detections (F.12, F.43, F.57) are protocols stopping with an exception. They are kept as detections and labelled CRASH.

## 3. Mathematical correspondence

| ID | Finding | Status |
|---|---|---|
| M-1 (C-1, C-2, C-3) | The alternating configuration has period two under exchange and never decays. The classical solution with the same initial function decays at once. At no t > 0 do its samples equal any stage. Proved for every classical periodic solution, on every even ring | proved |
| M-2 (C-5) | On six sites no coefficient r makes a radius-one rule reproduce sampled heat flow on modes 1 to 3 | proved |
| M-3 (C-6) | Advection, wave, Laplace and Poisson are exact at nodes given prepared data. Heat and viscous Burgers are convergent only | [CORRESPONDENCE.md](../CORRESPONDENCE.md); Poisson and Burgers rows not formalized |

The archive reports its departure from the continuum openly (E.10, F.7). M-1 therefore contradicts a reading of "heat equation" as exact equality. It does not contradict any verdict in the archive.

## 4. Insufficient premises

| ID | Finding | Status |
|---|---|---|
| R-1 (U-1 to U-6) | Constants, total, reflection and bounds leave every r in [0, 1/2]. Adding "nothing is retained" gives r = 1/2 and only that. The archive states this premise ("divides equally across its two adjacencies") but does not list it as one | proved |
| R-2 (H-5) | "Minimal" describes the wrapper. The heat reading takes V and k; replacing every position by `None` changes nothing | reproduced |
| R-3 (H-6) | "Load-bearing" depends on where Appendix A placed its guards. In five of six rows the derivative serves only the self-check; without that check the same answers come out. Laplace's classical formula in exact ratios is the reading | reproduced |
| R-4 (H-7) | The integral, and exp for Burgers, is evaluated while V1, G and phi are prepared | reproduced |

## 5. Generalizations beyond the evidence

| ID | Claim | Counterexample |
|---|---|---|
| G-1 (H-9) | a reading "can never cost more than its own projection at the same resolution" | in the archive's own charge, 24 of 40 grid cells. Stepping: 128 against 133 at M = 64, k = 1. Squaring: 422 against 250,070 at M = 8, k = 100,000 |
| G-2 (H-8) | "There is no fourth outcome" | T^(k-a) T^a V equals the reading for a = 1, 2, 3, and G's own `classify` returns outcome 0 |
| G-3 | a faster classical method shows "the asserted boundary was incomplete" | not testable as written: no result could count against the claim. A criterion fixed in advance is [proposed](../corrections/readme-wording.patch.md) |
| G-4 (X-2) | the reading costs less than every classical method at every tabled row (wave) | Table C1 leaves d'Alembert's cost blank. On the two families the archive prepares its data from, it needs M additions; the reading is charged 24M + 11 |

G-1 concerns exact evaluation of T^k V. It leaves the tabled comparisons with grid schemes standing.

**What the operation count hides.** At k = 100,000 the numerators have about 100,000 bits, and each operation on them counts as one. At M = 64 squaring is charged 12 times fewer operations but does about twice the 64-bit word work under schoolbook multiplication; in CPython it still ran 8 times faster. Most of the reading's time there goes into reducing fractions: the same formula over one common denominator ran 5 times faster at that cell and 32 times faster at M = 256, k = 10,000. That is a suggestion for the author and is not applied.

Measured time is less favourable to the archive's code: the squaring comparator ran faster in 38 of the 39 cells where both finished. Written over a common denominator, the reading's own formula was the faster of the two in 25 of 40.

## 6. Independent checking

33 theorems, axioms `propext`, `Classical.choice`, `Quot.sound` only. Lean 4.37.0-rc1 accepts the sources. OxiLean 0.1.7 and the pinned Nanoda read the same exports through the unmodified RLT-RV interface:

| Export | Records | OxiLean | Nanoda pinned | Nanoda patched (sensitivity) |
|---|---:|---|---|---|
| RLCore (no Mathlib) | 4,463 | 4,463 PASS | 4,463 PASS | 4,463 PASS |
| RLHeat (Mathlib) | 27,641 | 27,641 PASS | 27,641 PASS | 27,641 PASS |

FAIL, UNSUPPORTED, TIMEOUT, ERROR and NOT_RUN were all zero, and there was no kernel disagreement. The counts are the same for local and closure outcomes. All engines read the same bytes, so agreement says nothing about whether the export is faithful to the source.

## 7. Negative controls

N-1 to N-8 behaved as registered. N-7 (one proof swapped for another in the export) is FAIL in all three replay engines. N-6 shows that the altered uniqueness statement fails to compile, which is weaker than a refutation; `reversal_iff_half` and `T_retains` supply that.

## 8. Predictions compared with results

All registered expectations were met. B-4 was predicted only as "some crashes"; the cause (D-6) was not foreseen.

## 9. Not established

- The paper and P1 were not read. Findings about them rest on the archive's text. Whether P1 Thm 63.2 supplies zero retention is a question for the author.
- The Poisson nodal identity and the Burgers convergence are not formalized.
- No statement is made about Relational Lysis as physics, or about other papers in the series.
- This is one developer environment. Acceptance is pending.

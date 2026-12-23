# RLT-RL-002 — Results under Amendment 002

2026-12-23. Developer evidence, **held for independent VPS acceptance**. Amendment 002 (`57d6bdb`) was committed before any of this work. [RESULTS.md](RESULTS.md) and its evidence stay as they were.

Manuscript-dependent items stay **BLOCKED**: D-1, D-2 and D-4. Nothing here bears on P versus NP or any Clay problem.

## 1. Mutation acceptance with six outcome classes

[tools/outcome.py](tools/outcome.py) classifies each run. Every protocol process runs alone, under a 4 GiB address-space cap, and its peak memory is read from the kernel.

**A correction before the recorded runs.**
- The first pass of both runs ([first-narrow-pattern files](evidence/mutants2/)) recognised a FAIL line only when FAIL stood first on it.
- pvnp writes its failures as `[FAIL]`, so they fell through to OTHER.
- The test was widened to 002A's own test, the word FAIL anywhere on the line, and both runs were repeated. The first pass is kept.
- For 3SAT the two passes give identical classes.

### 3SAT Appendix H, re-scored cell by cell

[evidence/hmatrix/h-matrix.json](evidence/hmatrix/h-matrix.json). H's own mutation functions, compiled from its unmodified source, were used.

| H's mark | Class observed | Cells |
|---|---|---:|
| `.` (passed) | PASS | 97 |
| `X` (caught) | DETECTED | 46 |
| `X` | CRASH | 24 |
| `X` | TIMEOUT | 1 |

The three predictions:
- **M-1 held:** every cell H marks `.` is PASS.
- **M-2 held:** 25 of H's 71 `X` cells are not detections.
- **M-3 held:** a single protocol uses the memory. Under fault `comp-barred-inverted`, S_lighthouse grows until it cannot allocate: at 2.3 GiB resident under the 4 GiB cap, and at about 6 GiB in the 002A runs, where nothing capped it and the kernel killed it. That is the process behind the earlier memory kills. No matrix cell exceeds 50 MiB, and the other S runs stay near 130 MiB.

**Faults that H reports caught, with no DETECTED cell.**

| Fault | Classes |
|---|---|
| partial-mask | CRASH ×5 |
| solution-flipped | CRASH ×6 |
| solution-dropped | CRASH ×6 |
| clause-dropped | CRASH ×6 |
| descent-short | CRASH ×1 (IndexError) |

So 16 of H's 21 faults are detected by some protocol; for 5, every catching cell is a crash.

- Of the 24 CRASH cells, 18 end in `ValueError: … the instance data has been altered`. This is raised by the fingerprint guard of `resolution.py`, an integrity check written into the archive.
- The registered rule counts any uncaught exception as CRASH, so these are reported as crashes. These 18 are the crashes of solution-flipped, solution-dropped and clause-dropped. A rule that admitted this guard as a check would count those three faults as detected.
- The other crashes are five `AssertionError`s and one `IndexError`.
- `no-eager-forcing` at I is the one TIMEOUT; the fault is still detected by D, E, F and G.

**H.2b, the composition faults against S:**

| Fault | Class |
|---|---|
| comp-terminus-literal | DETECTED |
| comp-residual-partial | DETECTED |
| comp-barred-inverted | **OOM** |
| comp-enter-unpresented | **CRASH** (AssertionError) |

### The 002A mutants, re-scored

[evidence/mutants2/mutants2.json](evidence/mutants2/mutants2.json): 36 entries, of which 3 are ANCHOR.

| Mutant | Recorded in 002A | Now |
|---|---|---|
| T01 | caught (by timeout) | **not caught**: TIMEOUT, as predicted |
| T07, T08 | caught by S | **not caught**: CRASH, `AssertionError` in S |
| P06 | caught by D | **not caught**: CRASH, `StopIteration` in D |
| R07 | caught by A | **not caught**: CRASH, `OverflowError` in A |
| R10 | caught by D | **not caught**: CRASH, `KeyError` in D |
| the other 27 | as recorded | unchanged |

**Prediction M-4 failed.** T01 behaved as predicted, but five more recorded catches are crashes. Under the six classes, 17 of the 33 runnable mutants are detected. No mutant that was "not caught" in 002A becomes caught.

The cost mutants T12 (methods undercharged) and P03 (survey undercharged) stay PASS. So the archives' cost figures remain unchecked by their own protocols.

## 2. Appendix O on the roster

[evidence/workspace-002b/](evidence/workspace-002b/) contains a fresh reconcile of 39 rows, with both registry digests supplied independently: requirements `e73005cd…`, checks `c75cfc07…`.

| Row | Independent | Verdict | Predicted |
|---|---|---|---|
| RP-PRIMITIVE-Appendix_O-input | BLOCKED: `inputs/D-2/draft.pdf` not found | **BLOCKED** | BLOCKED |
| RP-PRIMITIVE-Appendix_O | NOT_CHECKED | **CLAIMED_PASS**, on the published log alone | CLAIMED_PASS |
| primitive K, N | FAIL | CONTRADICTORY | unchanged from 002A |
| the other 35 | PASS | VERIFIED_PASS | unchanged |

**Overall INCOMPLETE**, with gates **G3** and **G4** open, as predicted:
- G3: Appendix O has no registered semantic check, and none can be registered without D-2;
- G4: K, N and O are not VERIFIED_PASS.

## 3. L-1, L-3 and the Tseitin sizes

[lean/Compose.lean](lean/Compose.lean), under Lean 4.37.0-rc1 with Mathlib.

| ID | Lean theorem | Statement, as proved |
|---|---|---|
| L-1 | `l1`, with `go_sh` and `go_count_disj` | the Lean model of `compose` in natural order returns exactly 3 · 7^(m−1) regions on m ≥ 1 disjoint positive clauses |
| L-1d | differential test | the Lean model and the archive's `compose` with `order_given` return the same region family on all **80** instances: disjoint, three signings and chain for m = 1…6, and 50 random instances with n ≤ 12 ([diff-lean.json](evidence/diff/diff-lean.json)) |
| L-3 | `l3_correct`, `l3_size`, `l3_ordered`, `l3_no_redundant`, `l3_nodup` | an explicit diagram D_m with **3m + 2** nodes computes the formula for every m and every assignment. It is ordered: each edge goes to an earlier node, which is a leaf or carries a larger variable. It is reduced: no node has equal children, and no two nodes are equal |
| L-3b | — | **not proved.** That no ordered diagram in natural order has fewer nodes rests on Bryant's canonicity theorem, which is cited, not proved here |

**Replay.**
- Export: 2,848 records, SHA-256 `d9e0bf9b…`.
- OxiLean and both Nanoda builds accept every record.
- **Control.** The proof of `ce3` was replaced by the proof of `l3_size`. All three engines reject `ce3`, and only `ce3` ([replay.json](evidence/lean2/replay.json)).
- The base case `compose_disj_one` is checked by `decide`. OxiLean accepts it.

**Tseitin sizes.** [evidence/a8/a8-extended.json](evidence/a8/a8-extended.json): every refutation is checked step by step.

| Family | Even V measured | Resolution steps |
|---|---|---|
| the archive's own formulas (`tseitin` of S_lighthouse.py) | 6 … 200, all 98 sizes | exactly **40V − 161** at every measured V |
| independent Möbius ladders and prisms (cost.py) | 6 … 200 | exactly **64V − 313** from V = 8; 87 and 79 at V = 6 |

These are **measured** sizes: at each V, an upper bound on the shortest refutation. No bound for all V is proved. 002A's phrase "linear for these graphs" now reads "40V − 161 at every measured size, V ≤ 200".

## 4. C-E1: the 3^m construction, registered and reproduced

Three implementations were written from the registered specification: [explore.py](tools/explore.py), [ce1/ce1.c](ce1/ce1.c) and the Lean model `rgo`. The exact-cover check enumerates all 2^n assignments.

| ID | Prediction | Result |
|---|---|---|
| CE-1 | 3^m regions, exact disjoint cover; disjoint family m ≤ 8, and 20 random signings and relabellings per m | **held** on all 168 instances; all three implementations identical; every cover exact |
| CE-2 | chain: 3, 7, 17, 41, 99, 239, 577, 1393, 3363, 8119, 19601, 47321 for m = 1…12 | **held** exactly; all three identical; every cover exact |
| CE-3 | Lean proof of 3^m for the disjoint positive family, every m | **proved**: `ce3`, replayed by three engines |

C-E1 stays a construction of this study, separate from the archive's composition. On the disjoint family it uses 3^m regions where the archive's uses 3 · 7^(m−1). Both stay above the floor of `cover_bound`, (7/4)^m.

## 5. Acceptance

The consolidated procedure is `RLT-RL-ACCEPT-002/accept.sh`, on branch `rlt-rl-acceptance-002`. Its developer receipt is committed there.

## Still open

| Item | State |
|---|---|
| L-3b, the lower bound for every diagram | not proved; canonicity cited |
| a proved bound for the Tseitin refutations for all V | not attempted; sizes measured to V = 200 |
| manuscript mapping, Appendix O replay | **BLOCKED**: D-1, D-2, D-4 |
| VPS acceptance | pending |

# RLT-RL-ACCEPT-003A — Correction 004: the five bookkeeping objections

2026-12-26. Registered before implementation.

## Basis

- **Independent VPS reconciliation** of acceptance commit `7e6f4b7e6c9b08e2393b16f6b52d801244e383fb` against frozen candidate `8a02d03d1263282fca0ff7a45af7e63d76fcbbb6`: 414 E-1, 4 E-2, 140 machine-dependent, 3 derived hypotheses, 0 unexplained. The 12 reconciliation controls and 8 seal controls pass.
- **The acceptor recorded five objections** to `BOOKKEEPING-REVIEW.md`: B-01 to B-05 below.

## What stays unchanged

- The frozen candidate, every earlier manifest, receipt and failed attempt, and every negative finding. The strict comparator's verdict on the replay, DIFFERENT, stands.
- RLT and RLT-RV.

New evidence goes into `RLT-RL-ACCEPT-003A/correction-004/`, beside the sealed evidence, never replacing it. Each recomputed record carries the rule it was computed under.

## Tiers

Every figure keeps its tier, and tiers are never summed:
- **MODEL-UNIT, MODEL-LOG, MODEL-WORD:** abstract charges, M-C and the integer instrument.
- **MEASURED:** process and phase CPU, wall time, peak resident memory.
- **Memory:** peak live and cumulative allocation, kept apart as in Amendment 001 §5.

The rules below change MODEL charges (B-03, B-04, B-05) and MEASURED phase boundaries (B-01, B-02). They never move a figure from one tier to another.

## B-01. DECIDE uses different witness-selection operations

**Objection.** M-PY's A-COMP DECIDE takes `min` over the frozenset, which examines every cube. M-C takes the first stored cube.

**Affected.** M-PY A-COMP DECIDE phase CPU in every plain run: 922 records, MEASURED tier.

**Published claims.**
- None use the M-PY DECIDE figure.
- RESULTS' DECIDE figures are M-C MODEL charges: A-COMP 25 at F1 m = 8, O-BDD 33, A-PROD 1,077.

**Rule R-01.** For one representation, both meters use the same witness selection: one extraction of an arbitrary stored element, charged as one selection, plus the n witness symbols.
- M-C already does this for A-COMP (first cube).
- M-PY becomes `next(iter(family))`.
- A method with no stored witness charges the whole procedure that finds one: O-BDD's root-to-leaf walk, O-DPLL's search to its first model. That walk or search is part of its DECIDE.
- The two meters may return different witnesses. Each witness is certified by `check_model`.
- The least model is a separate, already-measured task: NTH-CANON rank 0.

**Expected.**
- M-C DECIDE charges are unchanged.
- M-PY DECIDE phase CPU is no greater than before on every run with at least 1,000 cubes. This is a MEASURED, directional prediction, stated for those runs only.
- Every M-PY witness is accepted by `check_model`.

## B-02. ENUM consumer hashing is inconsistently charged

**Objection.** M-PY ENUM phases of A-COMP and A-PROD include the certification hash. A-CL ENUM phases do not.

**Affected.**
- M-PY ENUM phase CPU of A-COMP (920 records) and A-PROD (332 records).
- A-CL already conforms to R-02 and is unaffected.
- M-C hashing (`hadd`) is uncharged in MODEL tiers for every method, so no MODEL charge is affected.

**Published claim.** Table T3 places A-COMP and A-PROD ENUM CPU, both "with hash", beside the four A-CL methods, without hash.

**Rule R-02.** The ENUM phase ends when every model has been materialized as a Python list. Hashing for certification is a separate phase (`certify`), reported and excluded from ENUM. This is exactly what A-CL already does, since those methods return their list.

**Expected.**
- Model counts and model-set hashes are identical to the sealed records on every rerun.
- ENUM phase CPU falls on every T3 row whose sealed ENUM CPU is at least 0.05 s, the noise floor. This is MEASURED and directional.

## B-03. CInt leaves ordinary integer operations uncharged

**Objection.** `CInt` charges only operations on magnitude-derived values. Integers created inside the reading (lengths, indices, counters) are uncharged.

**Affected.**
- MODEL-UNIT and MODEL-LOG of `C_reading.resolve`: 68 `h14-read` runs, WORKED and SECOND × 2^b, b = 0 … 256.

**Published claims (H-14).**
- MODEL-UNIT stays 97 at every b.
- MODEL-LOG rises by exactly 151 per b (WORKED) and 154 per b (SECOND), with zero residual.

**Rule R-03.** Every integer operation the reading executes is charged:
- every binary arithmetic, unary arithmetic and comparison whose operands are integers, in `C_reading` and `D_boundary`;
- the additions and comparisons performed inside `sum`, `min`, `max`, `sorted` and `abs` on integers.

How it is done:
- **AST instrumentation:** an instrumented copy of each module's source is compiled, with each such operation routed through a charging function. Inputs are plain `int`. The upstream files are unchanged.
- **Charges:** MODEL-UNIT 1 per operation; MODEL-LOG ℓ(x) + ℓ(y), or ℓ(x) for a unary operation.
- **Excluded and listed:**
  - comparisons on non-integers (tuples, lists), counted apart as OTHER;
  - `range` iteration;
  - `len`;
  - operations inside uninstrumented callees.

**Expected.**
1. Outputs identical to the uninstrumented reading on all 68 runs.
2. MODEL-UNIT constant across b for each base.
3. MODEL-UNIT greater than 97.
4. MODEL-LOG linear in b with zero residual, at a slope of at least 151 (WORKED) and 154 (SECOND).

**The conclusion survives** if 2 and 4 hold: the archive's operation count is constant, and the bit-length charge grows linearly in b over b ≤ 256.

## B-04. BDD initialization is uncharged in MODEL tiers

**Objection.** O-BDD's unique table (2^20 entries), computed table (2^18) and per-clause cache clearing are uncharged.

**Affected.** Every M-C MODEL charge, since the rule below applies to every M-C method for consistency: 3,457 finished M-C runs.

**Published claims.**
- RESULTS' F1 m = 8 comparison: O-BDD construction 794 against A-COMP 391,343,041.
- Tables T1 and T2.

**Rule R-04**, by kind of code:

| Kind | Methods | What is charged | Charge per element |
|---|---|---|---|
| (a) native C comparators | O-BDD, O-CE1, O-CNT | every element initialized before use whose initial value the program relies on (memset, cleared tables, zeroed buffers that are read before they are written), and every element moved when a dynamic array grows; charged in the phase that uses it | MODEL-UNIT 1, MODEL-LOG 1 (ℓ of 0 or −1 is 1), MODEL-WORD ⌈bytes/8⌉ over the region |
| (b) transcriptions | A-COMP, O-DPLL | the modeled Python program's container creations: set, frozenset, dict and list, one unit each. Elements were already charged by the registered kinds. Tuples are records whose fields are charged as the operations computing them, and stay uncharged. C-only buffer management of a transcription stays uncharged and is disclosed | 1 per container in each tier |

Parsing the instance (`load`) and the reporting count of final nodes remain bookkeeping, as registered.

**Expected, exactly:**
- **O-BDD construct:** + 2^20 + (m + 1) · 2^18, plus, at each node-array growth from capacity c, 2^20 + 2c moves.
  - F1 m = 8 (110 nodes, no growth): 794 → 3,408,666.
- **O-BDD count:** + `peak_nodes` (memo marks cleared before counting).
- **O-BDD DECIDE, NTH and ENUM:** unchanged.
- **O-CNT count:** + n.
- **A-COMP:**
  - bands: + n + 2;
  - construct: + 2 · `calls_go` exactly. F1 m = 8: 391,343,041 → 403,147,155;
  - readings: unchanged.
- **O-DPLL search:** + 3 + 2 · P + 4 · `branches`, with P the number of frames popped (reported).
- **O-CE1:** under R-05 below.

**Predicted comparison on F1.**

| m | A-COMP construct (predicted) | O-BDD construct (predicted) | Larger |
|---:|---:|---:|---|
| 5 | 787,575 | 2,621,750 | O-BDD |
| 6 | 6,417,920 | 2,884,024 | A-COMP |

So O-BDD exceeds A-COMP for m ≤ 5, and A-COMP exceeds O-BDD from m = 6. At m = 8 the ratio falls from 4.9 × 10^5 to about 118.

**What this means for the published claim.**
- The registered statement "where models are many, the flat cube family is large; a reduced ordered decision diagram of the same function has 26 nodes" concerns representation size, and it survives unchanged.
- The construction-cost comparison survives in direction for m ≥ 6, and reverses for m ≤ 5.

## B-05. O-CE1 construction includes optional enumeration storage

**Objection.** With ENUM on, each cube's storage is charged to construction.

**Affected.** O-CE1 construction charges on runs with ENUM: F1 m ≤ 9 and every other O-CE1 run whose model count is at most 5 × 10^7.

**Published claims.** T1 O-CE1 construct; the F1 m = 8 comparison (647,878).

**Rule R-05.** Storage needed only by a later, optional task is charged to that task. O-CE1's cube storage and its growth moves are charged to ENUM.

**Expected.**
- O-CE1 construct with ENUM equals O-CE1 construct without ENUM, exactly, on every instance where both are run.
- F1 m = 8: 647,878 → 641,317.
- The ENUM charge rises by the cube count plus the growth moves.

## Controls (`correction-004/tools/controls004.py`)

| ID | Kind | Case | Expected |
|---|---|---|---|
| P4-1 | positive | `mc004` on every finished M-C run: every non-charge field equals the sealed record (E-1 for `O-DPLL:first`) | identical |
| P4-2 | positive | AST instrument on a function with a known count: 10 integer additions and 3 comparisons in a loop of 5 | unit 65 |
| P4-3 | positive | AST-instrumented `resolve` against uninstrumented, all 68 runs | identical outputs |
| P4-4 | positive | O-CE1 with and without ENUM, every F1 and F2 instance | construct equal |
| A4-1 | adversarial | a mutant of `mc004` that drops the per-clause cache clearing charge, on F1 m = 3 | O-BDD construct differs from the R-04 prediction by exactly m · 2^18 |
| A4-2 | adversarial | an instrumented reading with a hidden integer loop of 2^b iterations, b = 8, 12 | MODEL-UNIT grows by at least 2^b |
| A4-3 | adversarial | the old M-PY DECIDE (`min`) beside R-01 on F1 m = 7 | the old one examines every cube; flagged as non-conforming |
| A4-4 | adversarial | an ENUM phase that hashes inside, in the rerun harness | flagged as non-conforming to R-02 by the phase audit |

## Conclusions report

`correction-004/CONCLUSIONS.md` states, for each objection:
- whether each prediction held, as CONFIRMED or REFUTED, with figures;
- whether each published conclusion survives, survives in part, or fails.

## Not part of this correction

- **Acceptance.** The scoped acceptance amendment is a separate document, `ACCEPTANCE-AMENDMENT-001.md`. It is prepared for the acceptor and not adopted here.
- **Bookkeeping.** The gate stays with the acceptor. The objections are answered here, not approved.

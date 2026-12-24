# RLT-RL-003A — Amendment 002: implementation decisions

2026-12-24. Registered with the implementation commit and **before the registered measurement run**. Amendment 001 and the registration stand except where this file says otherwise.

**Disclosure of checks run before this amendment** (instrument development; each is repeated in the registered run):
- M-C against M-PY on seven small instances (F1 m = 2; F3 m = 4; F4 independent d = 4.26 seed 1 n = 10; F10a k = 4 in both selector orders; F8 Möbius V = 6; F2 m = 4 seed 1 in order random2). Call counts of `go`, `barred` and `at_residual`, all eight Ledger fields, model-set hashes and native i-th models agreed exactly.
- Five smoke runs of `pvnp_prim.py` (H-12; H-13 at n = 6; H-14 at b = 0 and 64; unary at b = 4).
- `gen.py` used O-EX counts to **construct** F10b and F11, as written in §6. Those counts are construction steps; the oracle stage recomputes them.

## 1. Bookkeeping rule (Registration §3 rule 5)

| Charged | Bookkeeping, uncharged in MODEL tiers |
|---|---|
| M-C: every operation inside the construction and reading functions, by the kinds in §5 | parsing the instance file, writing JSON, the model-set hash used for certification, writing cube lists |
| M-PY: phase CPU of the upstream call itself | loading the instance, JSON, the `CountingList` wrapper's own iteration bookkeeping |
| M-PY ENUM phase | includes the consumer's hash of each model; this is stated in every ENUM row |

MEASURED process figures (runner) cover the whole process, bookkeeping included. Phase CPU figures cover phases only.

**Independent reading.** The registration asks for an independent reader of this rule before measurement. No independent reader is available in this session. The rule is therefore read independently at VPS acceptance, before any result is accepted, and the developer run is labelled as preceding that reading.

## 2. Orders

| Families | Orders for A-COMP |
|---|---|
| F1, F3, F7, F12; F2 seeds 1–3 | natural, closing, reversed, random1, random2, random3, clause-interleaved |
| F10a, F10b | sel-first, sel-last, closing |
| every other instance | natural, closing |

- `closing` is computed by the unmodified `order_closing` on each instance.
- `random_s` is a `random.Random(s)` shuffle.
- `clause-interleaved` lists variables in order of first appearance, clause by clause.
- O-BDD runs in natural and closing orders.

## 3. Skip rule

A run predicted to exceed its limit is recorded **NOT_RUN_PREDICTED**, with the predictor's value. It is never recorded as a measurement or a zero. The predictors are M-C figures already measured on the same instance.

| Run | Runs only if |
|---|---|
| M-PY A-COMP | M-C `calls_go` ≤ 1,000,000 |
| M-PY A-PROD | M-C O-DPLL `branches + forced + emitted` ≤ 1,000,000 |
| M-PY ENUM phase (A-COMP, A-PROD) | model count ≤ 1,000,000 |
| A-CL `enumerate_all` | 2^n · m ≤ 30,000,000 |
| A-CL Davis–Putnam, DPLL-JW, CDCL (they list all models) | model count ≤ 300,000 and n ≤ 40 |
| M-C ENUM, O-DPLL all models | model count ≤ 50,000,000 |
| A-COMP, both meters | Registration §8: m ≤ 8 on F1, F2; n ≤ 30 elsewhere; else BOUNDED |

Within a **series** (a family with its parameters other than size), sizes run in increasing order, and a method stops after its first TIMEOUT or OOM. Two series run at a time on the two cores, so MEASURED wall times include contention.

## 4. Tracing subset

The modes `profile`, `lines`, `tracemalloc` and `shim` run only on:
- F1, F3, F7, F9, F10a, F10b, F11 and F12;
- F2 seed 1;
- F4 with the independent generator, seed 1, d ∈ {2, 4.26};
- F8 Möbius.

Each also needs a `plain` run that finished within 60 s. The shim's baseline, an empty interpreter run, is recorded once.

## 5. Instruments

**MODEL-UNIT kinds in M-C:**
- one per mask operation (and, or, not, compare, zero test);
- one per integer comparison or arithmetic on indices and counts;
- one per container element inserted, copied or examined;
- one per function call.

MODEL-LOG and MODEL-WORD follow Amendment 001 §3.

**Scope corrections.**
- **K-1, M-C half.** M-C transcribes the unmodified functions, so a mutant in the Python source never reaches it. The registered expectation that M-C charges ≥ 2^n on the A-4 mutants is **withdrawn as ill-posed**, and recorded as an instrument-design finding. K-1 is tested with M-PY line events (`lines` mode) and MEASURED CPU on the three A-4 mutants of RLT-RL-002.
- **O-DPLL.** It is the M-C transcription of `produce`. It is written from that source and is therefore independent of it in code only, never in algorithm. H-7's "independent DPLL with the same rules" is satisfied in that weaker sense. Agreement between the two is reported as transcription agreement (K-3), not as independent confirmation.
- **A-COMP readings in M-PY.** The readings are 003A code that calls the archive's `read_region`, `free_count` and `region_str`. Python DECIDE takes the least cube of the frozenset, since the descent's own first cube cannot be recovered from a frozenset.

## 6. Instances (generated by `tools/gen.py`)

414 instances, every one normalized:

| Family | Count |
|---|---:|
| F1 | 17 |
| F2 | 160 |
| F3 | 12 |
| F4 | 144 |
| F5 | 12 |
| F6 | 10 |
| F7 | 3 |
| F8 | 24 |
| F9 | 6 |
| F10a | 9 |
| F10b | 4 |
| F11 | 5 |
| F12 | 8 |

- **F10b cores:** archive Tseitin V = 6 and V = 8; and the first seeds whose independent density-10 instance is unsatisfiable by O-EX: n = 10 seed 1, n = 12 seed 1.
- **F11:** random clauses, each satisfied by a planted assignment (seed 11), added in batches of four until O-EX reports exactly one model.

The generator's output digest is sealed with the evidence.

## 7. F13 design

| Item | Instances |
|---|---|
| H-13 | `E_surplus.resolve` on `C_reading.assertion(n, 1, seed = 1000n)`, n = 4 upward until the first limit; `plain` and `tracemalloc` |
| H-14, structural reading | `C_reading.resolve` on WORKED and SECOND × 2^b, b = 0 … 256 in steps of 8; `int` and `CInt` inputs (K-8) |
| H-14, ceiling | the first three assertions of `C_reading.families()` whose reading reaches the ceiling, × 2^b, same b |
| H-14, unary | `E_surplus.resolve` on WORKED × 2^b, b = 0, 4, 8 … until the first limit |
| H-12 | `Appendix A.build_solved_state(N)`, N ∈ {1, 2, 3, 4, 5, 8, 16, 64}: object identity of each conjugate against the prior stratum, plus a static search of the 3SAT sources for any use of the primitive chain |

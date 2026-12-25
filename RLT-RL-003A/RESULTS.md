# RLT-RL-003A — Results

2026-12-24. Developer evidence under the [registration](REGISTRATION.md), [Amendment 001](AMENDMENT-001.md) and [Amendment 002](AMENDMENT-002.md). **Held for independent VPS acceptance** ([accept/accept.sh](accept/accept.sh)). Every statement below concerns the instances and sizes run, listed in [evidence/instances.jsonl](evidence/instances.jsonl). Nothing here bears on P versus NP or any other open problem.

Bases (registration §6):
- **FINITE**: a program and an oracle on stated instances. Every row here is FINITE unless it says otherwise.
- **LEAN**: the RLT-RL-002 theorems `cover_bound` and `ce3`. They are cited, not reproved.

Tables T1–T8 are in [evidence/tables.md](evidence/tables.md); every figure there comes from a raw record in [evidence/](evidence/).

## Answer to the registered question

**Does boundary assertion avoid enumeration by constructing a compact representation?** On these instances, the object the archive asserts compactly is the instance itself.
- `boundaries` is an exact, invertible re-encoding of the normalized clause list.
- The answers come from a second construction, `compose` or `produce`, which the archive charges nothing.

**What does that construction cost?** Three findings, each on the instances run:
- **The cost tracks the search, not the answer.** On unsatisfiable formulas the answer is empty while construction is large. On the archive's own Tseitin formula at 20 vertices, `compose` makes 3,143,679 calls (MODEL-UNIT 216,962,032) to return no cube; CaDiCaL decides it in 1,123 decisions, with a 2,181-line DRAT proof that drat-trim verifies.
- **Where models are many, the flat cube family is large.** On F1 at m = 8 it holds 2,470,629 cubes, 316 Mbit as stored. A reduced ordered decision diagram of the same function has 26 nodes.
- **Counting and the i-th model are not readings of a compact boundary.** Through `produce`, counting emits every model once (H-9), and `produce_nth(i)` emits at least i + 1 models (H-10). From the cube family, counting is one addition per cube. From the decision diagram it is one pass over 26 nodes.

**Where the assertion's figure holds.** It is n + 1 + km structural acts, and that figure is correct as a count of the instance's symbols. Production also discards no complete assignment on any instance run (H-7), as the archive reports. Branches abandoned at a conflict are counted separately, as closures, and they are positive on every unsatisfiable instance with m ≥ 2.

## Certification (Amendment 001 §6)

| Task | Certified by the oracle (n ≤ 24) | Above the oracle: agreement among ≥ 2 methods | One method only | Failures |
|---|---:|---:|---:|---:|
| DECIDE | 5,958 (witness or DRAT) | — | — | 0 |
| COUNT | 4,539 | 603 | 0 | 0 |
| ENUM | 4,537 | 549 | 0 | 0 |
| NTH-CANON | 947 | 66 | 18 | 0 |
| NTH-NATIVE | 531 runs whose every returned model passes `check_model`; the order itself is not certifiable | | | 0 |

**DECIDE.**
- Every SAT answer carries a witness accepted by `check_model`.
- Every UNSAT answer rests on its instance's DRAT proof: 102 unsatisfiable instances, 102 proofs verified.
- CaDiCaL agrees with the oracle on all 414 instances.
- Every DECIDE answer of every method is certified, O-CE1's included after correction C-2. The counts are in [evidence/summary.json](evidence/summary.json), `certification`.

Agreement is reported apart from certification, as registered. Counts, enumerations and canonical ranks above n = 24 are AGREEMENT, never certified.

## Hypotheses

| ID | Outcome | Evidence |
|---|---|---|
| H-1′a | **CONFIRMED** | single normalized clauses on n ≤ 5, widths 1–3: 130 clauses, injective, image exactly {mask ≠ 0, value ⊆ mask}, inverse exact; all 16,900 two-clause lists injective; the inverse recovers every registered instance exactly |
| H-1′b | **CONFIRMED** | every permutation of a clause gives the same pair |
| H-1′c | **CONFIRMED** | a repeated literal and a complementary pair each raise `AssertionError`; a repeated clause is kept as two equal pairs |
| H-1′d | **CONFIRMED** | Appendix Q's instance (n = 10,000, m = 42,600, 137,801 acts): integer payload 68.2 MB, inside the predicted 39.9–79.9 MB; Python objects 74.9 MB; a positional encoding of the same clauses takes 1.92 Mbit (0.24 MB) |
| H-2 | **CONFIRMED** | F1 natural order: 3 · 7^(m−1) cubes exactly for m = 1 … 8. O-CE1: 3^m on every F1 and F2 instance run. No order on F1 gives fewer cubes than ⌈(7/4)^m⌉ (LEAN `cover_bound`, consistent on every instance). Every unsatisfiable instance: 0 cubes |
| H-3 | **CONFIRMED**, transcription basis | M-C and M-PY agree on calls of `go`, `barred`, `at_residual`, on cubes and counts, and on every Ledger field: 711 comparisons, no mismatch (K-3) |
| H-4 | **CONFIRMED** for unsatisfiable instances | 162 A-COMP runs on unsatisfiable instances: every one returns 0 cubes, after 14 to 3,143,679 calls |
| H-4, registered selector-last clause | **REFUTED** | F10a selector last: 2^k cubes (16 … 1,048,576), not one or two. Predicted to fail before measurement (Amendment 001 §2) |
| H-4′a | **CONFIRMED** | F10a selector first: exactly 1 cube for every k; 12 … 212 calls |
| H-4′b | **CONFIRMED** | F10a selector last: exactly 2^k cubes for k = 4 … 20, with 47 … 3,145,727 calls |
| H-4′c | **BOUNDED** | every F10b instance has n = 34 … 133, beyond A-COMP's registered n ≤ 30 and the oracle's n ≤ 24. A design error of Amendment 001: one auxiliary per clause. F10b's projected counts were never measured |
| H-5 | **CONFIRMED** | 863 satisfiable A-COMP runs: calls ≥ cubes, and set-element operations ≥ Σ depth, on every one |
| H-6 | **CONFIRMED** | `order_closing`'s termini iterations equal n·m + m·n(n+1)/2 exactly on all 414 instances |
| H-7 | **CONFIRMED**, transcription basis | Ledger identical node for node (K-3). Closures positive on all 102 unsatisfiable instances with m ≥ 2. Discarded is 0 on every run. F4: peak summed frame elements exceed n + m on all 140 instances run, and stay ≤ 0.44 · n·m |
| H-8 | measured | T1, T6, T7. `produce_first` on F1 m = 8: MODEL-UNIT 1,077. A-COMP needs its whole construction before reading (391,343,041); its reading is then 25. CaDiCaL: 0 decisions on F1 (solved before search) |
| H-9 | **CONFIRMED** | 332 `produce_count` runs: emitted equals the model count on every one |
| H-10 | **CONFIRMED** | 687 `produce_nth` runs: emissions ≥ i + 1 on every one |
| H-11 | **CONFIRMED** | 7,962 ENUM runs, every method: symbols written equal count × n exactly |
| H-12 | **CONFIRMED** | `build_solved_state(N)` for N up to 64: every conjugate is a fresh `Term`, none is the prior stratum (0 of 64), despite the docstring's "held by reference". 2N + 1 is reached as raw identities − 2 (131 − 2 at N = 64). No 3SAT source refers to the primitive chain |
| H-13 | **CONFIRMED** n = 4 … 24 | `E_surplus.resolve` holds exactly 2^n sub-collection entries at every n (16,777,216 at n = 24), while its `work` reports 1,265. tracemalloc peak live: 1.21 GB at n = 23; OOM at n = 24 under the 4 GiB cap. Plain runs stopped at n = 24, the end of the driver's range, which is not a limit |
| H-14, structural reading | **CONFIRMED**, b = 0 … 256 | WORKED and SECOND × 2^b: the archive's RAM count stays 46, and MODEL-UNIT stays 97. MODEL-LOG rises by exactly 151 per b (WORKED) and 154 per b (SECOND), with zero residual. K-8: outputs identical with `CInt` inputs on every run |
| H-14, ceiling | **NOT MEASURED** | none of the 400 assertions of `C_reading.families()` reaches the ceiling at the pin, so the registered set is empty. No substitute was chosen after the fact |
| H-14, unary | **CONFIRMED** | `E_surplus.resolve` on WORKED × 2^b: CPU 0.04 s at b = 8, 1.4 s at b = 16, 24.5 s at b = 20; OOM at b = 24 with 4.0 GB resident |

## Matched comparisons, F1 (T1, T2)

All figures are MODEL-UNIT (M-C), on the same instance and the same task.

| m = 8, n = 24, 5,764,801 models | Construct | Representation | DECIDE | COUNT | NTH-CANON ×3 | ENUM |
|---|---:|---:|---:|---:|---:|---:|
| A-COMP, natural order | 391,343,041 | 2,470,629 cubes, 316 Mbit | 25 | 2,470,629 | 4,941,466 | 152,355,455 |
| O-CE1 | 647,878 | 6,561 cubes | witness during construction | 6,561 | NOT_APPLICABLE | 210,003,465 |
| O-BDD, natural order | 794 | 26 nodes (peak 110) | 33 | 72 | 153 | 151,806,424 |
| A-PROD (O-DPLL transcription) | — | none kept | 1,077 | 384,800,509 (with ENUM) | NATIVE order only | same run |
| O-CNT | — | — | NOT_APPLICABLE | 300,125 | NOT_APPLICABLE | NOT_APPLICABLE |

Every ENUM writes 138,355,224 symbols. Above that output, the methods differ by construction alone.

**MODEL-LOG.** A-COMP construction at m = 8 costs 5.50 × 10⁹, beside 3.91 × 10⁸ unit operations. Masks are 24-bit operands, so each mask operation is charged at most 48. Counts are charged by their bit length in every reading (T2, brackets).

## Orders (T4)

- On F1, natural, closing, reversed and clause-interleaved orders give the same 3 · 7^(m−1) cubes. Random orders give fewer: 1,457,493 – 1,866,165 at m = 8.
- On F12, `order_closing` gives more cubes than natural order at every m ≥ 2: 1,921,601 against 1,442,841 at m = 8. The clause-interleaved order gives the most, 2,470,629, the same as F1's natural order.
- On the archive's Möbius Tseitin at V = 20, `order_closing` cuts `compose`'s calls from 3,143,679 to 24,571.

## Memory (T8)

- **Peak live and cumulative allocation are separate quantities.**
  - In M-C, `compose` at m = 8 holds 347 MB at peak and allocates 616 MB in all.
  - O-BDD's 7.36 MB is its fixed unique table.
- **M-PY.** `tracemalloc` (peak live) and the shim (cumulative) ran in separate processes; T8 lists both.
  - Each measured process starts at about 7.3 MB cumulative after its imports; an empty interpreter's baseline is 2.62 MB.
  - F1 m = 6: `compose` holds 10.3 MB at peak during construction and allocates 74.9 MB over the whole process.
  - `produce`'s ENUM phase holds about 0.14 MB at peak at every m run, while its cumulative allocation stays near the import baseline. The generator keeps only its frames, as the archive's Appendix F states.
- Instructions retired: NOT_AVAILABLE on the developer machine (the kernel refused `perf_event_open`). CPU and peak RSS are MEASURED.

## Instrument corrections after measurement

Each was found in the developer evidence. Each is corrected, the affected runs repeated, and the original records kept in [evidence/superseded/](evidence/superseded/).

| ID | Defect | Effect | Correction |
|---|---|---|---|
| C-1 | M-C's peak summed frame elements kept a running total that missed discharges and consumed forcings inside a frame. It drifted upward, to 8,136 × n·m on F4 | H-7's peak figures only | exact recount over the stack and current frame at each step; checked against the unmodified generator's own frames at every yield (corrected ≥ observed on all five probes). All 414 O-DPLL full runs repeated; on 398 completed runs only `peak_frame_elements` changed |
| C-2 | O-CE1 put enumeration charges into its construction block whenever ENUM ran (F1 m = 9: 1.65 × 10⁹ against 7.1 × 10⁶ at m = 10), and reported SAT without a witness | O-CE1 construction figures; 308 DECIDE answers uncertifiable before the correction, all certified after it | separate construct, count and enumerate blocks, and a witness on every SAT run. All 414 O-CE1 runs repeated |
| C-3 | the malloc shim was preloaded into the runner as well, whose exit overwrote the child's figure (every shim record read 5,040 bytes) | every cumulative-allocation figure | the shim is preloaded through `env` into the measured process only. All 264 shim runs repeated |
| S-1 | the summarizer graded the DECIDE run (`O-DPLL:first`, which stops at the first model) as an ENUM answer: 289 spurious ENUM failures and 282 spurious disagreements | certification report only | the DECIDE run is graded on DECIDE alone. Every remaining ENUM answer certifies or agrees |

**Acceptance-procedure fixes found by the developer dry run.** Neither touches any recorded result:

| ID | Defect | Fix |
|---|---|---|
| P-1 | the resume index added to `run_all.py` after the environment stopped (§ below) required a `method` field, which oracle, certificate and closing records lack; a fresh run would have stopped at its first stage | key falls back to the record kind. The developer's oracle, certificate and closing stages ran before the resume index existed |
| P-2 | `verify.py` compared the oracle's MEASURED block | the oracle's `measured` block is excluded, as for every other stage |

**Interruption.** The cloud environment stopped once during the C stage. The driver was made resumable: logged runs are reused, and the series-stop state is rebuilt from them. Runs in flight were rerun from the start. The evidence has no duplicate keys.

## Negative findings and limits, kept as found

- **K-1, M-C half: withdrawn as ill-posed** (Amendment 002 §5). M-C transcribes the published functions, so a source mutant never reaches it. On the M-PY side, line events catch all three hidden-enumeration mutants of RLT-RL-002: +4,099, +4,098 and +139,281 events at n = 12, against a threshold of 4,096.
- **O-DPLL is a transcription of `produce`.** It is independent of `produce` in code only, so H-3 and H-7 rest on transcription agreement.
- **F10b was never measured**, as H-4′c above records.
- **The ceiling arm of H-14 has no instances.**
- **The skip rule gates M-PY A-PROD on the full enumeration's size**, so cheap DECIDE runs were also skipped. F1 m = 7 `produce_first` is NOT_RUN_PREDICTED even though O-DPLL decides it in 1,077 unit operations.
- **Our own comparators reached their limits.** O-CNT, which has no component caching, times out at F1 m = 24, and O-CE1 times out there too. O-BDD times out on Tseitin V = 40 and on PHP h = 6. The archive's methods and ours are held to the same limits.
- **The bookkeeping rule has had no independent reading yet.** The acceptance procedure holds that stage BLOCKED until an acceptor records a verdict.
- **Run classes.** Every NOT_RUN_PREDICTED and BOUNDED record carries its predictor or reason: [evidence/summary.json](evidence/summary.json), `run_classes`. Seven tracing runs reached the 300 s limit (five `profile`, two `lines`); their series stopped there.

## Controls

| Control | Result |
|---|---|
| K-1 (M-PY) | pass: all three mutants caught by line events |
| K-2, K-4 (word, log), K-5 | pass |
| K-3 | pass: 711 comparisons |
| K-6 | pass: the three upstream clones are byte-identical to their pins after the run |
| K-7 | in the acceptance procedure: a tampered copy of the sealed evidence must be reported DIFFERENT at exactly that record |
| K-8 | pass on every pvnp run |
| K-9 | pass: exactly 1,000,000 bytes |
| K-10, K-11, K-12 | pass: non-model rejected; truncated DRAT proof `s NOT VERIFIED`; repeated literal and complementary pair rejected |

## What the author is asked to specify

Registration §7 items S-1 to S-8 stand. The results add two questions for S-1 and S-6:
- the unsatisfiable rows of T6, where a large descent returns an empty boundary;
- F10a, where the order alone moves the same function's cube family between 1 and 2^k.

The request is drafted for your approval only; nothing has been sent.

# RLT-RL-004A — Amendment 001: implementation registration

2026-12-28. Registered before the measurement run, in the same commit as the implementation it describes. The registration (`55a9c16`) and the approval record (`4058dca`, conditions AC-1 to AC-6) stay as committed. Where this amendment corrects a registered item, the original text stands in the registration and the correction is stated here with its reason.

## 1. What happened before this commit

| Activity | Scope | Use | Kept as |
|---|---|---|---|
| Development smoke tests | cells FX:X-3, FQ:Q10, FA:M8, A1:k=2M:M8, A3:M6:c:R16 | every method and O-3 returned one output hash per cell | (console only) |
| Rehearsal 001 | cells A1:k=2M:M1024, A2:M64:k10000, A2:M6:k100000, A3:M64:b:R256, A4:M64:k64:uniform:b4096 | timing under the approved limits, to size the budget | `evidence/rehearsal-001/runs.jsonl.gz`, 95 records |
| Development pass 001 | fixtures and A1:k=3 for M = 3, 4 (and the cells their prefixes match), through runner, agreement, controls and analysis | defect-finding in the pipeline | `evidence/development-001/` |

The control predictions of §5 were written before development pass 001. That pass found one disagreement, P-5, recorded in §5.1. No hypothesis criterion below was changed after that pass. Rehearsal and development records are never part of the measured evidence and never read by the analysis.

## 2. Instrument

### 2.1 Meter (`tools/meter.py`)

Every method, the published reading included, is compiled from source through one AST rewrite. Each rewritten operation is charged in three tiers at once:

| Tier | Charge for an operation on integers x, y |
|---|---|
| MODEL-UNIT | 1 |
| MODEL-LOG | ℓ(x) + ℓ(y), ℓ(x) = max(1, bit length of \|x\|) |
| MODEL-WORD | ⌈max(ℓ(x), ℓ(y)) / 64⌉ |

**Charged kinds.**
- **Arithmetic:** + − × // % << >> & \| ^ and unary minus.
- **Comparisons:** = ≠ < ≤ > ≥ on numbers.
- **Truth tests:** a number used as a condition, charged ℓ(x).
- **Exponentiation** `a ** e`: right-to-left square-and-multiply. Each multiplication is charged, plus one unit per exponent bit.
- **Rational arithmetic:** decomposed into the integer operations of CPython 3.13 `fractions` (`_add`, `_sub`, `_mul`, `_div`, `__eq__`, `_richcmp`, and the two-integer constructor), each charged as above. The meter produces every metered value itself. Its charges depend on the meter's code alone, and are the same on any interpreter.
- **gcd:** one operation charged ℓ(a) + ℓ(b). This is a registered convention: it charges gcd as a primitive, which favours the methods that use rational arithmetic (RL, RL-R, IT-F). Every gcd is also counted in `gcd_events`.
- **Initialization and copies:** sequence repetition (`[0] * M`), list concatenation, slicing and `list()`. Each element created or copied is charged one MODEL-UNIT and its own bits.
- **Fraction(n) of an integer:** no charge (a type tag with denominator 1).

**Uncharged, for every method alike:** loop control over `range`, indexing, assignment, `append`, `len`, calls, dictionary membership, and the `phase` and `freeze` markers.

**Bookkeeping rule.** Some statements assign only to the author's operation counter `ops`, or to names whose every use lies inside such statements. These run unmetered. In `heat_read` this covers `ops` and `terms`. The counter's values are recorded as AUTHOR-CHARGED (L-11) and never substituted for a tier.

**Lint (P-10).** The rewrite refuses chained comparisons and float literals, and refuses calls outside the allowed set. An integer true division raises an error instead of producing a float.

### 2.2 Storage

- **When.** `peak_live_bits` is taken by a snapshot after every top-level statement of every metered function, and before each return.
- **What is counted.**
  - The values reachable from the locals of every metered frame on the stack: ℓ per integer, ℓ(numerator) + ℓ(denominator) per rational.
  - Each occurrence of a value is counted. Each container is counted once.
  - Input vectors are excluded by identity.
- **Frozen containers.** A container passed to `freeze` is never mutated again, so its bits are computed once.
- **Granularity.** Statement level, in each function's own body. Values that live only inside a loop body are seen when the loop exits, or through the function the loop calls. IT-F and IT-N step through a function call per stage, so their per-stage peak is seen.
- **`cum_alloc_bits`:** the summed bits of every charged result.

### 2.3 MEASURED

MEASURED figures come from an uninstrumented run of the same source, in a separate process:
- process CPU and wall time per phase per request (`process_time_ns`, `perf_counter_ns`);
- process CPU from `getrusage`;
- `maxrss_kb` of the whole process, the interpreter included. A NULL job records the baseline.

### 2.4 Methods (`tools/methods.py`)

| Method | Phase labels (AC-3) | Notes |
|---|---|---|
| RL | COLD: boundary per request; INSTANTIATE: `read_heat` | construction transcribes `A_withdrawal.boundary_heat` with the counts given; the counts are stored as `Fraction(v)`, as the published boundary stores them |
| RL-R | CACHE: boundary once per vector; INSTANTIATE: `read_heat`'s steps with k supplied, position check included | caches the boundary only; `heat_read` recomputes its weights at every reading |
| CD-B | CACHE: the k + 1 binomials per distinct k; INSTANTIATE: M(k + 1) products | the registered formula, with no folding and no pairing |
| CD-MD | CACHE: Aᵏ per distinct k, dense, no zero skipping; INSTANTIATE: M² products | |
| CD-MC | CACHE: (x + x^(M−1))ᵏ in ℤ[x]/(xᴹ − 1), dense; INSTANTIATE: M² products | AC-1 |
| IT-F streaming / retaining | INSTANTIATE: k stages / CACHE: stages extended to the largest k requested so far | transcribes the archive's `stepped` |
| IT-N streaming / retaining | the same, on integer numerators over 2ᵏ | as 001D2's `Exchange` |

**Published sources.** These are loaded from `pinned/`, each byte-verified against the registered SHA-256 before every build:
- `Boundary` and `read_heat` from `A_withdrawal.py`, at the upstream pin;
- `heat_read` and `path_weights` from `exchange_core.py`, at the upstream pin.

The output of every method is the list of M Fractions per request, all sites (I = all sites in every request). Every method's MEASURED output must equal its MODEL output (P-11).

### 2.5 Statuses (AC-5)

| Level | Values |
|---|---|
| Run | OK, TIMEOUT (CPU 120 s by SIGXCPU, or wall 300 s), OOM (MemoryError under RLIMIT_AS 2 GiB), ERROR, NONCANONICAL (an output not a list of Fractions), REFUSED (M < 3 or k < 0), STOPPED (series stop, or the six-hour budget reached before the run started; the reason names which) |
| Cell | CERTIFIED, AGREEMENT_ONLY, SINGLE, DISAGREE (more than one output hash, or an O-4 failure; INSTRUMENT_DIVERGENCE names a method whose two modes differ), NO_OUTPUT |

- Mathematical disagreement is a cell verdict only. TIMEOUT, OOM and every other incomplete status are listed by status and never read as disagreement.
- Every run keeps its record.
- The series stop rule applies to oracles as well as methods.

### 2.6 Persistent representation (D-2)

D-2 is computed over the encoding the method actually holds, in the bit count of §5.4:
- ℓ + 8 per integer;
- ℓ(p) + ℓ(q) + 16 per rational;
- 8 per character of a field name.

| Method | Object encoded |
|---|---|
| RL | its boundary `{M, P, V, Q, k}` |
| RL-R | its boundaries |
| Every other method | the input record `{M, V, Q, k}`, plus `C`, its cache entries |

H-5 is judged on single-request cells. Per AC-4, every D-2 figure describes this encoding. Other encodings of a boundary exist: for example, P can be derived from M, and V can be held as integers.

## 3. Corrections to registered items, before measurement

| ID | Registered item | Correction | Reason |
|---|---|---|---|
| K-1 | A-3 shape (c): R *distinct* k ≤ 4M | k drawn uniformly from [0, 4M] *with replacement* | distinct values are infeasible for R > 4M + 1 (M = 6, R ≥ 26) |
| K-2 | A-3 shape (a): k unstated | k = M | the registration names none |
| K-3 | Q unstated on the axes | Q = 1 on every axis; Q ∈ {3, 10} in fixture cells FQ:Q3, FQ:Q10 | the registration names none |
| K-4 | O-4 "for even M, the alternating configuration negated each stage" | for even M, Σ(−1)ⁱ uᵢ is negated each stage for **every** input; uniform data stays fixed | the general statement implies the registered one, and makes O-4 apply to every output |
| K-5 | O-2 range k ≤ 20 | applied per cell when every requested k ≤ 20 | the output hash covers the whole cell |
| K-6 | N-3 "left and right exchanged … caught by asymmetric random inputs" | **predicted missed by every output check**; the original prediction stays in the registration | T = (S + S⁻¹)/2 is unchanged by the exchange: the fault is an identity of the operator, and no output can show it. Added **N-3b**, an asymmetric fault: transfer to i − 1 and i + 2 |
| K-7 | N-5 "even M with k ≥ M/2" | caught exactly when the folded weight at displacement M/2 is nonzero: even M, k ≥ M/2, and k ≡ M/2 (mod 2) | folding preserves the parity of the displacement for even M |
| K-8 | H-9 "RL-R with cached weights amortizes like CD-B" | kept as written and evaluated as written; **predicted REFUTED for RL-R** | the registered RL-R caches the boundary and supplies k, and `heat_read` recomputes its weights every reading. Added **H-9′** for the method as registered (§6) |
| K-9 | H-5 "exceeds … by the bits of P" | evaluated strictly as written; **predicted REFUTED** under the published encoding | the published boundary stores V as Fractions, adding ℓ(1) + 8 = 9 bits per site beyond P |
| K-10 | P-1 to P-9 | added P-10 (lint), P-11 (instrument self-check: MODEL output = MEASURED output for every run), P-12 (pinned copies equal the git blobs at their commits) | instrument controls |

## 4. Cells

There are 199 cells, generated by `tools/plan.py` with seed 20261228 and written to `plan/inputs.jsonl`. With 9 methods, 2 modes and oracles, that makes 3,887 jobs, listed in `plan/roster.json`. The plan is deterministic: two generations are byte-identical.

- **Fixtures** FX:X-1 to X-4, FQ:Q3, FQ:Q10, FU:M7 (uniform) and FA:M8 (alternating).
- **Axes A-1 to A-4** as registered, with K-1 to K-3.
- **Quick mode** (for replay) takes the first half of each axis's values, and all fixtures.

## 5. Controls and their predictions

### 5.1 Positive controls

| ID | Check | Required |
|---|---|---|
| P-1 | FX cells CERTIFIED, with O-1 and every method in both modes among the sources | PASS |
| P-2 | k = 0 returns V/Q, for every method, on FQ:Q3's vector with Q = 3 | PASS |
| P-3 | uniform V = (5,…,5), M = 7, fixed for k ≤ 5, for every method | PASS |
| P-4 | alternating V = (3, −3, …), M = 8, negated each stage for k ≤ 5, for every method | PASS |
| P-5 | hand recount, M = 6, V = (8,0,0,0,0,0), k = 3. IT-N streaming: INSTANTIATE 144. CD-B: CACHE 12, INSTANTIATE **186** | PASS |
| P-6 | meter: 5 + 3 charges [1, 5, 1]; ½ + ⅓ charges [6, 20, 6] and returns ⅚ | PASS |
| P-7 | every RL and RL-R reading's AUTHOR-CHARGED count equals the recount formula of the archive's E.9 | PASS |
| P-8 | floating-point spectral evaluation and classical heat solution against the exact answer: fixtures and A-1 with M ≤ 64 | REPORTED as approximation error |
| P-9 | upstream and base-branch `heat_read` agree in output and AUTHOR-CHARGED count on every RL and RL-R reading | PASS |
| P-10 | the unmutated sources rewrite with no lint finding; no method names the meter's pause | PASS |
| P-11 | no INSTRUMENT_DIVERGENCE | PASS |
| P-12 | the three pinned files equal `git show` of their commits | PASS |

**P-5, disclosed.** The hand recount was first written as CD-B INSTANTIATE 180. Development pass 001 measured 186. That recount had omitted the `k + 1` in `range(k + 1)`, evaluated once per site: 6 charges. The corrected value 186 is registered here. The first-written value is kept in `controls.py` and reported beside the result.

### 5.2 Adversarial controls

Output checks:
- **X1, X2, X3:** the fixture trajectories.
- **RND:** nine asymmetric random inputs against O-3 (M ∈ {5, 6, 8}, k ∈ {2, 7, 13}, seed 20261229).
- **O4:** invariants on every one of those outputs.

The unmutated target methods must pass every check (N-baseline).

| ID | Fault, in method | X1 | X2 | X3 | RND | O4 |
|---|---|---|---|---|---|---|
| N-1 | full count sent to each neighbour (IT-F) | caught | caught | caught | caught | caught |
| N-2 | each mean rounded down (IT-F) | missed | missed | caught | caught | caught |
| N-3 | left and right exchanged (IT-F) | missed | missed | missed | missed | missed |
| N-3b | transfer to i − 1 and i + 2 (IT-F) | caught | caught | caught | caught | caught |
| N-4 | displacements with \|d\| ≥ M dropped (CD-B) | missed | missed | missed | caught | caught |
| N-5 | displacement M/2 paired as two terms (RL, published source) | missed | caught | caught | caught | caught |
| N-6 | denominator 2ᵏ⁻¹ (IT-N) | caught | caught | caught | caught | caught |

| ID | Fault | Predicted |
|---|---|---|
| N-7 | CD-B builds its cache with the meter paused | the accounting check (a cache entry created with zero CACHE charge) catches it; the unmutated baseline shows zero |
| N-8 | the meter leaves gcd uncharged (IT-F, X-3) | the recount `kinds[gcd] = gcd_events` catches it; the output stays equal |
| N-9 | IT-N returns unreduced (p, q) pairs | NONCANONICAL |
| N-10 | the verifier, on a runs file written by the real runner (L-10): intact, one record dropped, one duplicated, one malformed line, one OK record without `out_sha256` | PASS; missing; duplicate; malformed; OK record without |
| N-11 | k = −1 and M = 2 through the runner | REFUSED, both. Upstream `heat_read(k = −1)` returns a value; base `heat_read(k = −1)` refuses; upstream `heat_read(M = 2)` returns a value |

## 6. Agreement first, then cost (AC-6)

`agree.py` runs first, after roster verification. `analyze.py` refuses unless the agreement stage is COMPLETE. It compares costs only in CERTIFIED or AGREEMENT_ONLY cells, among runs whose output is the cell's consensus. Every cost figure is in one tier. A "total" is COLD + CACHE + INSTANTIATE within that tier, with the three phases kept beside it.

| ID | Criterion |
|---|---|
| H-0 | in every cell where RL and CD-B both completed, in any mode, their output hashes are equal |
| H-1 | no cell is DISAGREE |
| H-2 | every cell with a completed oracle is CERTIFIED |
| H-3 | in every agreed cell with RL and RL-R in MODEL mode: INSTANTIATE charges equal per request in all three MODEL tiers; RL has no CACHE and RL-R no COLD; RL's COLD at each vector's first request equals RL-R's CACHE there |
| H-4 | over A-1, RL's COLD MODEL-UNIT is one exact affine function of M, and every boundary's P equals [2i + 1] |
| H-5 | on every single-request cell, D-2(RL) − D-2(IT-N streaming) equals the P component, 8 + Σ(ℓ(2i + 1) + 8), exactly. The ratio of that component to M log₂ M is reported |
| H-6 | in every R = 1 cell of A-1 and A-2 with 3 ≤ k < M: RL total MODEL-UNIT < IT-F streaming. Sub-verdict, MODEL-LOG: the same ordering, with margin_LOG < margin_UNIT, where margin = IT-F ÷ RL |
| H-7 | over A-2, M = 6: there is a k* ≤ 10⁴ such that CD-MC total MODEL-UNIT < RL at every measured k ≥ k*. MODEL-LOG is reported and not judged |
| H-8 | A-3 shape (b), for each of IT-F retaining and IT-N retaining and each M: there is an R* with R* − 1 ≤ 4M such that the iterative total MODEL-UNIT < RL at every measured R ≥ R*. All four series are required |
| H-9 | as registered (K-8), A-3 shape (a), R ≥ 2: \|RL-R − CD-B\| ≤ 10% of CD-B, and RL − CD-B within 10% of (R − 1) × CD-B's weight construction |
| H-9′ | A-3 shape (a): CD-B, CD-MD and CD-MC charge CACHE on the first request only. RL's per-request total, and RL-R's per-request INSTANTIATE, stay within 10% of their cell means (no amortization). CD-B's amortized total falls strictly as R grows |
| H-10 | A-1, k ≥ M, where IT-N streaming, RL, CD-B and CD-MD all completed: peak(IT-N) ≤ peak(RL); peak(IT-N) ≤ peak(CD-B); max(peak(RL), peak(CD-B)) < peak(CD-MD); 0.5 ≤ peak(RL)/peak(CD-B) ≤ 2 |
| H-11 | A-4, every method and series with ≥ 3 completed b: MODEL-UNIT identical across b, and MODEL-LOG affine in b with every relative residual ≤ 10%. Sub-verdicts for each, with the methods that hold listed |
| H-12 | RL's MODEL-UNIT per site at k = 3 varies by at most 10% over M ≥ 8, and every measured (M, k ≥ M) has at most ⌊M/2⌋ + 1 terms per site, counted from `path_weights` |
| H-13 | follows from H-1; the classical departures of P-8 are reported |
| H-14 | P-8's floating-point relative error ≤ 10⁻¹⁰ everywhere |

**Answer to §0.** For every agreed cell and every tier, the lowest-total method is reported with every method's total beside it, and likewise for MEASURED phase CPU. Each tier is reported on its own.

## 7. Independent replay

`accept.sh` runs from a fresh clone at a pinned commit, and stops at the first failure in these stages:
1. seal check: `SHA256SUMS` from `git ls-files`;
2. preflight: Python, gcc, GMP;
3. plan regeneration, byte-compared with `plan/`;
4. run, in quick or full mode;
5. roster verification;
6. agreement;
7. controls;
8. analysis;
9. strict comparison;
10. receipt.

Strict comparison (`compare.py`):
- **EXACT:** every deterministic field equal.
- **MACHINE_DEPENDENT:** the two statuses differ, and one side is TIMEOUT, OOM or STOPPED.
- **DIFFERENT:** everything else.
- **Fields excluded from the verdict, named before the replay:** `measured` (per-phase times), `proc_cpu_s`, `maxrss_kb`, `wall_s`, `runner_wall_s`, and the `reason` text.
- **MEASURED band:** process CPU is reported against [¼, 4] of the developer's figure, as WITHIN_BAND or OUT_OF_BAND, in its own section.

REPRODUCTION = SAME iff no record is DIFFERENT. The receipt keeps five separate sections: REPRODUCTION, ANSWER_CORRECTNESS, CONTROL_COMPLETENESS, COST_FINDINGS, AUTHOR_SPECIFICATIONS.

## 8. Unchanged

The registration, the approval record, RLT-RL-003A and every earlier folder, upstream, RLT and RLT-RV.

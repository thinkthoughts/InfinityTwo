# RLT-RL-004A — Boundary construction and direct instantiation: registration

2026-12-28. Registered before any implementation, measurement or experiment. This file, its roster (`registration.json`) and their manifest (`SHA256SUMS`, built from `git ls-files`) are the whole registration commit.

## 0. Question

Does asserting a finite boundary permit direct instantiation of an admissible reading at lower total computational and storage cost than matched alternatives?

"Total" is read literally: the boundary's construction, its persistent storage, every instantiation, peak intermediate storage and repeated use are each measured and reported apart, and then combined only within one cost tier (§5).

**Scope.** This study concerns the finite exchange on a ring of M sites, u ↦ T u with T = (S + S⁻¹)/2, as the archive defines it. The classical heat equation enters only in the separate correspondence lane of §4.3. The study rests on RLT-RL-001A through RLT-RL-003A and on the archive; it has no dependency on Paper III, and it makes no claim about P versus NP or Navier–Stokes regularity. Every conclusion is bounded by the registered ranges of §6; no asymptotic statement is inferred from measurements.

## 1. Pins and preservation

| Item | Identity |
|---|---|
| Base of this branch | `cc0fdd2c8ae5e543f1db9ecf41d20b37396d1e94` (RLT-RL-003A scoped acceptance addendum) |
| RLT-RL-003A frozen candidate | `8a02d03d1263282fca0ff7a45af7e63d76fcbbb6` |
| RLT-RL-003A acceptance procedure (Correction 006 results) | `1ba4ca7ba746150ab390417fb77a0183fee1f4e0` |
| Upstream archive (theorem46/InfinityTwo), as pinned in 001A | `b79c4275c2fe1aa81ced189aba3a7786e02d363b` |
| Published reading, `Scripts/exchange_core.py` at the upstream pin | SHA-256 `2dd8be5984e1e8e48d2b849f277979e26ecc09202f31f4846f9c063cc03fbadb` |
| The same file at the base, after 001A correction `f9058d6` (refuses k < 0) | SHA-256 `e4cf0f2722904e12b7d1c48e5220462544bf497bf7acb219a8da7be4a8f992b2` |
| thinkthoughts/rlt main, read only | `6514e29a59e2805b7feded176763318afe05b1d5` |
| thinkthoughts/rlt-rv main, read only | `8f463cfb180599a73777a16921a3428f5dd250fd` |

**Preserved unchanged:** RLT-RL-003A's independently accepted scope (ACCEPTED_SCOPED, with strict DIFFERENT and NOT_SAME standing), every earlier folder, manifest, receipt, failed attempt and negative finding, the archive's `Scripts/` and `Experiment Logs/`, upstream, RLT and RLT-RV. All work of this study goes into `RLT-RL-004A/`.

**Published method.** The measured RL reading is the upstream-pinned `exchange_core.py`, loaded from a byte-verified copy. The base-branch file differs only by the k < 0 refusal; control P-9 (§7) checks that the two agree in output and charge on every registered input.

**Author attribution.** David Swanagon's framework is described here in paraphrase. His private correspondence is neither quoted nor relied on.

## 2. The starting example and its formalized correspondence

The study begins where 001D and 001D2 ended.

| Fixture | Source | Content |
|---|---|---|
| X-1 | 001D `six_site_example`, `six_enumerated` | the six-site alternating example, values in {0, 1, 2}, with the proved two-way `simulation` link |
| X-2 | 001D2 `finite_eight` | (8,0,0,0,0,0) through stages 1–3: (0,4,0,0,0,4), (4,0,2,0,2,0), (0,3,0,2,0,3) |
| X-3 | 001D2 `finite_one` | (1,0,0,0,0,0) through stages 1–3: (0,½,0,0,0,½), (½,0,¼,0,¼,0), (0,⅜,0,¼,0,⅜) |
| X-4 | archive J.5 | V = (8,0,0,0,0,0), k = 3: eight paths, the stated path counts and reading |

These fixtures fix the expected answers before any method runs. Their Lean proofs (`exchange_exact`, `reduces_exact`, `simulation`) already establish that the finite tables are one stage of `RL.step` on encoded configurations. That correspondence holds in the larger theory, as 001D and 001D2 report, and this study reuses it unchanged.

## 3. Methods

All methods take the same input and return the same mathematical object.

**Input.** A ring size M ≥ 3, integer counts V ∈ ℤᴹ, a resolution Q ≥ 1, and a request: a list of (stage k ≥ 0, site set I) pairs.

**Output.** For each request, the exact rationals u_i(k) = (Tᵏ V)_i / Q for i ∈ I, each as a reduced fraction with positive denominator, serialized canonically (§5.4). Equality of outputs means byte equality of that serialization.

| ID | Method | Category (§3.1) | Definition |
|---|---|---|---|
| RL | Published Relational Lysis boundary and reading | deterministic derivation | `Boundary(M, P = [2i+1], V, Q, k)` as `A_withdrawal.boundary_heat` assembles it from given V, then `exchange_core.heat_read(V, k)`; one boundary per requested k, as the archive asserts k with the boundary |
| RL-R | The same reading with the boundary held fixed and k supplied per request | deterministic derivation | a sensitivity variant: it separates "k asserted with the boundary" from "k supplied at reading" |
| CD-B | Classical direct evaluation by binomial expression | deterministic derivation | u_i(k) = 2⁻ᵏ Σⱼ C(k, j) V_{(i + 2j − k) mod M}, written independently of `exchange_core` |
| CD-MD | Classical direct evaluation by dense matrix exponentiation | deterministic derivation | Aᵏ V / 2ᵏ with A = S + S⁻¹ as an integer M × M matrix, by binary exponentiation |
| CD-MC | Classical direct evaluation by circulant exponentiation | deterministic derivation | the same power computed as a polynomial in ℤ[x]/(xᴹ − 1), binary exponentiation |
| IT-F | Classical iterative evaluation, rational | iteration | u ← T u, k times, in exact `Fraction` arithmetic, as the archive's own `stepped` |
| IT-N | Classical iterative evaluation, shared denominator | iteration | numerators n ← S n + S⁻¹ n with the denominator doubled, as 001D2's `Exchange`; normalized once at the end |

IT-F and IT-N each run in two storage modes: **streaming** (only the current stage held) and **retaining** (every stage up to the largest requested k held). The mode is part of the method's identity in every record.

**Method identity, registered as hypothesis H-0 (§4).** By reading `exchange_core.py`: `heat_read` computes binomial path counts C(k, j), folds them modulo M, pairs mirrored displacements, and forms weighted sums. That is the binomial direct evaluation with folding and symmetry pairing. RL and CD-B are therefore expected to be the same family of algorithm. The study measures how folding, pairing and boundary assembly change cost; it treats any RL-versus-CD-B difference as a difference of those three features, never as a difference of principle, unless H-0 is refuted.

### 3.1 Four kinds of computation, kept distinct

| Kind | Operational definition | Where it appears | How it is counted |
|---|---|---|---|
| Deterministic derivation | an output formed by a fixed sequence of operations that depends only on (M, k, request), with no state carried from stage to stage | RL, RL-R, CD-B, CD-MD, CD-MC | operation charges in each MODEL tier |
| Iteration | an output formed by applying the same transition k times, each stage computed from the last | IT-F, IT-N | operation charges, plus the stage count as a separate field |
| Branching search | exploration of alternatives where the number of alternatives examined depends on the data or on k | none of the compared methods; path enumeration (oracle O-2) explores 2ᵏ paths | alternatives examined, reported as a separate count and never merged into operation charges |
| Intermediate-state storage | values held between operations that the output does not contain | every method: weights, matrix powers, retained stages, the boundary object | peak live bits and cumulative allocated bits, separately |

These four are never added together or substituted for one another. A method that stores precomputed weights is charged for their construction and their storage; a cached value is never treated as free.

## 4. Hypotheses

Each hypothesis states its prediction before measurement. A refuted prediction is recorded and kept, with its original wording.

### 4.1 Correctness and identity

| ID | Hypothesis | Prediction |
|---|---|---|
| H-0 | RL equals CD-B with mod-M folding and mirrored pairing; on every input they return the same output | holds; checked by output equality and by a written code correspondence |
| H-1 | all seven methods (both storage modes) return byte-identical canonical outputs on every registered input | holds |
| H-2 | every output agrees with oracles O-1 to O-4 where those oracles apply | holds |
| H-3 | RL and RL-R return the same outputs; their costs differ only by repeated boundary assembly | holds |

### 4.2 Cost

All cost predictions are stated per tier and only within the measured ranges of §6.

| ID | Hypothesis | Prediction |
|---|---|---|
| H-4 | **Boundary construction.** From given integer V, assembling RL's boundary costs Θ(M) MODEL-UNIT, adds the derivable positions P, and carries no information beyond (M, V, Q, k) | holds; the boundary is a re-encoding of the input, as RLT-RL-003A found for 3SAT |
| H-5 | **Persistent size.** RL's boundary in bits exceeds the classical input (M, V, Q, k) by the bits of P, about Σ log₂(2i + 1) ≈ M log₂ M | holds, in both directions of the comparison |
| H-6 | **One reading, k < M, all sites.** RL charges fewer MODEL-UNIT operations per site than IT-F, and fewer for k ≥ 3, reproducing the archive's E.9 | holds in MODEL-UNIT; under MODEL-LOG the ordering is predicted to hold with a smaller margin, since both methods carry operands of about k + b bits |
| H-7 | **Large k, fixed M (counterexample to a universal advantage).** `path_weights` iterates j up to ⌊k/2⌋ whatever M is, so RL's charge grows linearly in k in MODEL-UNIT, while CD-MC grows as M² log₂ k | refutes any claim that RL never costs more than the matched alternatives: for M = 6, CD-MC charges fewer MODEL-UNIT operations than RL from some k* ≤ 10⁴. Under MODEL-LOG the ordering is left open, since the final squarings of CD-MC carry operands of about k bits |
| H-8 | **Every stage 0…K requested.** IT-F and IT-N in retaining mode produce all K + 1 readings for Θ(MK) MODEL-UNIT; RL rebuilds weights for each k, Θ(K²) in total | the iterative methods charge less from some K ≤ 4M |
| H-9 | **Many readings at one k** (R vectors V sharing M and k). CD-B, CD-MD and CD-MC amortize their weights or matrix power across the R readings; RL as published recomputes weights per reading; RL-R with cached weights amortizes like CD-B | amortized RL-R and CD-B coincide in charge within the cost of pairing; published RL exceeds them by (R − 1) weight constructions |
| H-10 | **Peak storage.** IT-N streaming holds O(M (k + b)) bits; RL and CD-B hold the weights, O(M k) bits; CD-MD holds O(M² k) bits | the ordering IT-N streaming ≤ RL ≈ CD-B < CD-MD holds for k ≥ M |
| H-11 | **Magnitude.** At fixed (M, k), MODEL-UNIT charges are independent of the bit length b of V, and MODEL-LOG charges grow linearly in b | holds; slopes reported with the range they were fitted on, as in 003A H-14 |
| H-12 | **Number of sites.** At fixed k < M, RL's MODEL-UNIT charge per site is independent of M; at k ≥ M, folding and pairing cap the terms per site at ⌊M/2⌋ + 1 | holds |

### 4.3 Correspondence with the classical heat equation (separate lane)

This lane compares the finite answer with the classical solution exp(−n²κt) per Fourier mode, with h²/(2κ) per stage. It is reported apart from the method comparison.

| ID | Hypothesis | Prediction |
|---|---|---|
| H-13 | every finite method has the same departure from the classical solution, because they return the same exact output | holds; the departure is a property of the finite exchange, already established by 001A (`no_stage_matches`, `mode_convergence`) and unchanged here |
| H-14 | a floating-point spectral evaluation (control P-8) approximates the finite answer with error near double-precision rounding, and its error is reported as approximation error, never as exact agreement | holds |

## 5. Measurements

### 5.1 Six dimensions, each recorded separately

| Dimension | Field | Definition |
|---|---|---|
| D-1 Boundary construction | `construct` | everything done before the first instantiation: boundary assembly for RL; weight or matrix-power precomputation when a method caches it; nothing for methods that cache nothing |
| D-2 Persistent representation | `persist_bits` | the bits of what is kept between instantiations, by the canonical serialization of §5.4: the boundary for RL, the cached weights or matrix for cached variants, (M, V, Q, k) for the rest |
| D-3 Each instantiation | `instantiate[r]` | the charge of the r-th requested reading, alone |
| D-4 Peak intermediate storage | `peak_live_bits`, `cum_alloc_bits` | the largest simultaneous total of live intermediate bits, and the total allocated, kept apart as in 003A Amendment 001 §5 |
| D-5 Agreement | `agreement` | EXACT, or the approximation error with its norm, for every output against every applicable oracle |
| D-6 Amortized cost | `amortized(R)` | (D-1 + Σ D-3) / R, per tier, for each registered R |

### 5.2 Tiers, never summed

| Tier | Definition (003A Amendment 001 §3) |
|---|---|
| MODEL-UNIT | one per source-level operation of a registered kind |
| MODEL-LOG | Cook–Reckhow: an operation on x, y charged ℓ(x) + ℓ(y), ℓ(x) = max(1, ⌈log₂(\|x\| + 1)⌉) |
| MODEL-WORD | an operation on b-bit operands charged ⌈b/64⌉ |
| MEASURED | process and phase CPU, wall time, peak resident memory, on one named machine, interpreter and build |

A figure carries its tier in its field name. Tiers are never added, converted, or compared across one another. MEASURED figures describe one machine; MODEL figures describe the abstract machine.

### 5.3 Charging rules, carried from Corrections 001–006

| Lesson | Source | Rule here |
|---|---|---|
| L-1 | Correction 001 | the receipt has separate sections: REPRODUCTION, ANSWER_CORRECTNESS, CONTROL_COMPLETENESS, COST_FINDINGS, AUTHOR_SPECIFICATIONS; one overall line never stands for all of them |
| L-2 | Correction 002 | `SHA256SUMS` is built from `git ls-files` only; every seal check runs from a fresh clone; every Python process runs with `-I -B`, so no bytecode cache enters a checkout |
| L-3 | Correction 003 | an instrument correction repeats every record produced by the corrected function, in every mode that calls it; its scope is stated by function, never by run family |
| L-4 | Correction 004, B-01 | every method returns the same canonical output; no method may choose a cheaper representation of the answer |
| L-5 | Correction 004, B-02 | the consumer (serialization, hashing) is charged identically for every method, or excluded identically, and the record says which |
| L-6 | Correction 004, B-03 | every ordinary integer and rational operation is charged, through the instrumented integer type, in every method; `Fraction` arithmetic is charged through its numerator and denominator operations, normalization (gcd) included |
| L-7 | Correction 004, B-04 | initialization (zeroed arrays, identity matrices, the boundary object) is charged in the MODEL tiers |
| L-8 | Correction 004, B-05 | optional storage built during construction is charged to construction and counted in persistent size, or kept out of both |
| L-9 | Correction 005 | verification uses a registered roster: a missing file, a missing record, a duplicate, a malformed line or an absent field fails closed with a named reason |
| L-10 | Correction 006 | every fixture for every checker is produced by the real writer, never written by hand |
| L-11 | 003A | the archive's own `ops` counts are recorded as AUTHOR-CHARGED, a fifth label beside the four tiers, and compared with the instrumented MODEL-UNIT count; they are never substituted for it |

### 5.4 Canonical serialization

Each rational is written as `p/q` with gcd(p, q) = 1 and q > 0, sites in order, records as sorted-key JSON lines. Bit sizes in D-2 are the lengths of this serialization's integers by ℓ, plus 8 bits per separator; the record also gives the raw byte length.

## 6. Scaling, each axis varied with the others held

| Axis | Values | Held at |
|---|---|---|
| A-1 Sites M | 3, 4, 5, 6, 7, 8, 12, 16, 32, 64, 128, 256, 512, 1024 | k ∈ {3, M − 1, M, 2M}, R = 1, b = 4 |
| A-2 Stages k | 0, 1, 2, 3, 5, 8, …, Fibonacci-spaced to 10⁴; then 10⁵ for M = 6 only | M ∈ {6, 64}, R = 1, b = 4 |
| A-3 Requested readings R | 1, 2, 4, 16, 64, 256, in three request shapes: (a) one k, R vectors; (b) stages 0…R − 1, one vector; (c) R distinct random k ≤ 4M | M ∈ {6, 64}, b = 4 |
| A-4 Magnitude and bit length b | b = 1, 4, 16, 64, 256, 1024, 4096, with V drawn uniformly from [−2ᵇ⁻¹, 2ᵇ⁻¹) and with V = 2ᵇ − 1 at one site | M ∈ {6, 64}, k ∈ {3, 64}, R = 1 |

Inputs are generated by a seeded generator (`random.Random(20261228)`), written to `inputs.jsonl` before any method runs, and sealed with the roster. Every series runs in increasing size and stops a method after its first TIMEOUT or OOM, as in 003A Amendment 002; the stop is recorded as a stop, never as a value.

## 7. Oracles and controls

### 7.1 Independent oracles

| ID | Oracle | Range | Independence |
|---|---|---|---|
| O-1 | the Lean-proved trajectories X-1 to X-3, read from the 001D and 001D2 sources as literal tables | M = 6, k ≤ 3 | checked by Lean's kernel, shares no code with any method |
| O-2 | exhaustive path enumeration: every one of the 2ᵏ left/right sequences, each ending site credited 2⁻ᵏ V | k ≤ 20 | branching search, written separately; counted as branching, never as a method |
| O-3 | an integer-only C program stepping 2ᵏ-scaled numerators with GMP | every registered input within limits | separate language and arithmetic library |
| O-4 | invariants: total count conserved; values within [min V, max V]; the uniform configuration fixed; for even M, the alternating configuration negated each stage | every output | property checks, independent of every formula |

An output agreed only by methods (outside O-1 to O-3 ranges) is reported as AGREEMENT-ONLY, never as CERTIFIED.

### 7.2 Positive controls

| ID | Control | Required |
|---|---|---|
| P-1 | every method reproduces X-2, X-3 and X-4 exactly | EXACT |
| P-2 | k = 0 returns V/Q for every method | EXACT |
| P-3 | uniform V is fixed at every k | EXACT |
| P-4 | for even M, alternating V is negated at each stage | EXACT |
| P-5 | MODEL-UNIT charges of a hand-counted case (M = 6, k = 3) equal a written recount | equal |
| P-6 | the instrumented integer type charges a known sequence of operations exactly | equal |
| P-7 | AUTHOR-CHARGED `ops` from `heat_read` matches the archive's recount formula of E.9 | equal |
| P-8 | the floating-point spectral evaluation of H-14 is run, and its error is reported as approximation error | error reported, never EXACT |
| P-9 | the upstream-pinned and the base-branch `exchange_core.py` agree in output and AUTHOR-CHARGED ops on every registered input | equal |

### 7.3 Adversarial controls

Each fault is injected into one method or one instrument, and each check is predicted in advance to catch or miss it.

| ID | Fault | Predicted to be caught by |
|---|---|---|
| N-1 | averaging takes the sum and keeps the denominator | O-1, O-3, O-4 |
| N-2 | each mean rounded down | O-3 and X-3; missed by X-2, whose means are whole (001D2 N-7) |
| N-3 | left and right exchanged | asymmetric random inputs; missed by X-2 and X-3, which are symmetric (001D2 N-11) |
| N-4 | folding uses (2j − k) without reduction mod M | k ≥ M inputs; missed by every k < M input |
| N-5 | mirrored pairing double-counts d = M/2 for even M | even M with k ≥ M/2 |
| N-6 | denominator 2ᵏ taken as 2ᵏ⁻¹ | O-1 to O-4 (the total changes) |
| N-7 | a method caches weights across readings without charging construction | the accounting check of L-8: D-1 nonzero required wherever a cache is present |
| N-8 | `Fraction` gcd normalization left uncharged | the instrumented recount of L-6 |
| N-9 | a method returns the output in a cheaper representation (unreduced fractions) | the canonical serializer of §5.4 |
| N-10 | the roster drops one record, or duplicates one | the verifier of L-9 |
| N-11 | an input outside a method's domain (k < 0, M < 3) | a refusal with a named reason; the upstream file is predicted to return a value for k < 0, the 001A-corrected one to refuse |

## 8. Resource limits

| Limit | Value |
|---|---|
| Per run | 120 s CPU, 2 GiB address space; TIMEOUT and OOM recorded as outcomes |
| Whole developer run | at most 6 hours wall on the two-core workspace |
| Disk for evidence | at most 2 GB, compressed per file, in keeping with the RLT-OPS-001 storage reserve |
| Independent replay | a quick mode (axes at their first half) of at most 30 minutes, and the full mode, each from a fresh clone at a pinned commit |
| O-2 | k ≤ 20 only |

No run uses the network, and no run writes outside `RLT-RL-004A/work/`.

## 9. Acceptance criteria

The candidate is ready for independent acceptance when all of these hold, each reported in its own section:

1. **Answer correctness.** Every output is byte-identical across methods (H-1), and every output in O-1 to O-3 range agrees with the oracles; zero failures. Outputs beyond oracle range are AGREEMENT-ONLY.
2. **Controls.** P-1 to P-9 pass, and every N-control behaves as predicted, a predicted miss included. A control that behaves otherwise is recorded as a finding.
3. **Hypotheses.** Each of H-0 to H-14 is CONFIRMED, REFUTED, or NOT_MEASURED with a reason. Refuted predictions are kept with their original wording.
4. **Tiers.** Every figure carries exactly one tier label; no figure is a sum across tiers.
5. **Rosters and seals.** Every registered record is present once; the manifest is built from `git ls-files`; a fresh-clone seal check passes.
6. **Reproduction.** The independent replay is compared record by record under a strict comparator registered with the implementation; MEASURED figures are compared by tolerance bands registered then, and machine-dependent fields are named before the replay.

The answer to §0 is reported per axis and per tier: for each registered (M, k, R, b) cell, which method has the lowest total in that tier, with the totals beside it. A summary sentence states only what those cells show.

## 10. What David's forthcoming boundary construction would need for evaluation

To place his construction in this study as a fourth method, under the same rules, the study would need:

| ID | Item | Why |
|---|---|---|
| B-1 | the boundary as a data object: every field, its type and range, and which fields are derived from others | D-2 persistent size and H-4/H-5 depend on it |
| B-2 | the construction as an algorithm from stated inputs, with a pinned reference implementation | D-1 must be measured, never assumed |
| B-3 | whether the stage k is part of the boundary or supplied at reading, and whether one boundary serves many k, many sites or many inputs | separates RL from RL-R and fixes the amortization of D-6 |
| B-4 | the admissible readings the boundary supports, with their correctness statements | the outputs to compare under §3 |
| B-5 | the cost model he applies: what counts as one operation, and how integers of growing length are charged | maps his figures onto AUTHOR-CHARGED and lets them be compared with MODEL-UNIT and MODEL-LOG |
| B-6 | any precomputation or stored table the construction relies on, with its size | L-8: stored values are charged |
| B-7 | worked examples with expected outputs, the six-site examples X-2 and X-3 included | oracle fixtures |
| B-8 | the claimed cost relationship, with its conditions and range | becomes a registered hypothesis, tested within that range |
| B-9 | whether the construction concerns the finite exchange, the classical PDE, or both | assigns it to §4.2 or §4.3 |
| B-10 | its relation to the open specifications S-1 to S-8 and D-1, D-2, D-4 | keeps the open items of 003A linked |

Until those items exist, his construction is NOT_REGISTERED here, and nothing in this study is presented as an evaluation of it. Requests to him wait for the acceptor's authorization.

## 11. Stop

This registration ends at approval. Implementation, inputs, measurement and evidence come only after the acceptor approves this file, and any change to it before measurement is an amendment registered first.

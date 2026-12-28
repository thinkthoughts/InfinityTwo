# RLT-RL-004B — Boundary optimization and minimal representation: registration

2026-12-28. Registered before any implementation, measurement or experiment. This file, its experiment roster (`registration.json`) and their manifest (`SHA256SUMS`, built from `git ls-files`) are the whole registration commit. Work stops here until the acceptor approves.

## 0. Question

Relative to an explicit input domain and a required output, which parts of a finite boundary are needed, how small can a sufficient representation be under stated encoding conventions, and how do size, construction cost and evaluation cost relate when every phase is charged?

Three quantities are kept apart throughout: **representation size** (bits under a named convention), **instantiation cost** (the charge of one reading from a stored representation), and **total cost** (every phase of §5 within one tier). A representation that is smallest in one of these is reported as smallest in that one only. The study treats "minimal representation" and "minimum computational cost" as two separate questions with separate answers.

**Origin.** David Swanagon has named boundary optimization and minimal representation as the next research question for Relational Lysis, including derivation without cycles that begins from a first act of distinction. This is a paraphrase. The archive gives this idea no formal statement, so §9 registers the study's own operational versions for testing and lists, as open author items, what his own formulation would need (§11). The study evaluates its own operational versions; it presents none of them as his.

**Scope.** The finite exchange on a ring of M sites, u ↦ T u with T = (S + S⁻¹)/2, as in RLT-RL-004A, plus the five sibling boundaries published in the same archive file for the transfer question (§10). Every result is bounded by the registered domains and ranges of §6 and is a finite result. Paper III is outside the dependency chain. The study draws no general complexity conclusion and no continuum conclusion; it makes no claim about P versus NP or Navier–Stokes regularity.

## 1. Pins and preservation

| Item | Identity |
|---|---|
| Base of this branch (published 004A acceptance) | `154b03662948aa7af94952a0f4930b409d94a7a8` |
| 004A acceptance record | `600ca99ccaea4157d729388c086fb7788a5f0343`, `RLT-RL-004A-ACCEPTANCE-ADDENDUM/ACCEPTANCE.md` SHA-256 `8f98a38395d27f2a815017953ea3932eb9411f8bf7976794d3a54ae82096b7b9` |
| 004A acceptance archive | SHA-256 `f5f7ec5f6817bbe7280edf249afc21a327211ea72f654820cac47a844d96a3a8`; receipt TSV `0ff46dd39c4afd7beae02fb9b1a988ed01ac62e24f8ab300ee8f85e1ddb4139c` |
| 004A frozen candidate | `6bb6878dcc60962349ab2d1ff564fb0a0687b9b4`; `RLT-RL-004A/SHA256SUMS` `b6f447eb500141cc33e0218717a8741a51159873a9adb7ab9bbdfca1df4ff915` |
| 004A acceptance hardening | `65094abe00a4295dbe2618b9420c870300585a32`; `RLT-RL-004A-ACCEPT/SHA256SUMS` `fb3809a2d524e2764c40a323bf0d81f51774d6f2cdb4085df12e05e2bbdb3567` |
| 004A methods, reused as decoders | `RLT-RL-004A/tools/methods.py` SHA-256 `95678529454a10dfdb8dbbe86e14ed10a87e1b1a9c57e493d86c460eaaa0d880` |
| Upstream archive (theorem46/InfinityTwo) | `b79c4275c2fe1aa81ced189aba3a7786e02d363b` |
| `Scripts/A_withdrawal.py` (upstream = base) | `ab2820bbc0b951c88d99017191e30e69d4433125f5e3a0594dbd02c6114301d2` |
| `Scripts/exchange_core.py` upstream / base | `2dd8be59…3fbadb` / `e4cf0f27…a992b2` (as 004A §1) |
| `Scripts/wave_core.py` upstream / base | `6366b32e2e4ce143556f6233f87f2e144431ada5901cef71e7ff23782c326ef5` / `0e002ccbc84ad21759dd40a39ceb46ae20089e4a31357265bb1ae1288e09af25` |
| `Scripts/elliptic_core.py` (upstream = base) | `f6dfa2f62f24e696b5cdce3489410d871aac820418ba4ac3b0b29b254d9c18ff` |
| Lean toolchain, if proofs are kernel-checked | as RLT-RL-001A: `leanprover/lean4:v4.37.0-rc1`, project pins as in `RLT-RL-001A/lean/` |

**Preserved unchanged:** every sealed folder, manifest, receipt, archive, failed attempt and negative finding of RLT-RL-001A through RLT-RL-004A, including 004A's accepted scope and its four refutations (H-5, H-9, H-10, H-11); the archive's `Scripts/` and `Experiment Logs/`; upstream, RLT and RLT-RV. All work of this study goes into `RLT-RL-004B/`. Baseline material is read from pinned commits by byte-verified copy. Re-execution of 004A tools happens inside `RLT-RL-004B/work/` and leaves 004A's files untouched; control P-1 (§8) checks this with a fresh-clone seal verification of every earlier manifest.

**Author attribution.** David Swanagon's framework is described in paraphrase. His correspondence is neither quoted nor relied on.

## 2. Evidence classes

Every finding carries exactly one class. Classes are reported apart and never combined into one verdict.

| Class | Label | Meaning | What it can establish |
|---|---|---|---|
| Mathematical proof | `PROOF` | a written proof, with its premises listed | a statement for every M, k, V in its stated range |
|  | `PROOF-KERNEL` | the same statement checked by Lean's kernel, with `#print axioms` reported | as above, with the axioms named |
| Certified finite experiment | `CERTIFIED-FINITE` | an exact result on a finite registered set, every case enumerated or every output confirmed by an independent oracle | that set, and only that set |
| Empirical measurement | `INSTRUMENTED` | exact MODEL-tier charges of the registered instrument on registered runs (004A §5.2) | the instrument's count on those runs |
|  | `MEASURED` | CPU time, wall time, memory on one named machine | that machine on those runs |

A statement proved for all M is reported as `PROOF`; the same statement checked on M ≤ 128 is reported as `CERTIFIED-FINITE` with its range. An `INSTRUMENTED` charge is exact for the instrument and says nothing beyond the registered conventions (004A §5.3, gcd as a primitive, statement-granular storage). A proof attempt that is incomplete is reported as `PROOF_OPEN`; it is never read as evidence against the statement.

## 3. Definitions

### 3.1 Domains and required outputs

A **task** is a pair (𝒟, 𝒪): an input domain 𝒟, a finite or parametrized set of instances, and a required output map 𝒪 sending each instance to the canonical serialization of 004A §5.4. Output equality is byte equality of that serialization.

| ID | Domain 𝒟 | Instance | Required output 𝒪 |
|---|---|---|---|
| T-1 | one reading: M, k, Q = 1, I = all sites fixed by the domain; V ∈ B(M, b) | V | u(k) on every site |
| T-2 | one vector, many stages: M fixed; V ∈ B(M, b); requests k ∈ {0, …, K} | (V, k) | u(k) on every site |
| T-3 | many vectors, one stage: M, k fixed; R vectors V⁽¹⁾ … V⁽ᴿ⁾ ∈ B(M, b) | each V⁽ʳ⁾ | u⁽ʳ⁾(k) |
| T-4 | variable resolution: M, k fixed; (V, Q), Q ∈ {1, …, Q_max} | (V, Q) | u(k) = Tᵏ V / Q |
| T-5 | site subsets: M, k fixed; V ∈ B(M, b); requests I ⊆ {0, …, M − 1} | (V, I) | u_i(k), i ∈ I |
| T-6 | the X-1 domain of 001D: M = 6, V ∈ {0, 1, 2}⁶, k ∈ {0, 1, 2, 3} | (V, k) | u(k) |

B(M, b) = [−2ᵇ⁻¹, 2ᵇ⁻¹)ᴹ ∩ ℤᴹ for b ≥ 1, and the registered small boxes {0, …, c}ᴹ for exhaustive work (§6.2). Every domain lists which parameters it fixes; a parameter fixed by the domain is part of the task, never part of the instance.

### 3.2 Sufficiency

A representation scheme for (𝒟, 𝒪) is a pair (enc, dec) with dec(enc(x)) = 𝒪(x) for every x ∈ 𝒟. It is **sufficient** for the task when that equation holds on all of 𝒟. Sufficiency is established only by `PROOF` over 𝒟 or by `CERTIFIED-FINITE` exhaustion of a finite 𝒟; a sampled check supports AGREEMENT-ONLY and never establishes sufficiency.

Two instances are **output-equivalent** when 𝒪(x) = 𝒪(y). A scheme is sufficient exactly when enc separates every pair of instances that are not output-equivalent; dec then exists. This is the criterion every classification of §3.3 uses.

### 3.3 Classification of boundary components

Each component c of a boundary (a field of the published `Boundary` object, or a part of one, such as the kernel component of V) receives one class relative to a task, with its evidence.

| Class | Sub-label | Definition | Evidence required |
|---|---|---|---|
| Redundant | UNREAD | the registered reading never consumes c | the `Boundary.used` record of the published object, on every run |
|  | CHECK-ONLY | c is consumed only by a consistency test whose passing leaves the output unchanged | code reading plus a run with c replaced by any value passing the test |
|  | DOMAIN-FIXED | c takes one value on all of 𝒟 | the domain definition |
| Derivable | — | c = g(other retained components) for a registered rule g, on all of 𝒟 | `PROOF` of the rule, or `CERTIFIED-FINITE` on finite 𝒟; the rule's MODEL charge is recorded as reconstruction cost |
| Indispensable | — | dropping c leaves a scheme that is insufficient | a **witness pair**: two instances, not output-equivalent, identical in every retained component |
| Reducible | — | c is indispensable, and a proper function h(c) of it, together with the rest, is sufficient | the sufficiency of the reduced scheme, plus a witness pair showing c itself carries information beyond the output |

Classes are relative to the task. One component can be DOMAIN-FIXED for T-1 and indispensable for T-2; both results are reported, each with its task.

### 3.4 Encoding conventions

Size is meaningful only under a convention. Each figure names exactly one.

| ID | Convention | Bits of an instance |
|---|---|---|
| E-PUB | 004A §5.4 as applied to the published boundary | ℓ of every integer plus 8 bits per separator; Fractions as numerator and denominator |
| E-FIX | fixed width given the domain | the domain's parameters are free; each value costs exactly ⌈log₂ (range size)⌉ bits |
| E-SD | self-delimiting | each integer as a sign bit plus its Elias-δ code; lists carry their length |
| E-RANK | enumerative | ⌈log₂ N⌉ bits for an index into the N output-equivalence classes of a finite 𝒟, the decoder holding the class table or an unranking rule |

E-RANK is the smallest fixed-length scheme possible (§4, H-8) and is registered to show the gap between minimal size and cost: its decoder's preprocessing and storage are charged in full (§5).

### 3.5 Derivation graphs

The study's operational notion for objective 7, registered for testing.

A **derivation graph** for a representation is a finite directed graph whose nodes are values and whose edges point from each node to the nodes it is computed from, each non-root node labeled with a registered deterministic rule. Its **roots** are the nodes with no inputs: the instance's components and the domain's fixed parameters. The graph is **acyclic** when it has no directed cycle; it is **rooted in one distinction** when it has exactly one root apart from the instance's data, a single registered starting node from which every structural parameter (M, P, k, Q) is derived. The study builds such graphs from the code of each method by a registered extractor; the graph is a description of the computation, and its cost is the MODEL charge of the computation it describes.

The acyclicity checker is registered to be capable of failing: it rejects every graph containing a cycle (control N-4). This contrasts with the primitive's Appendix O check O.1, which 001E (EH-1) and 002 (A-6) found passes by construction.

## 4. Hypotheses

Each hypothesis states its evidence class, its prediction and the result that refutes it, all before measurement. A refuted prediction is kept with its original wording. The roster carries the same fields.

### 4.1 Sufficiency and classification (objectives 1, 2)

| ID | Class | Hypothesis | Prediction | Refuted if |
|---|---|---|---|---|
| H-1 | PROOF; CERTIFIED-FINITE for the `used` records | In the heat boundary {M, P, V, Q, k}, P = [2i + 1] is derivable from M, and the reading consumes P only in the length test | P is DERIVABLE and CHECK-ONLY for T-1 to T-6 | a run where replacing P by another list of length M changes the output, or a P not equal to [2i + 1] in a published boundary |
| H-2 | PROOF | On boundaries built by the registered constructor, M = len(V): M is derivable under E-PUB and E-SD, and DOMAIN-FIXED under E-FIX | holds. The published reading takes V[:M], so it consumes M as a value and accepts a longer V by truncation; that behaviour is probed by N-12 | the constructor yields len(V) ≠ M |
| H-3 | PROOF | The output depends on (V, Q) only through V/Q. Q is DOMAIN-FIXED for T-1, T-2, T-3, T-5 and indispensable for T-4 (witness V = e₀, Q ∈ {1, 2}), and under T-4 the pair (V, Q) is reducible to (V/g, Q/g), g = gcd(V₀, …, V_{M−1}, Q) | holds | two instances with equal V/Q and different outputs, or a failure of the reduced scheme on an exhaustive domain |
| H-4 | PROOF | k is DOMAIN-FIXED for T-1, T-3, T-4, T-5 and indispensable for T-2 and T-6, with witness V = e₀, k ∈ {0, 1} | holds | the witness pair is output-equivalent |
| H-5 | PROOF, with CERTIFIED-FINITE rank checks for M ≤ 128 | For k ≥ 1, ker Tᵏ = ker T, which is {0} when 4 ∤ M and is spanned by (1, 0, −1, 0, …) and (0, 1, 0, −1, …) when 4 \| M. Hence for T-1 with k ≥ 1, V is indispensable when 4 ∤ M and reducible when 4 \| M, to its class in ℤᴹ / (ker T ∩ ℤᴹ), a free group of rank M − 2. For k = 0, V is indispensable for every M | holds | an exact rank computation contradicting the stated kernel for some M ≤ 128, or a failure of the quotient scheme on an exhaustive domain |
| H-6 | PROOF | For T-5 the requested values themselves are a sufficient representation of size \|I\| values, and for a single fixed request no scheme needs more than that | holds; this is the answer table R-ANS of §7, registered to show that size can be moved into construction | — (a definitional consequence; reported as such) |

### 4.2 Size bounds (objective 3)

| ID | Class | Hypothesis | Prediction | Refuted if |
|---|---|---|---|---|
| H-7 | PROOF | Let N = \|𝒪(𝒟)\|, the number of output-equivalence classes. Every sufficient uniquely decodable scheme has some codeword of length ≥ ⌈log₂ N⌉ bits (Kraft–McMillan), and E-RANK attains it | holds | — (a theorem; a counterexample would be an error in the proof, recorded as such) |
| H-8 | CERTIFIED-FINITE | On every exhaustive domain of §6.2, N = \|𝒟\| when 4 ∤ M or k = 0, and N < \|𝒟\| when 4 \| M and k ≥ 1, the two counters of O-5 agreeing exactly | holds | a counted N contradicting this, or disagreement between the counters (recorded as a DISAGREE, never resolved by choosing one) |
| H-9 | PROOF | For T-1 with 4 \| M, k ≥ 1 and V ∈ B(M, b), log₂ N ≥ M·b − 2b, since each output class meets the box in at most 2²ᵇ points | holds; H-8 cells report N beside this bound | a class meeting the box in more than 2²ᵇ points |
| H-10 | CERTIFIED-FINITE | Under E-PUB, R-PUB exceeds R-RED by exactly the P component, the Fraction denominators (9 bits per site, as 004A found) and the domain-fixed fields | holds, as an exact bit count per cell | any cell where the measured difference differs from the itemized one |
| H-11 | PROOF for the bound; CERTIFIED-FINITE for exact gaps | Under E-FIX on T-1, the gap between the representation family's smallest size and ⌈log₂ N⌉ is zero when 4 ∤ M (R-INT stores M·b bits and N = 2ᴹᵇ), and at most M − 2 bits when 4 \| M (R-KER stores M − 2 coordinates of b + 1 bits, against the bound M·b − 2b of H-9) | holds | a cell with a larger gap; the exact gap against the counted N is reported for every exhaustive cell |

### 4.3 Comparison and cost (objectives 4, 5, 6)

| ID | Class | Hypothesis | Prediction | Refuted if |
|---|---|---|---|---|
| H-12 | INSTRUMENTED | R-INT (P dropped, V as integers) has a smaller construction charge than R-PUB and an instantiation charge no greater, in every MODEL tier | holds; construction differs by the P assembly and the Fraction wrapping, and instantiation by the Fraction operations L-6 charges on V | any cell where R-INT's construction charge is not smaller or its instantiation charge is greater |
| H-13 | INSTRUMENTED | **Size and cost separate.** In at least one registered cell of each regime (S, RR, PP), the smallest representation (E-SD), the lowest instantiation charge and the lowest total charge belong to three different representations | holds; predicted cells: R-KER smallest, R-ANS lowest instantiation, an iterative or 004A direct method lowest total | the same representation wins all three in every cell of a regime |
| H-14 | INSTRUMENTED | R-KER's total charge (forming the representative, then reading the M-site vector it stands for) exceeds R-RED's in MODEL-UNIT on every registered T-1 cell with 4 \| M: the smaller representation costs more to use | holds | a cell where R-KER is not costlier |
| H-15 | INSTRUMENTED | **Repeated readings, one input.** Under T-5 (one k, R site sets), R-W (cached folded weights) charges less in total than RL from R = 2; under T-2 (R distinct k), retaining iteration has the lowest total for R ≥ 4, as 004A H-8 found | holds within the registered R | either ordering fails in a registered cell |
| H-16 | INSTRUMENTED | **Reusable preprocessing.** Under T-3, input-independent preprocessing (weights, circulant power) shared across N inputs overtakes the lowest method without preprocessing at a break-even N* with 4 < N* ≤ 16, at M = 64, k = M, in MODEL-UNIT, as 004A's A-3 shape (a) cells indicate | holds | N* ≤ 4 or N* > 16, or no break-even within N ≤ 64 |
| H-17 | INSTRUMENTED | **Baseline reproduction.** Re-executing the frozen 004A tools on a registered subset of 004A cells gives the sealed MODEL charges exactly | holds | any differing MODEL figure (an instrument discrepancy, investigated before any 004B cost result is reported) |

### 4.4 Acyclic derivation (objective 7)

| ID | Class | Hypothesis | Prediction | Refuted if |
|---|---|---|---|---|
| H-18 | PROOF, target PROOF-KERNEL | In an acyclic derivation graph whose non-root nodes are deterministic rules, the roots determine every node's value uniquely (well-founded recursion on a topological order) | holds | — (a theorem); a failed kernel check is `PROOF_OPEN` |
| H-19 | PROOF | Acyclicity is needed for that conclusion: the cyclic specification u = T u has as its solution set the constant vectors, a line, so it fixes no unique value | holds | another solution, or a unique solution |
| H-20 | CERTIFIED-FINITE | **Uniqueness of value, not of representation or derivation.** At least four acyclic derivation graphs (RL, CD-B, CD-MC, IT-N streaming), from the same roots, give byte-identical outputs on every registered cell, with different node counts | holds | two of them disagree on a cell (a DISAGREE), or their graphs coincide |
| H-21 | INSTRUMENTED | **Acyclicity, efficiency: independent.** Among acyclic derivations of the same output, MODEL-UNIT totals differ by more than a factor of 10 at M = 6, k = 10⁴ (RL against CD-MC), and RL exceeds CD-MC at M = 6 for every registered k ≥ 233, as in 004A H-7 | holds | the factor is 10 or less, or RL ≤ CD-MC at some registered k ≥ 233 |
| H-22 | PROOF and CERTIFIED-FINITE | Every component of the published heat boundary can be derived acyclically from one starting node plus the instance's counts: M from len(V), P from M, with k and Q as instance or domain parameters | holds, with the derivation graph recorded | a component with no acyclic derivation from those roots |

The study's predicted answer to objective 7, stated before measurement: under its operational definitions, acyclic derivation establishes uniqueness of each derived value, given deterministic rules and fixed roots; it establishes neither uniqueness of the representation nor computational efficiency. The prediction is tested by H-18 to H-22 and reported with their verdicts.

### 4.5 Construction cost and evaluation cost (objective 8)

The proposed relationship is that spending more on constructing a boundary upstream lowers the cost of evaluating it downstream. Its precise form is an author item (C-4, §11). The study tests three neutral forms over the representation family, and assumes none of them.

| ID | Class | Form | Prediction | Refuted if |
|---|---|---|---|---|
| H-23 | INSTRUMENTED | F-1, monotone trade-off: across the representations sufficient for one task, ordering by construction charge orders instantiation charge in reverse (no representation costlier in both) | **refuted**: dominated representations exist, for example R-PUB against R-INT (H-12) | no dominated pair in any registered cell, in which case F-1 is CONFIRMED in those cells |
| H-24 | INSTRUMENTED | F-2, conservation: construction plus instantiation is constant within ±10% across the family, per cell and tier | **refuted** | every registered cell within ±10% |
| H-25 | PROOF | F-3, amortization: a representation with extra construction ΔC and per-reading saving Δs > 0 has lower total from R* = ⌈ΔC / Δs⌉ readings on | an accounting identity, reported as an identity; R* is reported per cell within the measured range | — |

The Pareto front of (construction, instantiation, persistent size) is reported for every registered cell and tier, with dominated representations named.

### 4.6 Transfer across problem domains (objective 9)

The same archive file defines six boundaries for six readings (§10). Each property below is evaluated per domain.

| ID | Class | Hypothesis | Prediction | Refuted if |
|---|---|---|---|---|
| H-26 | PROOF and CERTIFIED-FINITE | **Representation-level properties transfer.** In all six boundaries the position list P is derivable from the site count (M or N), and each boundary carries no information beyond its given counts and parameters | holds in all six | a published boundary whose P is not a function of its site count, or a component not a function of the given data |
| H-27 | CERTIFIED-FINITE | **Reducibility depends on the reading.** Exhaustive class counts show: heat reducible in V exactly when 4 \| M and k ≥ 1; viscous reducible in φ for every M, since φ and cφ give the same output; advection not reducible in V with C and Q fixed (and reducible in (V, C, Q) under common scaling); Poisson not reducible in G with N, A, B, Q fixed. Wave and Laplace are measured without prediction | holds for the four predicted | any predicted count fails |
| H-28 | INSTRUMENTED | **Cost orderings do not transfer.** The method with the lowest total in a matched cell of one domain differs from the lowest in a matched cell of another | holds | the same representation lowest in matched cells of every domain |
| H-29 | cross-reference only | RLT-RL-003A found the 3SAT boundary to be a re-encoding of its input; H-26 is consistent with that finding | reported as a citation of 003A's accepted scope; nothing in 003A is re-measured | — |

## 5. Cost accounting

### 5.1 Phases, each charged separately

| Phase | Field | Definition | Scope of reuse |
|---|---|---|---|
| Discovery | `discover` | computing which representation to use: kernel bases, derivability rules, class tables for E-RANK, the derivation-graph extraction | once per task; discovery performed by a person (the author's reasoning, this registration) is labeled EXTERNAL and left unmeasured |
| Preprocessing | `preprocess` | input-independent computation reused across instances: path weights for k, circulant powers, unranking tables | once per (task, parameters) |
| Construction | `construct` | building the representation of one instance from that instance | once per instance |
| Persistent storage | `persist_bits[E]` | bits retained between readings, under each convention E of §3.4 | per instance, plus the preprocessed tables per task |
| Instantiation | `instantiate[r]` | the r-th reading from the stored representation | per reading |
| Peak intermediate storage | `peak_live_bits`, `cum_alloc_bits` | as 004A D-4, per phase | per phase |
| Total | `total[tier]` | the sum of the phases within one tier, with the parts printed beside it | — |

004A's COLD, CACHE and INSTANTIATE map onto construct, preprocess or construct (by whether the cached value depends on the instance), and instantiate. The mapping is recorded per method.

### 5.2 Regimes

| Regime | Definition | Total |
|---|---|---|
| S, single reading | one instance, one reading | discover + preprocess + construct + instantiate |
| RR, repeated readings | one instance, R readings | discover + preprocess + construct + Σᵣ instantiate[r] |
| PP, reusable preprocessing | N instances, one reading each | discover + preprocess + Σₙ (construct + instantiate) |

Each regime is reported with discovery included and with discovery excluded, side by side. Break-even values R* and N* are reported within the measured range only.

### 5.3 Tiers and rules carried forward

Tiers MODEL-UNIT, MODEL-LOG, MODEL-WORD, MEASURED and the label AUTHOR-CHARGED are as 004A §5.2. Lessons L-1 to L-11 of 004A §5.3, and 004A's approval conditions AC-3 to AC-6, apply unchanged: phases kept distinct, encoding-specific size statements, incomplete results preserved with separate statuses, and exact output agreement before any cost comparison. Two rules are added:

| ID | Rule |
|---|---|
| L-12 | a stored table, a cached value or a precomputed class index is charged to the phase that built it and counted in persistent size; a representation that holds the answer is charged for computing it |
| L-13 | a size figure names its convention, and a cost figure names its tier and phase; the roster verifier rejects a record missing either |

## 6. Ranges

### 6.1 Measured axes

| Axis | Values | Held at |
|---|---|---|
| A-1 sites M | 3, 4, 5, 6, 7, 8, 12, 16, 32, 64, 128 | k ∈ {1, 3, M, 2M}, b = 4 |
| A-2 stages k | 0, 1, 2, 3, 8, 21, 64, 233, 1024; then 10⁴ for M = 6 only | M ∈ {6, 8, 64} |
| A-3 readings R (RR) | 1, 2, 4, 16, 64; shapes T-2 and T-5 | M ∈ {6, 64}, k = M for T-5 |
| A-4 instances N (PP) | 1, 2, 4, 16, 64 | M ∈ {6, 64}, k = M |
| A-5 bit length b | 1, 4, 16, 64 | M ∈ {6, 8, 64}, k ∈ {3, 64} |

M = 8, 12, 16, 32, 64, 128 supply the 4 \| M cases; 3, 5, 6, 7 the others. Inputs are generated by `random.Random(20261229)`, written to `plan/inputs.jsonl` before any method runs, and sealed with the plan. Series run in increasing size and stop a method after its first TIMEOUT or OOM, as in 004A.

### 6.2 Exhaustive domains

Every case enumerated; \|𝒟\| ≤ 2²⁴ per cell.

| ID | Domain | Purpose |
|---|---|---|
| X-A | M ∈ {3, …, 8}, V ∈ {0, 1, 2}ᴹ, k ∈ {0, 1, 2, 3, M} | H-5, H-8, H-10, H-11 |
| X-B | M = 12, V ∈ {0, 1}¹², k ∈ {0, 1, 3} | H-8 at a second 4 \| M |
| X-C | M ∈ {4, 8}, V ∈ {−2, …, 1}ᴹ, k ∈ {1, 2} | H-9 against an exact count |
| X-D | T-6 (001D's X-1 domain) | continuity with the Lean-checked tables |
| X-E | the transfer domains of §10, each on its smallest registered box | H-27 |

## 7. Representation family and matched alternatives

The family is the study's own, registered here; "minimal" in any finding means minimal within this family under the named convention, with the gap to the lower bound of H-7 reported beside it.

| ID | Stored per instance | Preprocessed per task | Decoder | Sufficient for |
|---|---|---|---|---|
| R-PUB | the published boundary {M, P, V as Fractions, Q, k}, built by the pinned `boundary_heat` logic from given integer V | — | RL (004A) | T-1 to T-6 |
| R-INT | {M, V as integers, Q, k} | — | RL reading, CD-B, CD-MC, IT-N | T-1 to T-6 |
| R-RED | R-INT with DOMAIN-FIXED fields removed and (V, Q) gcd-reduced | — | as R-INT | the task it is reduced for |
| R-KER | the class of V in ℤᴹ / (ker T ∩ ℤᴹ), by the representative whose coordinates 0 and 1 are zero: the other M − 2 coordinates, each in a range of 2ᵇ⁺¹ − 1 values | the basis p = (1, 0, −1, 0, …), q = (0, 1, 0, −1, …) | the representative itself, read by any decoder (Tᵏ is equal on the whole class) | T-1, T-3 with 4 \| M, k ≥ 1 |
| R-W | R-INT | folded path weights for k | weighted sums | T-1, T-3, T-5 |
| R-CIRC | R-INT | the circulant power Aᵏ as a polynomial | one circulant product | T-1, T-3, T-5 |
| R-STG | every stage 0 … K | — | lookup | T-2 |
| R-ANS | the requested output itself | — | lookup | one fixed request |
| R-RANK | an index into the output classes | the class table or unranking rule | unrank, then read | finite 𝒟 of §6.2 |

The comparison methods of 004A (RL, RL-R, CD-B, CD-MD, CD-MC, IT-F and IT-N in both storage modes) are the matched baseline. They run from byte-verified copies of the frozen candidate's `tools/methods.py`, under the same meter, on the same inputs as the representations. R-KER is fixed here in full: ker T ∩ ℤᴹ = ℤp + ℤq (H-5), and the representative V − V₀ p − V₁ q has zeros at coordinates 0 and 1.

## 8. Oracles and controls

### 8.1 Independent oracles

| ID | Oracle | Applies to |
|---|---|---|
| O-1 to O-4 | as 004A §7.1: the Lean-checked tables, exhaustive path enumeration (k ≤ 20), the GMP program `o3.c`, and the invariants, from the frozen candidate | every output |
| O-5 | two independent class counters: a Python counter hashing canonical outputs, and a C/GMP counter sharing no code with it | N in H-8, H-9, H-11, H-27 |
| O-6 | an exact rank computation of Tᵏ over ℚ by fraction-free elimination, written separately from R-KER | H-5 |
| O-7 | Lean kernel checks of H-1's rule, H-3's scaling invariance, H-5's kernel vectors and H-18, with `#print axioms` | the `PROOF-KERNEL` statements |
| O-8 | decoding every representation of every instance on each exhaustive domain and comparing it with O-3's output byte for byte | sufficiency claims |

An output confirmed only by agreement among methods is AGREEMENT-ONLY. A sufficiency claim on a finite domain needs O-8 on every instance.

### 8.2 Positive controls

| ID | Control | Required |
|---|---|---|
| P-1 | every earlier manifest (001A through 004A, both 004A acceptance folders) verifies from a fresh clone of the branch | all pass |
| P-2 | the 004A subset of H-17 reproduces its sealed MODEL charges | equal |
| P-3 | R-PUB's outputs equal 004A RL's on every shared cell | equal |
| P-4 | a hand count of N for M = 4, V ∈ {0, 1}⁴, k = 1, written before the counters run | equal to O-5 |
| P-5 | the Kraft sum of every registered E-SD and E-RANK code is ≤ 1 | holds |
| P-6 | the acyclicity checker accepts the registered acyclic graphs of H-20 | accepts |
| P-7 | the `Boundary.used` instrument records exactly the consumed keys on a crafted boundary | equal |
| P-8 | the upstream and base copies of `exchange_core.py` and `wave_core.py` agree in output on every registered input they both accept | equal |

### 8.3 Adversarial controls

Each is injected into one representation, decoder or instrument, with its catch predicted in advance.

| ID | Fault | Predicted to be caught by |
|---|---|---|
| N-1 | a scheme that drops an indispensable component (V₀ with 4 ∤ M) | O-8, with a witness pair reported |
| N-2 | a lossy scheme correct on every sampled input and wrong on some enumerated one (quotient by (1, −1, 0, …), outside the kernel) | O-8 on the exhaustive domain; **predicted missed** by the sampled AGREEMENT-ONLY check, which is why sampling never certifies sufficiency |
| N-3 | R-ANS reported with zero construction charge | L-12: the roster verifier requires construct ≥ the charge of computing the answer |
| N-4 | a derivation graph with a cycle (P computed from M, M from P) | the acyclicity checker rejects it |
| N-5 | a derivable component counted as free in both storage and reconstruction | L-12 and the reconstruction-cost field |
| N-6 | a size figure computed under E-SD and labeled E-FIX | L-13 and a recount under each convention |
| N-7 | a sampled class count reported as an exact N | the roster requires `CERTIFIED-FINITE` N to come from a complete enumeration record |
| N-8 | preprocessing reused across instances and charged to none of them | the PP accounting check: preprocess is recorded once and appears in every PP total |
| N-9 | R-KER applied when 4 ∤ M | the kernel computation returns {0}; the scheme stores M coordinates, and its size equals R-INT's |
| N-10 | a roster record dropped or duplicated | the verifier, as 004A L-9 |
| N-11 | an earlier sealed file altered in the working tree | P-1 |
| N-12 | a published-form heat boundary with len(V) = M + 1 | **predicted accepted** by the published `read_heat`, which slices V[:M]; recorded as an observation about the published reading, and refused by R-INT's length check |

## 9. Foundational commitments and unresolved assumptions

### 9.1 Commitments

| ID | Commitment | Where it enters |
|---|---|---|
| F-1 | exact integer and rational arithmetic, with integers bounded in practice by the resource limits of §12 | every method and representation |
| F-2 | finite enumeration of finite sets | `CERTIFIED-FINITE` results |
| F-3 | linear algebra over ℚ; the kernel dimension in H-5 for all M uses the eigenvalues cos(2πn/M), a commitment to the real or algebraic numbers in the proof only, and the finite range M ≤ 128 is certified by exact rank (O-6) | H-5, H-9 |
| F-4 | Kraft–McMillan, a finite combinatorial inequality | H-7 |
| F-5 | Lean 4 with the axioms each check reports, as RLT-RL-001C describes for this toolchain | `PROOF-KERNEL` results |
| F-6 | the registered cost models of 004A §5.2 and §5.3 | every `INSTRUMENTED` figure |

### 9.2 Unresolved assumptions

| ID | Assumption | Consequence |
|---|---|---|
| U-1 | the published `Boundary` objects of `A_withdrawal.py` are the boundaries the question concerns, pending David's own construction | every finding is about the published boundaries and the study's family |
| U-2 | 004A's canonical serialization is the required output | a different output map changes N and every size bound |
| U-3 | the representation family of §7 is the study's choice | "minimal" is minimal within it; the lower bound of H-7 states how far any scheme could go |
| U-4 | discovery by a person cannot be measured | discovery is split into EXTERNAL and computed parts |
| U-5 | exhaustive domains are small | `CERTIFIED-FINITE` results hold on them only; larger ranges rest on `PROOF` or are reported as INSTRUMENTED or AGREEMENT-ONLY |
| U-6 | instances are given as integer counts; the archive's float-based construction of counts from continuous data stays outside | the classical correspondence is outside this study (004A §4.3 stands unchanged) |
| U-7 | "rooted in one distinction" is the study's operational definition (§3.5) | its verdicts apply to that definition; the author's own definition is C-1 |

## 10. Transfer domains

The six boundaries published in `Scripts/A_withdrawal.py`, each with its reading:

| ID | Boundary | Components | Reading | Predicted reducibility (H-27) |
|---|---|---|---|---|
| D-HEAT | `boundary_heat` | M, P, V, Q, k | `exchange_core.heat_read` | 4 \| M, k ≥ 1 |
| D-VISC | `boundary_viscous` | M, P, φ, k | `exchange_core.viscous_read` | every M (scale) |
| D-ADV | `boundary_advection` | M, P, V, Q, C, k | `wave_core.advect_read` | not reducible; C equals Q in the published data, so C is DOMAIN-FIXED there and indispensable on a domain where C varies |
| D-WAVE | `boundary_wave` | M, P, V, V1, Q, k | `wave_core.wave_split`, `wave_read` | measured without prediction |
| D-LAP | `boundary_laplace` | N, P, A, B, Q | `elliptic_core.held_read` | measured without prediction |
| D-POIS | `boundary_poisson` | N, P, A, B, Q, G | `elliptic_core.held_read` | not reducible in G |

For each, E-1 to E-4 of the roster run on registered small domains. Cost comparisons are reported within each domain only; H-28 compares rankings, never magnitudes, across domains.

## 11. Author items

These are what David's own formulation would need before it could be evaluated under these rules. Until they exist his formulation is NOT_REGISTERED, and the study's operational versions are reported as the study's. Requests to him wait for the acceptor's authorization. 004A items B-1 to B-10 and 003A items S-1 to S-8 remain open and are linked here.

| ID | Item | Links |
|---|---|---|
| C-1 | the initial act of distinction as a formal object: what it is, what it distinguishes, and which components of a boundary it determines | U-7, H-22, B-1 |
| C-2 | the derivation rules admitted, and whether acyclicity is a property of the rules, of the derivation or of the boundary | H-18 to H-22 |
| C-3 | the sense of "minimal": bits under which convention, number of components, derivation length, or another measure | §3.4, H-7 to H-11 |
| C-4 | the claimed relationship between construction and evaluation cost: its form, conditions and range | H-23 to H-25, B-8 |
| C-5 | the domains across which properties are claimed to transfer | §10, H-26 to H-28 |
| C-6 | whether uniqueness is claimed for the value, the representation or the derivation | H-18, H-20 |
| C-7 | worked examples with expected outputs and sizes, the six-site examples included | oracle fixtures, B-7 |

## 12. Resource limits

Proposed for approval; they repeat 004A's approved AC-2 values where they apply.

| Limit | Value |
|---|---|
| Per run | 120 s CPU, 2 GiB address space; TIMEOUT and OOM recorded as outcomes |
| Exhaustive enumeration | \|𝒟\| ≤ 2²⁴ per cell; at most 2 hours of the developer budget |
| Whole developer run | at most 6 hours wall on the two-core workspace |
| Lean checks | at most 30 minutes build; a timeout is `PROOF_OPEN` |
| Evidence on disk | at most 2 GB, compressed per file |
| Independent replay | quick mode of at most 30 minutes and full mode, each from a fresh clone at a pinned commit |

No run uses the network, and no run writes outside `RLT-RL-004B/work/`.

## 13. Acceptance criteria

The candidate is ready for independent acceptance when each holds, reported in its own receipt section (REPRODUCTION, ANSWER_CORRECTNESS, SUFFICIENCY_AND_BOUNDS, CONTROL_COMPLETENESS, COST_FINDINGS, AUTHOR_SPECIFICATIONS):

1. **Preservation.** P-1 passes; no earlier sealed file differs.
2. **Correctness.** Every output agrees across representations and methods, and with O-1 to O-4 where they apply; zero DISAGREE.
3. **Sufficiency and bounds.** Every sufficiency claim has its `PROOF` or a complete O-8 record; every N has two agreeing counters; every size figure names one convention.
4. **Controls.** P-1 to P-8 pass; every N-control behaves as predicted, predicted misses included; a control behaving otherwise is a finding.
5. **Hypotheses.** H-1 to H-29 each receive CONFIRMED, REFUTED, PROVED, `PROOF_OPEN`, NOT_MEASURED or BLOCKED, with its evidence class and reason; refutations keep their original wording.
6. **Separation.** No figure combines tiers, phases outside a labeled total, or conventions; no sentence equates the smallest representation with the cheapest computation.
7. **Reproduction.** A strict comparator, registered with the implementation, compares the independent replay record by record, with machine-dependent fields named before replay.

## 14. Stop

This registration ends at approval. Implementation, inputs, enumeration, proofs, measurement and evidence come only after the acceptor approves this file. Any change before measurement is an amendment registered first.

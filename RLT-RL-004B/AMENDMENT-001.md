# RLT-RL-004B — Amendment 001: registered corrections before implementation approval

2026-12-28. Registered after the acceptor's review of the registration and before any implementation, enumeration, proof attempt or measurement. The acceptor found the scope and the resource limits of registration §12 acceptable and required items A-1 to A-8 below before approving implementation.

**Preservation.** [REGISTRATION.md](REGISTRATION.md) stays byte-identical to the registration commit `63c85eececf295773fa1c0f5d286e9c2271f7eef` (SHA-256 `e3aabcbe7426adfe3ca322c83f6d4110b2b5d9845e67bc52d6c964ff865e29c6`). Every original hypothesis keeps its wording and prediction and is still evaluated as written. Where this amendment changes a statement, it adds a primed hypothesis (H-19′ and so on), evaluated separately, and the receipt reports both verdicts side by side. The original roster `registration.json` (SHA-256 `9a4d6f38850537ed34af87a9d134f527b937c008140c76fe0508853336b714f9` at `63c85ee`) is extended in place: every original key keeps its value except `status`, and the amendment's content sits under the new key `amendment_001`.

**Additions to the verdict vocabulary.** INCOMPLETE (A-8), together with the per-hypothesis verdicts named in A-4, A-6 and A-2.

## A-1. H-19: acyclicity is sufficient for uniqueness, and cyclic systems can also be unique

**Correction.** H-19 states that acyclicity is needed for uniqueness. That is false in general. It is evaluated as written and is **predicted REFUTED** in its necessity clause; its example (u = T u has a line of solutions) is predicted to hold and is reported as a sub-finding.

Two graphs are distinguished:

| Graph | What it describes | What decides uniqueness |
|---|---|---|
| specification graph | a system of equations, each unknown pointing to the unknowns its equation mentions; it may contain cycles | the solution set of the system, by exact linear algebra over ℚ |
| derivation graph (registration §3.5) | a computation, each value pointing to the values it is computed from | for acyclic graphs with total deterministic rules, H-18′ |

**H-18′** (`PROOF`, target `PROOF-KERNEL`). An acyclic derivation graph whose non-root rules are deterministic and **total on the values that reach them over 𝒟** assigns each node exactly one value for each assignment of its roots. Totality is part of the statement: a rule undefined on some input (a division by a zero denominator, for example) leaves its node without a value, and the checker reports that as `UNDEFINED`, a separate outcome.

**H-19′** (`PROOF`, with `CERTIFIED-FINITE` exact ranks for M ≤ 128 by O-6). Acyclicity is sufficient for uniqueness of value (H-18′), and uniqueness also occurs without it. Uniqueness of a cyclic specification depends on its solution set, and all three cases occur:

| ID | Cyclic specification | Solution set | Reason |
|---|---|---|---|
| C-U1 | x = y, y = 2 − x | exactly (1, 1) | a 2 × 2 system of rank 2 |
| C-U2 | u = ½ T u + V on the ring, any M ≥ 3 | exactly one u for every V | I − ½T has eigenvalues 1 − ½ cos(2πn/M) ∈ [½, 3/2], all nonzero |
| C-M1 | x = y, y = x | the line x = y | rank 1 |
| C-M2 | u = T u | the constant vectors, a line | eigenvalue 1 of T occurs only at n = 0 |
| C-N1 | u = T u + c𝟙, c ≠ 0 | empty | summing the M equations gives M c = 0 |

A uniquely determined cyclic specification (C-U1, C-U2) also admits an acyclic derivation of its solution, by exact elimination. Both graphs are recorded for it, and the study reports uniqueness as a property of the specification and acyclicity as a property of the chosen derivation.

| Prediction | Refuted if |
|---|---|
| C-U1 and C-U2 have exactly one solution, C-M1 and C-M2 a one-dimensional set, C-N1 none, for every registered M ≤ 128 | an exact rank or consistency computation gives another set for some registered case |

Control **P-11**: hand-computed ranks for M = 4 (I − ½T rank 4, T − I rank 3), written before O-6 runs.

## A-2. H-25 and every break-even figure: equality and strict savings kept apart

**Correction.** H-25 gives R* = ⌈ΔC/Δs⌉ as the reading count "from" which the costlier-to-build representation is cheaper. When Δs divides ΔC, the two totals are **equal** at that count and the saving is **strict** only from the next count. H-25 is evaluated as written; H-25′ is added.

**H-25′** (`PROOF`, an accounting identity; positions located from the records). Take representations a and b in one cell and tier, with integer MODEL charges, totals T_a(R) = C_a + R s_a and T_b(R) = C_b + R s_b, ΔC = C_a − C_b and Δs = s_b − s_a. Then T_a(R) − T_b(R) = ΔC − R Δs, and with R ≥ 1 counted in readings:

| Case | Equality R_eq | First strictly lower count R_lt for a |
|---|---|---|
| ΔC > 0, Δs > 0, Δs divides ΔC | R_eq = ΔC/Δs | R_lt = ΔC/Δs + 1 |
| ΔC > 0, Δs > 0, otherwise | none | R_lt = ⌊ΔC/Δs⌋ + 1 = ⌈ΔC/Δs⌉ |
| ΔC ≤ 0, Δs ≥ 0, not both zero | none, or R = 0 only | R_lt = 1: a dominates |
| ΔC = 0, Δs = 0 | every R: TIE_ALL | none |
| ΔC > 0, Δs ≤ 0 | none | none: NEVER |
| ΔC < 0, Δs < 0 | as in row 1 or 2 with the roles exchanged | a is lower for R < ΔC/Δs, and b from the crossing on |

**Records, never formulas.** Per-reading charges vary in practice (a cache built at the first reading, for example). R_eq and R_lt are therefore located from the recorded cumulative totals at every integer count from 1 to the largest measured count: R_eq is the set of counts with equal totals, R_lt is the smallest count from which a stays strictly lower through the largest measured count, and every sign change is listed. A crossing beyond the measured range is NOT_REACHED with that range printed. The formula's prediction is printed beside the located values, and a disagreement is a finding about non-constant per-reading charges, kept and explained.

**Series rule.** Locating counts between grid points needs per-reading and per-instance records. The inputs of the R = 1, 2, 4, 16 cells of each A-3 series are the first R requests of the R = 64 cell, and likewise for N in A-4. Break-even counts are located on prefix sums of the largest cell's records, and control **P-9** checks that each smaller grid cell's recorded total equals the matching prefix sum exactly in the MODEL tiers.

**MEASURED.** Totals within the registered tolerance band count as BAND_TIE, and a MEASURED break-even is reported as an interval of counts.

**Effect on other hypotheses.** Every break-even count in the registration is read as R_lt or N_lt, with R_eq or N_eq beside it:

| ID | Reading |
|---|---|
| H-15′ | "charges less in total than RL from R = 2" means R_lt ≤ 2; "lowest total for R ≥ 4" means R_lt ≤ 4 against every other pair in the cell |
| H-16′ | "4 < N* ≤ 16" means 4 < N_lt ≤ 16, with N_eq reported |

## A-3. H-7 to H-11: code classes, shared information and the theoretical minimum

### A-3.1 Code classes

Every size figure names its code class along with its convention. The lower bounds of H-7 apply class by class.

| Class | Definition | Lower bound over a task with N output classes | Conventions in it |
|---|---|---|---|
| FL | fixed-length: every codeword has the same length L | L ≥ ⌈log₂ N⌉ (pigeonhole) | E-FIX, E-RANK |
| UD | uniquely decodable variable-length: any concatenation of codewords parses one way, so the code works in a stream | Kraft–McMillan Σ 2^(−ℓ) ≤ 1, hence (i) the longest codeword ≥ ⌈log₂ N⌉; (ii) the mean length with classes weighted by their instance counts ≥ H, the entropy of the class distribution, and the Huffman mean is the exact minimum of that mean among all UD codes | E-SD (Elias-δ is prefix-free) |
| ED | externally delimited: one stored object whose length the container records | longest codeword ≥ ⌈log₂ (N + 1)⌉ − 1; the container's length field is reported separately as `container_bits` | reported only where a container exists |

E-PUB is a descriptive count of the published encoding (004A §5.4). It is reported beside the other figures and stays outside the lower-bound comparison, since it describes an accounting of the published serialization rather than a code.

### A-3.2 Three parts of every size

| Part | Field | Content |
|---|---|---|
| header | `header_bits` | the domain parameters the task fixes (M, k, Q, b, I and the convention ID), each under E-SD; a parameter that varies within the task moves into the instance part |
| shared | `shared_bits` | everything a decoder holds for the whole task: decoder tables, class tables, unranking state, preprocessed weights or matrix powers |
| instance | `instance_bits` | what is stored per instance |

The decoder's program is reported as `decoder_program_bytes` (the byte length of its registered source function), a separate figure that is never added to bits.

Every size comparison names the quantity it compares: instance bits alone, instance plus shared, or the per-instance total `instance_bits + (header_bits + shared_bits)/n` for n instances, reported as a function of n. A representation with nonzero shared or header bits is always printed with them beside its instance bits.

### A-3.3 Theoretical minimum, reported apart

For every exhaustive cell the receipt has a separate THEORETICAL block: ⌈log₂ N⌉ (FL), the Huffman mean and the entropy H (UD), and the ED bound. R-RANK attains the FL bound in instance bits; its class table or unranking state is shared. R-RANK enters the practical comparisons (H-13′, H-23 to H-25′, H-30) only in cells where its shared part and its decoding were built and charged within the limits. Elsewhere R-RANK appears in the THEORETICAL block only.

### A-3.4 Amended statements

| ID | Class | Statement | Prediction | Refuted if |
|---|---|---|---|---|
| H-7′ | PROOF | The bounds of the table in A-3.1, for each class; R-RANK attains the FL bound in instance bits with shared bits equal to its class table or unranking state | holds | — (theorems; a counterexample is an error in the proof, recorded as such) |
| H-8′ | CERTIFIED-FINITE | H-8 as written, subject to the completeness gate of A-8 | as H-8 | as H-8, or any gate failure, which gives INCOMPLETE |
| H-9′ | PROOF | H-9's bound log₂ N ≥ Mb − 2b holds for every class's longest codeword (FL, UD) | holds | as H-9 |
| H-10′ | CERTIFIED-FINITE | Under E-PUB, instance_bits(R-PUB) − instance_bits(R-RED) equals the P component plus 9 bits per site plus the domain-fixed fields, and those fields reappear in header_bits(R-RED): they move from the instance to the header | holds, as two exact itemized counts | either itemized count differs |
| H-11′ | PROOF for the bound; CERTIFIED-FINITE for exact gaps | H-11 restated in class FL with the header excluded on both sides: instance_bits(R-INT) = M·b = ⌈log₂ N⌉ when 4 ∤ M, and instance_bits(R-KER) − (M·b − 2b) = M − 2 when 4 \| M; the exact gap to ⌈log₂ N⌉ is reported for every exhaustive cell, along with the UD gap to the Huffman mean | holds | a larger gap in a registered cell |

Control **P-10**: on every exhaustive cell, the Huffman code's Kraft sum is exactly 1, and H ≤ Huffman mean < H + 1.

## A-4. H-13: the criterion matches the prediction, ties included

**Correction.** H-13 predicts three different minimizing representations in some cell of each regime, but its refutation condition requires one representation to win all three criteria in every cell, which leaves the two-winner case unclassified. H-13 is evaluated as written, and H-13′ is added.

**Candidates.** (representation, decoder) pairs over the practical representations: the registration's family together with R-BIN and R-DENSE, the representations of 004A's CD-B and CD-MD (A-7). A pair is identified by its representation label in the minimizer sets, so two decoders of one stored representation count as one representation. **R-ANS** is constructed by one registered decoder, IT-N streaming, charged to its construction (L-12), so its construction cost is fixed in advance and avoids a post hoc choice.

**Criteria in one cell, one MODEL tier.** Size: stored bits for the regime's workload under E-SD, header + shared + instance for S and RR, and header + shared + Σ instance for PP. Instantiation: Σ instantiate over the regime's readings. Total: §5.2 with computed discovery included. Each criterion yields its **argmin set**, every representation attaining the minimum exactly. In MEASURED there are no verdicts for H-13′.

| Verdict per (regime, tier) | Condition |
|---|---|
| STRICT_THREE (H-13′ CONFIRMED) | some cell has three singleton argmin sets naming three different representations |
| THREE_WITH_TIES | no cell is STRICT_THREE, and some cell admits three pairwise different representatives, one from each argmin set |
| REFUTED | in every cell, no choice of one representative per argmin set gives three different representations |

Prediction: STRICT_THREE in each regime under MODEL-UNIT, with the predicted cells of H-13 (R-KER smallest, R-ANS lowest instantiation, an iterative or 004A direct method lowest total). The receipt also lists, per cell, the three argmin sets and the number of different representations they admit (1, 2 or 3), and repeats the verdict with E-FIX sizes as a secondary analysis.

## A-5. H-22: what one starting node determines, without packaging

**Correction.** H-22 can be read as establishing single-root derivation while k, Q and M enter as further inputs. H-22 is evaluated as written; H-22′ states what a single starting node determines, and the checker is registered to make packaging detectable.

**Roots by schema.** The roots of a derivation graph are fixed by the task's registered input schema, never chosen by the graph extractor:

| Root kind | Content | Atomicity |
|---|---|---|
| σ | the study's declared starting node, an atomic constant with a value fixed before measurement (σ₀ = 1, a marker) and identical across every task and instance | one integer |
| header roots | each domain parameter the task fixes (M, k, Q, b, the site set I) | one root per parameter; a site set is split into its membership bits |
| instance roots | each component the instance supplies, one root per coordinate (V₀ … V_{M−1}, and k or Q where the task varies them) | one integer each |

**σ-determined.** A node is σ-determined when every ancestor root is σ **and** its value is identical on every registered task and instance. The second condition is checked directly (`CERTIFIED-FINITE` over the registered set) and makes packaging visible: a σ that carries task or instance data varies across them, which the declaration forbids.

**H-22′** (`PROOF`, with `CERTIFIED-FINITE` invariance and ancestry checks).

1. Every σ-determined value is constant, so the σ-closure carries zero bits about the task and the instance. For a task with N > 1 output classes, the roots outside σ together carry at least ⌈log₂ N⌉ bits (H-7′).
2. In the heat boundary, the σ-closure holds the rule constants (the 2 and 1 of P's rule 2i + 1, the ½ of T, the two directions of exchange) and none of the boundary's component values. M, P, V, Q and k each have at least one ancestor among the header or instance roots; P's ancestors are σ and M.
3. Root counts are reported per task as 1 (σ) + |header roots| + |instance roots|, with each root listed.

| Prediction | Refuted if |
|---|---|
| items 1–3 hold on every registered task, so a single starting node determines the rules and the boundary's values come from the header and instance roots | a boundary component value that is σ-determined, or a component with no acyclic derivation from the schema's roots |

This is the study's operational version (U-7). What David's initial act of distinction determines remains author item C-1.

**Controls.**

| ID | Fault | Predicted to be caught by |
|---|---|---|
| N-13 | σ holds the tuple (M, k, Q, V) | the atomicity check (composite type) and the invariance check |
| N-14 | σ holds one integer encoding (M, k, Q, V) by a pairing function | the invariance check; **predicted missed** by the atomicity check, since the type is atomic |
| N-15 | a graph with a second root left out of the schema (k supplied as a constant inside a rule) | the schema check: every task parameter must appear as a header or instance root |

## A-6. A separate operational test of the upstream-versus-downstream cost inequality

**Attribution.** David has proposed an inequality between upstream construction cost and downstream evaluation cost. Its direction, constants, conditions and cost model have not been supplied, so the study registers its **own operational readings**, labeled as the study's and attributed to nobody else. His own inequality stays author item C-4 (with 004A B-8) and enters only by an amendment registered before it is evaluated. H-30 is separate from H-23 to H-25′, which compare representations across the family; H-30 compares two cost totals within one pair.

**Quantities, per (pair, cell, regime, tier).** Upstream U = computed discovery + preprocess + construct; downstream D = Σ instantiate over the regime's readings. Both are reported with computed discovery included and excluded, EXTERNAL discovery being unmeasured. The ratio U/D is recorded for every pair, so any form supplied later can be read against the records.

| ID | Class | Operational reading (the study's) | Prediction | Refuted if |
|---|---|---|---|---|
| H-30a | INSTRUMENTED | U ≤ D for every pair in every registered cell | **refuted**: R-ANS has U ≥ D, since its downstream is a lookup | no counterexample in the registered cells, in which case CONFIRMED_ON_REGISTERED_CELLS |
| H-30b | INSTRUMENTED | U ≥ D for every pair in every registered cell | **refuted**: RL has U = 2M ≪ D in 004A's cells | as above |
| H-30c | INSTRUMENTED | within each regime, both signs of U − D occur | holds | one sign throughout a regime |

Verdicts are per regime and tier, with every counterexample cell listed.

**When his inequality is supplied.** It is registered by amendment with its direction, conditions and cost model, mapped onto the tiers by item B-5, and tested on fresh inputs from the reserved seed `random.Random(20261230)`, which nothing generates before that amendment. A reading of it against the already sealed records is labeled POST-HOC and reported apart.

## A-7. Frozen inputs and baseline roster

Frozen in this commit, before any measurement, by `tools/freeze.py` (SHA-256 `c4f834b6506ae37554ea0b8a5a5771cef7a3cf537bf3f5d8aeeb2fef9eda0b70`). The script reads only pinned, byte-verified files, verifies the 004A manifest, and calls no reading, method or oracle. It was run twice with byte-identical output.

| File | SHA-256 | Content |
|---|---|---|
| `plan/transfer_inputs.jsonl.gz` | `f68b465afc0d3b035572dd780a869e8e0e175bd27c52b960f743339c952dcfde` | 34,404 cases in the registered order (gzip with zero timestamp) |
| `plan/published_boundaries.json` | `c8a3358a177017661783c699f0d803e29f3b274ef09fb5a22e531a8ce675fa8f` | the six published boundaries as constructed, integer and Fraction values frozen |
| `plan/baseline_roster.json` | `eefd1117990b1e92a406bc55bf870b3932d34137c8de79c0088494177394b659` | the 004A comparison roster |

### A-7.1 Transfer domains (registration §10, X-E)

| Domain | Slice | Cases | Definition | Reading and output map |
|---|---|---:|---|---|
| D-HEAT | S1 | 15,228 | M ∈ {4, 5, 6, 8}, k ∈ {1, 2}, V ∈ {0, 1, 2}ᴹ, Q = 1 | `heat_read(V, k)`, divided by Q |
| D-VISC | S1 | 2,106 | M ∈ {4, 5, 6}, k ∈ {1, 2}, φ ∈ {1, 2, 3}ᴹ | `viscous_read(φ, k)` |
| D-ADV | S1 | 216 | M ∈ {3, 4}, k ∈ {1, 2}, V ∈ {0, 1, 2}ᴹ, C = Q = 1 | `advect_read(P, V, C, Q, k)` with P = [2i + 1], as pairs (address, Vᵢ/Q) as `read_advection` forms them |
| D-ADV | S2 | 432 | M ∈ {3, 4}, k = 1, V ∈ {0, 1, 2}ᴹ, C, Q ∈ {1, 2} | as S1 |
| D-WAVE | S1 | 16,128 | M ∈ {4, 5, 6}, k ∈ {0, 1, 2}, V, V1 ∈ {0, 1}ᴹ, Q = 1 | `wave_split(V, V1)`, `wave_read(split, k)`, divided by Q |
| D-LAP | S1 | 150 | N ∈ {1, 2, 3}, Q ∈ {1, 2}, A, B ∈ {−2, …, 2} | `held_read(N, A, B)`, interior values divided by Q, as `read_laplace` |
| D-POIS | S1 | 144 | N ∈ {2, 3}, A, B ∈ {0, 1}, G ∈ {−1, 0, 1}ᴺ, Q = 1 | `held_read(N, A, B, G)`, interior values divided by Q, as `read_poisson` |

The wrappers in `A_withdrawal.py` are fixed to the module's own constants (M = 64, Q = 10¹²), so small domains call the core functions, with P built by the published rule and the wrapper's output formula reproduced. H-27's predictions apply to these slices: heat on S1 as stated; viscous on S1; advection "with C and Q fixed" on S1 and "under common scaling" on S2; Poisson on S1. Each slice's case count was checked against a count computed from its box sizes, and each slice's canonical stream hash is in the roster.

The published boundaries come from floating-point data rounded to integers, so their values are frozen and replay compares against the frozen values. They were constructed with CPython 3.13.18 on x86_64 Linux.

### A-7.2 Baseline comparison roster

| Field | Frozen content |
|---|---|
| Source | candidate `6bb6878`, sealed developer runs and inputs (hashes in the file); every file of `RLT-RL-004A/tools/` and `pinned/` by SHA-256 |
| Methods and modes | the nine 004A methods, MODEL and MEASURED |
| Representation of each method | RL, RL-R → R-PUB; CD-B → R-BIN (R-INT with the unfolded binomial weights); CD-MD → R-DENSE (R-INT with the dense matrix power); CD-MC → R-CIRC; IT-F, IT-N streaming → R-INT; retaining → R-STG |
| Phase map | 004A's COLD, CACHE and INSTANTIATE onto §5.1: CACHE is preprocess for CD-B, CD-MD and CD-MC (input-independent) and construct for RL-R and the iterative methods (depends on the instance) |
| H-17 and P-2 reproduction set | all 108 quick-mode cells of 004A, nine methods each, MODEL mode: 972 records, all OK in the sealed evidence, each with its MODEL charges, output hash, persistent, peak and cumulative bits. Reproduction requires equal status and exact equality of those fields |
| 004B axis cells | 126 cell IDs (B1 to B5, after registration §6.1). Every baseline method runs in both modes on every axis cell of its task; a method outside a task is listed NOT_APPLICABLE in the plan, never omitted. The cells' inputs come from `random.Random(20261229)` in the implementation commit and are sealed before measurement, under the series rule of A-2 |

R-BIN and R-DENSE join the representation family for comparison only; neither is a new hypothesis.

## A-8. Incomplete runs can produce no certified verdict

**Gate.** A sufficiency, class-count, bound, minimality or transfer verdict that rests on a finite domain is certified only when every condition below holds for that domain. Otherwise the verdict is **INCOMPLETE**, with the failed conditions and their counts, and the hypothesis takes INCOMPLETE for that cell. The gate is enforced by the roster verifier, fails closed, and appears in the receipt section SUFFICIENCY_AND_BOUNDS.

| ID | Condition |
|---|---|
| G-1 | the enumeration record holds exactly \|𝒟\| cases, the count computed independently from the domain's box sizes, and its canonical stream hash equals the frozen one (A-7) or the one computed from the registered definition |
| G-2 | every case has status OK; one TIMEOUT, OOM, STOPPED, ERROR or REFUSED case makes the domain INCOMPLETE |
| G-3 | both O-5 counters completed and agree on N; a disagreement is DISAGREE, reported as such, and never settled by choosing one counter |
| G-4 | O-8 decoded every representation on every instance, and O-3 covers every instance's output; AGREEMENT-ONLY coverage on any instance makes a sufficiency verdict INCOMPLETE |
| G-5 | a minimality statement ("smallest within the family", "attains the bound") requires every family member applicable to the cell to be complete there; one incomplete member makes it INCOMPLETE |
| G-6 | a Lean check that times out or fails is `PROOF_OPEN`, and a statement whose certification depends on it inherits INCOMPLETE until it is checked |

**What partial runs may still report, labeled.** The number of distinct outputs among the completed cases, as `PARTIAL_LOWER_BOUND` on N (a valid lower bound on N, unusable for sufficiency or minimality). A witness pair for indispensability, valid on its own when both of its outputs are confirmed by O-3. These are reported under their labels and never promoted to CERTIFIED.

**Controls.**

| ID | Fault | Predicted to be caught by |
|---|---|---|
| N-16 | one enumeration case forced to TIMEOUT | G-2: verdict INCOMPLETE |
| N-17 | an enumeration truncated by one case, every remaining status OK | G-1: count and stream hash |
| N-18 | O-3 coverage removed from one instance of a sufficiency domain | G-4: verdict INCOMPLETE |
| N-19 | one family member left incomplete in a cell claimed minimal | G-5: verdict INCOMPLETE |

## A-9. Summary of additions

| Kind | IDs |
|---|---|
| Primed hypotheses, evaluated beside their originals | H-7′, H-8′, H-9′, H-10′, H-11′, H-13′, H-15′, H-16′, H-18′, H-19′, H-22′, H-25′ |
| New hypotheses | H-30a, H-30b, H-30c |
| New positive controls | P-9 (prefix consistency), P-10 (Huffman and Kraft), P-11 (hand ranks, M = 4) |
| New adversarial controls | N-13 to N-19 |
| New representation labels | R-BIN, R-DENSE |
| New verdicts and labels | INCOMPLETE, UNDEFINED, STRICT_THREE, THREE_WITH_TIES, CONFIRMED_ON_REGISTERED_CELLS, TIE_ALL, NEVER, NOT_REACHED, BAND_TIE, PARTIAL_LOWER_BOUND, POST-HOC |
| New fields | `header_bits`, `shared_bits`, `instance_bits`, `container_bits`, `decoder_program_bytes`, code class |
| Frozen files | `plan/transfer_inputs.jsonl.gz`, `plan/published_boundaries.json`, `plan/baseline_roster.json`, with `tools/freeze.py` |
| Reserved | seed 20261230 for a later registered form of the author's inequality |

**Unchanged:** the scope, the resource limits of §12 as found acceptable, every original hypothesis and prediction, the exclusions, the preservation of all earlier sealed evidence, upstream, RLT and RLT-RV, and the standing rule that no request goes to David without the acceptor's authorization.

## A-10. Stop

Implementation, input generation for the axes, enumeration, proofs and measurement wait for the acceptor's final approval of the registration as amended here.

# RLT-RL-003A — Boundary construction versus enumeration: registration

2026-12-24. **Registration only.** No experiment of this stage has been run and no cost of this stage has been measured. Every figure below that predates this file is cited from accepted RLT-RL-002 evidence. Implementation starts on approval.

## 0. Question

**The author's question, paraphrased.** David Swanagon has asked, in correspondence, whether asserting boundaries lets a resolution avoid enumeration because the boundaries form a compact representation of the answer. His words stay in the private registration; this file paraphrases them.

**The question registered here.** Does boundary assertion avoid enumeration by constructing a compact representation, and what computational cost does constructing that representation require?

The question has two parts, and they are answered separately:

1. **Representation.** How large is each object the archives hold, in symbols and in bits?
2. **Construction.** What does it cost to obtain that object from the instance, counting every operation, including the ones the archives leave uncharged by design?

A representation is compact relative to a task only together with the cost of building it and the cost of reading the task's answer from it. 003A reports all three for every method.

**Standing limit.** Every result of this stage is a measurement or a proof about stated finite families, sizes and models. P versus NP, and every other open problem, stays outside its scope. A favourable or unfavourable figure for any method is reported as a figure for the instances run.

## 1. Pins and preservation

| Item | Pin | Use |
|---|---|---|
| InfinityTwo, accepted RLT-RL-001E/002 candidate | `28ae1cab79b85cf06380d478fa10c29268ea09d8` | base of branch `rlt-rl-003a`; every earlier folder unchanged |
| relational-lysis-primitive | `cded662d138f7c1e62d37df9da932cbfbdb7a03a` | read only |
| 3SAT | `348d7a258546cbcd83fa00bd0e8013d37cedd1d5` | read only |
| pvnp | `1c6810de094eb55497c94e315417175d88ae46fa` | read only |
| RLT | `6514e29a59e2805b7feded176763318afe05b1d5` | read only; kernel and axiom sets unchanged |
| RLT-RV | `59a69fb58921a924491b4fefa4c448f4a4f4c8ed` (SDK), `5b8a95e3541be478cee18e3a52305681daa41641` (reader) | read only |
| Lean, OxiLean, Nanoda | as in RLT-RL-002 §Pins | used only if an amendment registers a proof (§6) |

**Preservation rules.**

- Branch `rlt-rl-003a` adds one folder, `RLT-RL-003A/`. The seal stage of `RLT-RL-ACCEPT-002/accept.sh` is rerun at every 003A commit and must report SAME for 001A–D2, 001E, 002 and ACCEPT-002.
- Upstream archives run from scratch clones at their pins. After every run their files are compared byte for byte with the pins.
- RLT-RL-002's registered results stand as accepted. Where 003A remeasures a 002 quantity, the 002 figure is reported beside the new one, and a difference is a finding of 003A.
- Every external tool is pinned by version and digest in the implementation commit, before its first use.

## 2. Inventory of the author's boundary operations

Read from the pinned sources. Each row is an **inventory item to be confirmed** by instrumentation in 003A; reading alone establishes none of them.

### 2.1 3SAT

| ID | Operation (file, function) | What it builds | What the archive charges | What the archive leaves uncharged |
|---|---|---|---|---|
| I-S1 | `resolution.boundaries` | one (mask, value) pair per clause: the clause with each literal's sign flipped | n + 1 + km structural acts (`assertion_cost`, `Q_benchmark.rl_assert`) | the masks are n-bit integers, so the stored object is about m·n bits, beside the km symbols counted |
| I-S2 | `production.support_index` | content → boundaries containing it | — | O(km) construction; bounded in F by container length, n + 1 |
| I-S3 | `production.produce` | standing addresses, as a generator | the `Ledger` tally, **charged to nothing** by declaration (`conventions.py`) | a depth-first search with unit propagation, no clause learning and lowest-index branching; each stack frame carries its own copies of `live` (≤ m) and `forcing` (≤ n) |
| I-S4 | `produce_first` | one model, or none | as I-S3 | decision is the search of I-S3 run to its first model or to exhaustion |
| I-S5 | `produce_count` | the model count | as I-S3 | counting iterates the generator: its cost is at least the model count |
| I-S6 | `produce_nth` | the i-th model in the descent's order | as I-S3 | iterates the generator through i: cost grows with i |
| I-S7 | `composition.order_closing` | an order of mediation | written "once at genesis", charged nothing | a greedy loop over remaining contents, each step scanning every boundary's support |
| I-S8 | `composition.bands` | the band of each boundary under an order | — | O(km) |
| I-S9 | `composition.compose` | the lighthouse family: disjoint cubes on which every clause holds | `held`, the depth of one path (at most n + 1) | the recursive descent: one call per stratum entered, each testing every boundary with `barred` and the band's boundaries with `at_residual`; the frozenset unions on return; the returned family itself, which RLT-RL-002 measured at 431 MB for m = 8 |
| I-S10 | `composition.read_region` | the addresses of one lighthouse | charged to nothing | 2^radius addresses per lighthouse |
| I-S11 | `S_lighthouse.census` and the radius census identity | Σ 2^radius over the family | — | one addition per lighthouse, of numbers up to n bits |
| I-S12 | `M_residence.joint_relations` | pairs of boundaries opposed on exactly one shared content | — | O(m²) pair tests |
| I-S13 | `conventions.Ledger.discarded` | addresses formed and then rejected | reported as the falsifiable signature of search | counts **complete** addresses only; `closures`, partial orientations abandoned at a conflict, are tallied apart and stay outside the reported figure |

### 2.2 pvnp

| ID | Operation | What it builds | Charged | Uncharged or implicit |
|---|---|---|---|---|
| I-P1 | `D_boundary.constitute`, `content_of` | a magnitude v as a tuple of \|v\| unit symbols | "levels of magnitude are never acts" (`conventions.py`) | unary length: cost linear in the magnitude, exponential in its bit length |
| I-P2 | `D_boundary` eliminating boundaries (`b_envelope`, `b_stratification`, `b_divisibility`, `b_extremal`, `b_cardinality`, `b_curvature_order`) | admissible windows and cells | ops per relation | `b_envelope` returns a set of size min(ΣP, ΣN); stratifier search by iterated subtraction |
| I-P3 | `D_boundary.remainder_class`, `remainder_boundary` | a cell filter modulo k | each subtraction and test | iterated subtraction: v/k steps per content |
| I-P4 | `C_reading.boundary` | sorted sectors, prefix and suffix reaches, cells | RAM operations, with a sort cost | the cell grid is (\|P\|+1)(\|N\|+1) |
| I-P5 | `C_reading.residences` | configurations of k contents within a depth window | bounded by its own `formation_table` | up to C(a, k) configurations per cell |
| I-P6 | `C_reading.reach_reading` (the ceiling) | a reach array of m + 1 cells per sector | ρ(X) = n(4m + 1) + m + 1 | pseudo-polynomial in the floor magnitude m |
| I-P7 | `E_surplus.resolve` | the occupancy: residue → list of every contributing sub-collection | `work`, one per residue key visited | the lists hold every sub-collection once, 2^n entries in total by reading of the code |
| I-P8 | `E_surplus.compose` | occupancy of a union | — | product of the two key sets, and concatenation of every pair of lists |
| I-P9 | `D_boundary.protocol_D7` | the computability criterion: a boundary must be computable before the resolution it accelerates | — | the criterion is stated for pvnp; 003A applies it to every construction it measures |

### 2.3 Primitive architecture

| ID | Operation | What it builds | Note from reading |
|---|---|---|---|
| I-R1 | `Appendix A.build_solved_state` | the strict chain S₀ ⊃ … ⊃ S_N, 2N + 1 contents | the docstring says each conjugate is held by reference to the prior stratum; the code wraps a fresh `Term("c", True)` at each depth. The count 2N + 1 is reached by subtracting 2 from the raw identifier count |
| I-R2 | `Appendix A` capacity pool | descent halted at capacity N | construction cost N; the chain encodes depth and carries no clause information |
| I-R3 | `Appendix C.simulate_descent` | pairing trace | O(N) |

The primitive chain is the archive's model of "structure at genesis". 003A records its size and construction cost and tests whether any SAT reading consults it (hypothesis H-12).

## 3. Six cost dimensions

Every method, the author's and ours, is measured on each dimension separately. They are never summed into one figure.

| Dimension | Definition |
|---|---|
| **R. Representation size** | the object the method keeps to answer later questions, after construction ends: in symbols (the archive's unit), in bits as stored, and in bytes in memory |
| **C. Construction cost** | every operation from the instance to that object, including order selection, indexing and descent |
| **T. Intermediate storage** | peak storage during construction, and cumulative bytes allocated, both apart from R |
| **D. Decision cost** | operations to answer satisfiable or unsatisfiable, from the instance and from R separately |
| **K. Counting cost** | operations to give the exact model count, from the instance and from R separately |
| **E. Enumeration cost** | operations to list every model, with output symbols reported apart; plus the cost of the i-th model for registered i |

**Accounting rules (registered).**

1. **Two RAM conventions.** Unit-cost RAM, as the archives use, and logarithmic-cost RAM, the bit-length-aware variant defined in the same paper the archives cite (Cook and Reckhow 1973). Every figure appears under both. A word is 64 bits.
2. **Integer bit lengths.** Every integer an instrumented method creates is recorded with its bit length: masks, values, counts, magnitudes, indices. Model counts such as 7^m are charged Θ(m) bits per operation under logarithmic cost.
3. **Temporary allocations.** Peak traced bytes (`tracemalloc`), cumulative allocated bytes, peak resident memory from the kernel, and counts of set, frozenset, dict, list and tuple constructions.
4. **Implicit computations.** These are charged, under both conventions:
   - big-integer `&`, `|`, `^`, `~`, shifts and comparisons: ⌈bits/64⌉ word operations each;
   - `bin(x).count("1")` and `bit_length`: ⌈bits/64⌉;
   - container copies (`set(live)`, `dict(forcing)`): one per element;
   - frozenset hashing and union: one per element touched;
   - `min`, `sorted`, `all`, `any` over containers: one per element examined;
   - generator frames retained between yields: their containers count toward T.
5. **Bookkeeping** (loop counters, JSON loading, the instance fingerprint) is reported apart, under a written rule fixed in the implementation commit, and checked by an independent reader before any measurement.
6. **Archive figures.** The archives' own units (structural acts, Ledger tallies, `held`, `work`) are reported beside the matched figures, labelled as the archive's.

**Two meters, linked by differential testing.**

- **M-PY.** The unmodified upstream functions, imported from scratch clones, under `sys.setprofile`, `tracemalloc` and a kernel memory reading. Gives calls, allocations and memory for the code as published.
- **M-C.** An independent C transcription of each measured upstream function, with explicit word-operation counters. Gives unit and logarithmic cost. Linked to M-PY by exact equality of outputs and of call counts on every instance both run; the link is evidence, and is reported as evidence.

## 4. Hypotheses

Each has an ID, a prediction, and a test. Outcomes: CONFIRMED, REFUTED, BLOCKED (an input or a specification is missing), or BOUNDED (a resource limit of §7 was reached first; the sizes reached are reported).

### Representation

| ID | Prediction |
|---|---|
| H-1 | The asserted boundaries are the input CNF re-encoded: `boundaries` is a bijection from clause lists to (mask, value) lists, and the CNF is recovered from it in O(km). Each mask and value is an integer as long as its clause's highest variable index; with n̄ the mean of that index, their stored payload lies between m·n̄/8 and 2·m·n̄/8 bytes, plus object overhead. On Q's n = 10,000 instance (m = 42,600, n̄ ≈ 3n/4) that is about 40–80 MB, beside 3m·⌈log₂ n⌉ ≈ 1.8 Mbit for a positional encoding of the same clauses |
| H-2 | The composed family R(compose) is at least ⌈(7/4)^m⌉ cubes on the disjoint family in every order (RLT-RL-002 `cover_bound`), 3·7^(m−1) in natural order, 3^m under C-E1; on every unsatisfiable instance it is empty |

### Construction

| ID | Prediction |
|---|---|
| H-3 | `compose`'s call tree is exactly the ordered backtracking tree that branches on the next variable in the order and prunes only where a band-determined clause is falsified, stopping at all-barred strata. M-C reproduces its call count exactly on every instance |
| H-4 | On every unsatisfiable instance, compose's construction cost is at least the number of its pruned leaves, and its output is empty. On the **late-selector family** (§5.2) its output is one or two cubes while its call count is at least the size of the ordered tree for the embedded unsatisfiable core |
| H-5 | On every satisfiable instance run, compose makes at least \|R\| calls, and its frozenset unions insert at least Σ depth(L) elements over the lighthouses L, since each lighthouse is copied into the set of every ancestor on its path |
| H-6 | `order_closing` costs Θ(n² · m) boundary tests, plus a support scan for each boundary containing the candidate content; measured, and charged to C |
| H-7 | `produce`'s search tree, with closures counted, equals an independent DPLL with the same propagation and branching rules, node for node. `closures` is positive on every unsatisfiable instance with m ≥ 2 and equals the tree's conflict leaves. Peak storage of `produce`, summed over its stack frames, exceeds every per-container bound that F's `size_bounds` checks, on F4 at density ≥ 4; it is reported against n · m |

### Reading

| ID | Prediction |
|---|---|
| H-8 | Decision through `produce_first` costs the search of H-7 up to the first model; from R(compose) it costs O(1) after construction; from the CNF by exhaustive evaluation 2^n · m clause tests. These are reported as three distinct figures |
| H-9 | Counting through `produce_count` costs at least one emitted model per model, so at least the model count. From R(compose) it costs \|R\| additions of numbers up to n bits. From an OBDD it costs one pass over its nodes |
| H-10 | `produce_nth(i)` costs grow at least linearly in i. From R(compose) with prefix sums, the i-th model costs O(log \|R\| + n) after O(\|R\|) preprocessing. From an OBDD with path counts, O(n) word operations, O(n²) bit operations |
| H-11 | Enumeration by every method writes at least (model count) · n output symbols; above that floor, methods differ by their construction cost |

### Magnitudes and the primitive chain

| ID | Prediction |
|---|---|
| H-12 | No 3SAT reading consults the primitive chain of I-R1: the chain has 2N + 1 contents, construction cost N, and carries no clause information. Its docstring–code discrepancy (I-R1) is confirmed or refuted by object identity |
| H-13 | `E_surplus.resolve` holds exactly 2^n sub-collection entries across its occupancy lists, on every assertion run, while `work` reports fewer. Its peak storage grows as Θ(n · 2^n) |
| H-14 | With every magnitude multiplied by 2^b, b = 0 … 256: on assertions decided by the structural reading, unit-cost operation counts stay constant, reproducing the archive's ×16 result; logarithmic cost grows linearly in b once operands exceed one 64-bit word. On assertions that reach the ceiling (I-P6), unit cost grows with the magnitude itself. Unary constitution (I-P1) costs at least the magnitude on every path that calls it, so those paths are expected to be BOUNDED from about b = 24 |

**Expected conclusion if H-1 to H-14 hold.** The archives' compact object is the instance itself (H-1). Answers are obtained from it by a construction the archives leave uncharged (H-3, H-7), whose cost is decoupled from the size of what it returns (H-4). The returned flat family is large where the model set is large (H-2), and the readings the archives use for counting and the i-th model are enumerations (H-9, H-10). This is the hypothesis under test. Each prediction that fails is reported as failed, together with what the failure shows.

## 5. Matched comparisons and controls

### 5.1 Methods compared

Every method runs on every instance of §5.2 under both RAM conventions and on all six dimensions.

| Method | Source | Role |
|---|---|---|
| A-COMP | `composition.compose`, orders `order_given`, `order_closing`, reversed, three registered random seeds, clause-interleaved | the author's composition, unmodified |
| A-PROD | `production.produce` and its readings | the author's production, unmodified |
| A-CL | `methods.py`: enumeration, Davis–Putnam, DPLL with Jeroslow–Wang, CDCL | the archive's classical anchors, unmodified |
| O-CE1 | C-E1 of RLT-RL-002: split only free variables of unsatisfied clauses, natural order | our 3^m construction, from its registered specification |
| O-BDD | reduced ordered decision diagram, built clause by clause with a unique table and computed table, natural order and `order_closing` | ordered decision diagram; peak intermediate node count reported apart from final size |
| O-DPLL | independent DPLL in C with the same rules as A-PROD | differential partner for H-7 |
| O-SAT | pinned CDCL solver (CaDiCaL, through a pinned PySAT build), its own counters: decisions, conflicts, propagations; DRAT proof size on unsatisfiable instances | modern classical anchor for decision |
| O-CNT | DPLL model counting that adds 2^free at satisfied leaves, in C | classical counting anchor |
| O-EX | exhaustive evaluation in C | oracle, and the enumeration baseline |

The archive's statement that a classical method beating the assertion would show an incomplete repertoire is recorded as the archive's interpretive rule. 003A reports the measured figures and leaves interpretation to the reader and the author.

### 5.2 Instance families

| Family | Satisfiable | Source | Sizes |
|---|---|---|---|
| F1 disjoint positive | yes | RLT-RL-002 | m = 1 … 8 (A-COMP), to 64 elsewhere |
| F2 F1 with random signs and labels | yes | RLT-RL-002 generator | m = 1 … 8, 20 seeds each |
| F3 overlapping chain | yes | RLT-RL-002 | m = 1 … 12 |
| F4 random 3-SAT, densities 1–8 | both | archive generator and an independent generator | n = 10 … 40 |
| F5 random 3-SAT, density 10 | unsatisfiable with high probability; each verdict checked | independent | n = 10 … 40 |
| F6 planted | yes | archive generator | as the archive |
| F7 the three committed instances | yes | archive, fingerprint-checked | as committed |
| F8 Tseitin: Möbius ladder, prism, random 3-regular | no | archive and RLT-RL-002 generators | V = 6 … 40 |
| F9 pigeonhole PHP(h+1, h), split to width 3 by standard extension variables | no | generated here | h = 2 … 7 |
| F10 **late selector**: an unsatisfiable core G from F8 or F9, each clause extended by a selector literal s and split to width 3; s last in the order | yes, exactly when s holds | generated here | as G |
| F11 unique model: a planted assignment with clauses added until it is the sole model | yes | generated here | n = 10 … 24 |
| F12 order adversary: F1 with clause supports interleaved so every clause is determined at depth ≥ n − 2 in natural order | yes | generated here | m = 1 … 8 |
| F13 subset-sum: the archive's assertions, the worked assertion scaled by 2^b, and ceiling-reaching assertions | both | pvnp generators and RLT-RL-002 | as the archive; b = 0 … 256 |

Every generator is committed with its seeds before any measurement. Unsatisfiable verdicts above the oracle range are certified by DRAT proofs checked with a pinned `drat-trim`.

### 5.3 Oracles

| Oracle | Scope | Checks |
|---|---|---|
| O-EX | n ≤ 24 | decision, exact count, exact model set; every A-COMP family is an exact disjoint cover |
| DRAT | every unsatisfiable verdict | proof accepted by `drat-trim` |
| Two-method agreement | n > 24 | O-SAT and O-CNT or O-BDD agree on decision and, where both finish, on count |

### 5.4 Instrument controls

| ID | Control | Expected |
|---|---|---|
| K-1 | the three A-4 mutants of RLT-RL-002, which enumerate 2^n inside `compose` | M-PY and M-C each charge at least 2^n operations |
| K-2 | a function with a known operation count | both meters report it exactly |
| K-3 | M-C against M-PY on every instance both finish | identical outputs and call counts; a mismatch voids that instance's M-C figures |
| K-4 | a large integer operation at 64, 6,400 and 640,000 bits | logarithmic charges 1, 100, 10,000 |
| K-5 | a container copy of known length inside an instrumented function | counted in T and in C |
| K-6 | upstream byte check after every run | identical to pins |
| K-7 | a registered result swapped for a wrong one in one evidence file | the 003A replay reports DIFFERENT at that file |

## 6. Finite verification and Lean's foundations

- **What 003A verifies.** Every quantity in §4 is a property of a finite instance computed by an executable program and checked by a finite oracle (O-EX, DRAT, two-method agreement). These checks rest on the finite instances, the stated programs and their pinned interpreters and compilers.
- **What 003A cites from Lean.** `cover_bound`, `ce3`, `l1`, `l3_*` of RLT-RL-002 are theorems of Lean 4.37.0-rc1 with Mathlib, using `Nat` and the axioms 001C and 001E list. They hold for every m inside that type theory.
- **How the two are kept apart.** Every reported row names its basis: FINITE (a program and oracle on stated instances) or LEAN (a kernel-checked theorem with its commitments). Agreement of Lean, OxiLean and Nanoda is reported as one foundation checked three times, and makes no statement about independence from infinity. A finite measurement of a Lean theorem's instance is reported as consistency with it on that instance.
- **New proofs.** None is required for acceptance. Any Lean or RLT proof added later is registered first by amendment, with its commitments reported by the 001E reporter v2.

## 7. Specifications requested from the author

These are the parts of the proposed boundary construction 003A needs from David Swanagon. 003A builds none of them. Every test that depends on one is reported BLOCKED until he supplies it; the tests run on the archives as published meanwhile.

| ID | Item needed | Where the archive points to it | 003A meanwhile |
|---|---|---|---|
| S-1 | The cost model for the descent: which operations of `compose` and `produce` a resolution is charged for, given the archive's reading of Theorem 15.1 that obtaining an address is charged nothing | `conventions.py`, `compose` docstring | charges every operation under both RAM conventions; archive figures beside |
| S-2 | The rule for asserting the order of mediation | `compose`: stated as the open question the archive poses | measures the six registered orders |
| S-3 | Which further relations ("better boundaries") are asserted, and how each is computed from the assertion before resolution, with its cost | 3SAT README §1; pvnp D.7 criterion | measures the clause boundaries alone |
| S-4 | Whether the composed boundary is the flat lighthouse family or a shared structure, and if shared, the sharing rule | `compose` returns a flat frozenset; primitive I-R1 describes reference sharing | measures the flat family; O-BDD is our own shared comparator and is labelled ours |
| S-5 | The intended readings of count and i-th model: from production, from lighthouses, or from another object | F, I use `produce`; S uses lighthouses | measures all present readings |
| S-6 | The binary operation that composes two boundaries into one, with its input and output sizes, as an operation on boundaries | 3SAT README §1, "one mediation per depth" | measures composition as implemented |
| S-7 | The representation of magnitudes in pvnp (unary constitution or positional) and the cost of a level of magnitude | pvnp `conventions.py`, D's term projection | measures as implemented |
| S-8 | The manuscripts and theorem numbers blocked since RLT-RL-002 | D-1, D-2, D-4 | stays BLOCKED |

A request letter for S-1 to S-8, paraphrasing his question and quoting none of his correspondence, is drafted with the implementation and sent only on your approval.

## 8. Resource limits

| Limit | Value |
|---|---|
| machine | one 2-core cloud machine for development; independent VPS for acceptance |
| memory | 4 GiB address-space cap per process, as RLT-RL-002 Amendment 002 |
| time | 600 s per method per instance; 12 h for the full developer run |
| A-COMP | m ≤ 8 on F1/F2; n ≤ 30 elsewhere; beyond that BOUNDED |
| O-EX | n ≤ 24 |
| M-PY tracing | instances whose untraced run finishes within 60 s |
| evidence | at most 2 GB, sealed with SHA-256; raw counts kept for every run |
| outcome classes | PASS, DETECTED, CRASH, TIMEOUT, OOM, OTHER, as RLT-RL-002 Amendment 002 |

A run that reaches a limit is reported with its class and the sizes it reached. Growth beyond the sizes run is left unstated.

## 9. Acceptance criteria

1. Inventory items I-S1 … I-R3 each confirmed or corrected from instrumentation.
2. H-1 … H-14 each CONFIRMED, REFUTED, BLOCKED or BOUNDED, with raw counts kept.
3. Every method of §5.1 has figures on all six dimensions under both conventions, for every family and size run, with archive figures beside in the archive's units.
4. K-1 … K-7 hold. Any meter failing a control has its figures withdrawn.
5. Every instance's answer agrees with its oracle; every unsatisfiable verdict has a checked DRAT proof.
6. Every row names its basis, FINITE or LEAN (§6).
7. Every item depending on S-1 … S-8 is marked BLOCKED, with what it awaits.
8. Upstream archives byte-identical to pins; earlier InfinityTwo folders pass the seal.
9. A `reproduce.sh` replays every result on machine-independent fields, and an independent VPS run reports SAME before acceptance.
10. Public files contain paraphrase only; the ACCEPT-002 quotation scan passes on the branch.

## 10. Deliverables after approval

`RLT-RL-003A/` gains, in order and in separate commits: generators and seeds; the bookkeeping rule; meters M-PY and M-C with K-1 … K-7; measurements; `RESULTS.md`; `reproduce.sh`; `SHA256SUMS`. Each commit leaves this registration unchanged. Changes to what is registered here come only by a dated amendment, committed before the work it governs.

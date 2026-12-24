# RLT-RL-003A — Amendment 001

2026-12-24. Registered after approval of [REGISTRATION.md](REGISTRATION.md) (`9f5ef0a`) and **before any registered measurement**. It governs every measurement of 003A. Where it and the registration differ, this amendment holds; the registration text stays unchanged, and every registered prediction it replaces is still reported, with its outcome.

**Disclosure.** Two pre-registration checks were run while this amendment was drafted, on instances outside every registered family:
- `resolution.boundaries` on four single clauses (§1);
- `composition.compose` on the F10a construction for k = 4, 6, 8 with the selector first and last (§2).

Their outputs are quoted in §1 and §2. The registered measurement repeats both on the registered families.

## 1. H-1: normalized clauses

**Observed in the pre-registration check.** `boundaries` returns `(7, 0)` for both `[(1,1),(2,1),(3,1)]` and `[(3,1),(1,1),(2,1)]`. It raises `AssertionError` on a repeated literal `[(1,1),(1,1),(2,1)]` and on a tautology `[(1,1),(1,-1),(2,1)]`.

**Definitions.**
- A clause is **normalized** when its literals sit on distinct variables, so it has no repeated literal and no complementary pair, and its literals are sorted by variable.
- A CNF is a list of clauses. The order of the list and repeated clauses are kept.

**H-1′ (replaces H-1).**

| ID | Prediction |
|---|---|
| H-1′a | On lists of normalized clauses, `boundaries` is injective, and its image is exactly the lists of pairs (mask, value) with mask ≠ 0 and value ⊆ mask. The inverse runs in km steps. Tested exhaustively over every normalized clause on n ≤ 5 of width 1 to 3, and on every registered instance |
| H-1′b | Literal order is lost: every permutation of a clause's literals gives the same pair |
| H-1′c | A clause with a repeated literal, or with a complementary pair, raises `AssertionError`. A repeated **clause** is kept as a repeated pair |
| H-1′d | Size, as registered: stored payload between m·n̄/8 and 2·m·n̄/8 bytes, n̄ the mean highest variable index; measured with `sys.getsizeof` on the integers and reported with object overhead apart |

Every generator in §5 emits normalized clauses only. Each instance is checked for normalization when loaded, and the check is recorded.

## 2. F10: the selector families, verified

**What the pre-registration check showed.**

| Core size k | Selector last: cubes returned | Selector first: cubes returned |
|---:|---:|---:|
| 4 | 16 | 1 |
| 6 | 64 | 1 |
| 8 | 256 | 1 |

With the selector last, `compose` splits every core variable before any clause is determined, and returns one cube per core assignment. The registered sub-prediction of H-4, "one or two cubes" with the selector last, is therefore **expected to fail**. It stays registered and is reported with its outcome.

**F10, as now defined.** Both selector positions are measured.

| Variant | Construction | Width | Auxiliary variables |
|---|---|---|---|
| F10a | an unsatisfiable 2-CNF core G over x₁…x_k (x₁ ∨ x_k), (x₁ ∨ ¬x_k), (¬x_k ∨ ¬x₁), (¬x_i ∨ x_{i+1}) for i < k; each clause extended by selector s | exactly 3 | none |
| F10b | an unsatisfiable width-3 core G (F8 Tseitin at V = 6, 8; F5 instances at n = 10, 12, certified unsatisfiable); each clause C = (a ∨ b ∨ c) becomes (a ∨ b ∨ y_C) and (¬y_C ∨ c ∨ s) | exactly 3 | one y_C per clause |

**Verified properties.** These are checked by the oracle on every instance with n ≤ 24, and reported as measured:
- G is unsatisfiable;
- every model has s true;
- the **projected model count**, onto G's variables and s, is 2^k;
- the **full model count**, over every variable including the y_C, is reported separately. For F10b it is predicted to exceed the projected count and is registered with no value.

**Orders.** `sel-first` puts s at depth 0, then G's variables in natural order, then auxiliaries. `sel-last` puts s at the last depth.

**H-4′ (adds to H-4).**

| ID | Prediction |
|---|---|
| H-4′a | F10a, `sel-first`: exactly one cube, of radius k. `compose` makes at least as many calls as its ordered backtracking tree has on G with s false, which is at least 2 |
| H-4′b | F10a, `sel-last`: exactly 2^k cubes, each of radius 0 |
| H-4′c | F10b: more than one cube in both orders; values measured, no value predicted |

Every cube count is reported over the full variable set. Projected and full model counts are never merged.

## 3. Cost tiers

Every cost figure carries one of four tiers. Figures of different tiers are never added and never compared as if they were one measure.

| Tier | What it is | Source |
|---|---|---|
| MODEL-UNIT | abstract unit-cost RAM charge: one per source-level operation of a registered kind | M-C counters; M-PY call and operation counts |
| MODEL-LOG | abstract logarithmic-cost RAM charge, after Cook and Reckhow 1973: an operation on operands x, y is charged ℓ(x) + ℓ(y), with ℓ(x) = max(1, ⌈log₂(\|x\| + 1)⌉) | M-C counters; M-PY through an instrumented integer type (§3.1) |
| MODEL-WORD | abstract 64-bit word-RAM charge: an operation on b-bit operands is charged ⌈b/64⌉ | M-C counters |
| MEASURED | observed execution: process CPU time, wall time, peak resident memory from the kernel, and, where `perf_event_open` is permitted, user-space instructions retired | the operating system |

**Rules.**
- MODEL tiers are charges that a registered rule assigns to operations in source code. They describe an abstract machine. They are reported as models, and never as observed hardware cost.
- MEASURED figures describe one machine, one interpreter and one build, named in each record.
- Instructions retired are reported where the kernel permits user-space counting. Elsewhere the field reads NOT_AVAILABLE.
- The registration's single "logarithmic" convention, defined there as ⌈bits/64⌉, is renamed MODEL-WORD. MODEL-LOG is the Cook–Reckhow measure above.
- M-C represents masks as ⌈n/64⌉ words. Its MODEL-WORD charge for a mask operation is therefore ⌈n/64⌉, which may exceed the bit length of the Python integer the upstream code holds. The difference is reported.

### 3.1 The instrumented integer for M-PY

`CInt`, a subclass of `int`, is used for pvnp magnitudes. Its arithmetic and comparison methods charge MODEL-UNIT 1 and MODEL-LOG ℓ(x) + ℓ(y), and return `CInt`. It enters the upstream functions only as input values.
- **Control K-8.** Every upstream function run with `CInt` inputs gives output equal to the run with `int` inputs. If the outputs differ, that run's charges are withdrawn.
- **Coverage.** Operations inside C-level built-ins on `CInt` values are charged when they dispatch to `CInt` methods. Operations on plain integers that the function creates itself, such as `len` results, are outside `CInt`'s reach. The report lists them as uncharged.

## 4. Equivalent tasks

Methods are compared only on the same task.

| Task | Definition |
|---|---|
| DECIDE | output SAT with one full assignment that satisfies every clause, or UNSAT |
| COUNT | the exact number of full assignments over the instance's n variables that satisfy every clause |
| COUNT-PROJ | for F10: the number of assignments to the named projection variables that extend to a model |
| ENUM | write every model, each as n symbols, in any order, each once |
| NTH-CANON(i) | the model of 0-based rank i in **lexicographic order of the word x₁x₂…x_n, with F before T**; i ∈ {0, ⌊N/2⌋, N − 1}, N the model count |
| NTH-NATIVE(i) | the i-th model in a method's own order. Used only for `produce_nth`, and never compared with NTH-CANON |

**Support class**, recorded for each method and task:
- **NATIVE**: the method answers the task itself.
- **VIA_ENUM**: the method's only route to the task is enumeration. Its ENUM cost is charged, and the answer is taken from the list.
- **NOT_APPLICABLE**: the method does not answer the task. No cost is entered, and no zero appears.

| Method | DECIDE | COUNT | COUNT-PROJ | ENUM | NTH-CANON | NTH-NATIVE |
|---|---|---|---|---|---|---|
| A-COMP, natural order | NATIVE | NATIVE | NOT_APPLICABLE | NATIVE | NATIVE (cubes are order prefixes) | NOT_APPLICABLE |
| A-COMP, other orders | NATIVE | NATIVE | NOT_APPLICABLE | NATIVE | NOT_APPLICABLE | NOT_APPLICABLE |
| A-PROD | NATIVE (`produce_first`) | NATIVE (`produce_count`) | NOT_APPLICABLE | NATIVE | NOT_APPLICABLE | NATIVE (`produce_nth`) |
| A-CL, each of four | VIA_ENUM | VIA_ENUM | NOT_APPLICABLE | NATIVE | NOT_APPLICABLE | NOT_APPLICABLE |
| O-CE1 | NATIVE | NATIVE | NOT_APPLICABLE | NATIVE | NOT_APPLICABLE | NOT_APPLICABLE |
| O-BDD | NATIVE | NATIVE | NOT_APPLICABLE | NATIVE | NATIVE | NOT_APPLICABLE |
| O-DPLL | NATIVE | NATIVE | NOT_APPLICABLE | NATIVE | NOT_APPLICABLE | NATIVE |
| O-SAT | NATIVE | NOT_APPLICABLE | NOT_APPLICABLE | NOT_APPLICABLE | NOT_APPLICABLE | NOT_APPLICABLE |
| O-CNT | NOT_APPLICABLE | NATIVE | NOT_APPLICABLE | NOT_APPLICABLE | NOT_APPLICABLE | NOT_APPLICABLE |
| O-EX | NATIVE | NATIVE | NATIVE | NATIVE | NATIVE | NOT_APPLICABLE |

Construction and reading are reported as separate rows. A task cost from a stored representation is the reading alone; the composite cost is construction plus reading, written as two numbers.

## 5. Memory: peak live and cumulative

| Quantity | Instrument |
|---|---|
| peak live Python heap | `tracemalloc` peak, in a run of its own |
| cumulative allocation volume | an `LD_PRELOAD` shim counting bytes and calls of `malloc`, `calloc` and `realloc`, with `PYTHONMALLOC=malloc` so that small objects reach it. It runs separately from `tracemalloc` |
| peak resident memory | `ru_maxrss` of the child process |
| M-C | explicit counters: peak live bytes and cumulative bytes of its own allocations |

- `tracemalloc` figures are reported as peak live only.
- Shim figures are reported as cumulative allocation only. They include the interpreter's own allocations, and the shim's start-up baseline, measured on an empty run, is reported beside them.
- **Control K-9.** A C program that allocates a known volume. The shim reports it exactly.

## 6. Certification

| Answer | Certificate |
|---|---|
| SAT | the witness is evaluated against every clause by an independent checker, `check_model.c`, which shares no code with any method |
| UNSAT | a DRAT proof from the pinned CaDiCaL, checked by the pinned `drat-trim`. The certificate is attached to the instance and certifies every method's UNSAT answer on it |
| COUNT, ENUM, NTH-CANON | certified only by O-EX, where n ≤ 24 |

- Above n = 24, counts and enumerations are reported as **AGREEMENT** among the methods that finished, with their names. Agreement is never reported as certification.
- An answer that fails its certificate is a negative finding. It is kept, and is reported for that method.

**Pins.** CaDiCaL `rel-2.1.3` (`f13d74439a5b5c963ac5b02d05ce93a8098018b8`); drat-trim `2e3b2dc0ecf938addbd779d42877b6ed69d9a985`. Both are built from source with the compiler named in the evidence. The registration's PySAT route is dropped: the solver is called as a binary.

## 7. Finite statements only

Every outcome of 003A is a statement about the instances and sizes run. The registration's asymptotic wording is replaced as follows:

| ID | Registered wording | Amended wording |
|---|---|---|
| H-6 | Θ(n² · m) boundary tests | on every instance run, the number of boundary tests made by `order_closing` equals Σ_{steps} (remaining contents × m), counted exactly |
| H-7 | Θ(n · m) context | peak summed container elements of `produce`, measured, reported against n · m on the sizes run |
| H-9 | at least the model count | on every instance run, `produce_count` emits exactly one model per model |
| H-10 | grows at least linearly in i | on every instance run, `produce_nth(i)` performs at least i emissions; O(…) figures replaced by exact counts |
| H-11 | at least (count) · n symbols | on every instance run, every ENUM writes exactly (count) · n symbols |
| H-13 | Θ(n · 2^n) | on every assertion run, occupancy entries equal 2^n exactly, and peak storage is reported against n · 2^n |
| H-14 | linear in b | on the b run, MODEL-LOG charges are reported with their fitted slope; no growth is claimed beyond the largest b run |
| F12 | clauses determined at depth ≥ n − 2 | clause i on (x_i, x_{i+m}, x_{i+2m}), determined at depth 2m + i in natural order; corrected before measurement |

- A fitted curve is reported as a description of the points run, with its residuals.
- The Lean theorems cited from RLT-RL-002 keep their basis LEAN (registration §6).
- 003A adds no general proof. Any later proof is registered separately, before the work.

## 8. Limits and sizes

| Change | Value |
|---|---|
| time per method per instance | 300 s, lowered from 600 s; a series stops at its first TIMEOUT or OOM and reports BOUNDED with the sizes reached |
| M-PY tracing (`setprofile`, `tracemalloc`, shim) | runs only where the untraced run finished within 60 s, as registered |
| F2 | 20 seeds, m = 1 … 8 in M-C; M-PY to m = 6 |
| F4, F5 | n ∈ {10, 16, 20, 24, 30, 40}; F4 densities {1, 2, 4, 4.26, 6, 8}; two seeds each |
| F8 | archive Möbius ladder and RLT-RL-002 prism and random 3-regular, V ∈ {6, 8, 10, 12, 16, 20}; O-SAT and O-CNT also at V = 30, 40 |
| F9 | h = 2 … 5 for every method; h = 6, 7 for O-SAT and O-BDD |
| F11 | n ∈ {10, 14, 18, 22, 24} |
| F13 | b = 0 … 256 in steps of 8 for the structural reading; unary paths stop at their first limit |

## 9. Added controls

| ID | Control | Expected |
|---|---|---|
| K-8 | `CInt` against `int` inputs (§3.1) | identical outputs |
| K-9 | the shim on a known allocation (§5) | exact |
| K-10 | `check_model.c` on a known non-model | rejects it |
| K-11 | `drat-trim` on a corrupted proof of a registered UNSAT instance | rejects it |
| K-12 | the normalization check on a clause with a repeated literal | rejects it |

The other acceptance criteria stand, with certification read as §6 defines it.

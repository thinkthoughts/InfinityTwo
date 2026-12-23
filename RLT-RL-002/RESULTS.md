# RLT-RL-002A and 002B — Results

2026-12-22. Developer evidence, **held for independent VPS acceptance**. Registration `b2b4fe2` and Amendment 001 `50fdcba` were committed before any measurement. Mutants were registered at `afe3735`, with two later re-registrations recorded in `3b5536f` and `82043b0`. Exploratory results added after the registration are labelled **E-1**.

Every result below concerns the instance families and sizes stated. Nothing here bears on P versus NP.

## 002A — Reproduction

### Replay against the published logs

| Archive | Programs | Result |
|---|---:|---|
| pvnp | 5 | 5 IDENTICAL |
| 3SAT | 18 | 17 IDENTICAL; Q_benchmark EQUIVALENT, its 13 differing lines are wall-clock seconds only; H_mutation_audit took 23 minutes and replayed identically |
| primitive A–N | 14 | 12 IDENTICAL; K and N DIFFERENT (below) |
| primitive O | 1 | NOT_RUN: the draft PDF it reads is absent from the archive |

Environment: Python 3.13.18. The primitive archive needs sympy, mpmath and numpy, with versions unstated, so two environments were run. Upstream files were unchanged after every run.

**Primitive K and N.**

| | numpy 2.5.5 (newest) | numpy 2.4.4 |
|---|---|---|
| K.4 residual | 1.2e-15, log 1.3e-15 | 1.6e-15 |
| N.3 residual | **3e-03: the check FAILS** | 1e-15, log 8e-16: passes |

The N.3 failure is numerical, and the claim it tests holds exactly:

- Closure holds in exact rational arithmetic: rank 21 before and after appending the transformed rows.
- The check computes `numpy.linalg.pinv` with its default cutoff, 1e-15 of the largest singular value.
- Under numpy 2.5.5, a singular value that is zero in exact arithmetic comes out as 2.6e-14, above that cutoff, and is inverted.
- numpy 2.1.3, 2.3.5 and 2.4.4 reproduce the published value.
- A cutoff of 1e-9 gives about 1e-15 in every version tried.

[evidence/numpy-n3/n3.txt](evidence/numpy-n3/n3.txt)

The log extractor needed one fix, recorded as such: in Appendix A's log the terminal wrapped the command line onto a second line.

### The archives' safeguards

| ID | Hypothesis | Result |
|---|---|---|
| A-1 | 3SAT H scores a protocol that only times out as "caught" | **confirmed**. Its unmodified `run_protocol` returned 124 after 60 s, which H counts as a detection |
| A-2 | a fault reaching only J, L or M escapes H.1 | **confirmed**. Corrupting unit propagation in `methods.py` passes all 8 matrix protocols and fails L |
| A-3 | H.4 compares 7 of the 18 logs | **confirmed** (A–G). T10 shows the consequence: a changed adversarial seed passes J and is visible only in the full log replay |
| A-4 | the "no enumeration" syntax check is name-based | **confirmed**. Enumerating 2^n addresses inside `compose` as `2 ** n`, as `1 << len(order)`, or through `globals()["read_" + "region"]` passes S |
| A-5 | L's import isolation reads import statements only | **confirmed**. `importlib.import_module("resol" + "ution")` passes |
| A-6 | primitive O.1 acyclicity cannot fail | **confirmed** with a three-item document containing the citation cycle 2.1 → 2.2 → 2.1: the forward edge is dropped and O.1 passes |
| EH-2 | without its document, Appendix O passes on a built-in graph | **confirmed**: 10 of 10, banner shown |
| A-7 | falsifiability statements | recorded as stated |
| A-8 | the 3SAT "Tseitin" family has polynomial resolution refutations | **confirmed**, in 002B below |

Two findings came up while testing. Neither was registered:

- **A-9.** No primitive script calls `sys.exit`. All 15 exit 0 whatever they print; the failing N.3 run exited 0.
- **A-10.** 11 of the primitive archive's 211 checks have the literal verdict `True` ([list](evidence/mutants/constant-checks.json)). Examples: the three "constitutional bounds" of N.2, and "Bare vertex is order unity" in H.3.

### Independent mutants

33 registry entries, 32 faults, each with a predicted outcome ([registry](mutants/mutants.json), [results](evidence/mutants/results.json)).

| | Count |
|---|---:|
| as predicted | 29 |
| prediction missed | 4 |
| anchor not unique, so not run; re-registered and run | 3 |

The four misses:

| Mutant | Fault | Predicted | Observed |
|---|---|---|---|
| T12 | the classical methods are undercharged their comparisons | caught by G | **not caught** |
| P03 | the exhaustive survey is undercharged | caught by C | **not caught** |
| P04 | pvnp `D_boundary.exhausts` broken | caught | not caught: the function is never called |
| P10b | common-stratifier search skips candidates | not caught | caught by D |

T12 and P03 matter for 002B. In both archives the classical methods' operation counts are printed and compared in prose, but no protocol checks them. They can change without any check failing.

### RLT-RV workspace

The replay is registered as an RLT-RV workspace at the accepted SDK pin `59a69fb`. It has 37 requirements, one per program. The author's published logs are the submission; the independent checks are replays from pinned archive snapshots stored as workspace assets. Requirements digest `426b8335…`, checks digest `dcb1645d…`. Both were passed independently to `reconcile`, which bound them.

| Reconciliation | Count |
|---|---:|
| VERIFIED_PASS | 35 |
| CONTRADICTORY: the published log claims a pass and the independent replay differs | 2: primitive K and N |

Overall **INCOMPLETE**, by gate G4, which requires every mandatory requirement to be VERIFIED_PASS. This environment has numpy 2.5.5. [evidence/workspace/](evidence/workspace/)

## 002B — Computational cost

Composition is measured by profiling calls into the unmodified `composition.py`. Its source digest is `c6d8efe7…`.

### B-1: the registered prediction

| m | n | Assertion | Regions | 3·7^(m−1) | `held` | Returned family | CPU |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 3 | 7 | 3 | 3 | 4 | 18 bits | 0.004 s |
| 2 | 6 | 13 | 21 | 21 | 7 | 252 bits | 0.004 s |
| 3 | 9 | 19 | 147 | 147 | 10 | 2.6 kbit | 0.01 s |
| 4 | 12 | 25 | 1,029 | 1,029 | 13 | 24.7 kbit / 0.2 MB | 0.10 s |
| 5 | 15 | 31 | 7,203 | 7,203 | 16 | 216 kbit / 1.1 MB | 0.7 s |
| 6 | 18 | 37 | 50,421 | 50,421 | 19 | 1.8 Mbit / 8.2 MB | 5.9 s |
| 7 | 21 | 43 | 352,947 | 352,947 | 22 | 14.8 Mbit / 59 MB | 12 s |
| 8 | 24 | 49 | 2,470,629 | 2,470,629 | 25 | 119 Mbit / 431 MB | 117 s |

- The registered table reproduces exactly, and continues to m = 8.
- Every region was checked against exhaustive evaluation: the regions are disjoint, each satisfies every clause, and together they hold all models.
- `held` is the depth of one path. The returned family is what is kept: 431 MB at m = 8.
- Profiling, m ≤ 6, gives the composition 3.19 million unit operations and 57.4 million bit operations at m = 6. The archive leaves these uncounted.

### B-3: order-independent floor — proved

**Theorem `cover_bound`.** Take m disjoint positive three-literal clauses, and any finite family of cubes in which every clause holds at every point of every cube and every model lies in some cube. Then 7^m ≤ |family| · 4^m.

- No variable order and no disjointness is assumed.
- Proved in Lean 4.37.0-rc1 with Mathlib: [lean/CoverBound.lean](lean/CoverBound.lean). It uses the three standard axioms and Lean's `Nat`, as 001C describes.
- Export (5,040 records) accepted by OxiLean, pinned Nanoda and patched Nanoda. With the main proof exchanged for another's, all three reject exactly that record.
- OxiLean first refused the 27-case `decide` lemma as over its resource budget, so the lemma was rewritten as a structured proof. No statement changed.

The link between the theorem's cubes and `compose`'s regions is tested, not proved: every region checked in B-1, B-4 and B-10 is such a cube.

### B-4: other orders (m = 6)

| Order | Regions |
|---|---:|
| natural, `order_closing`, reversed | 50,421 |
| random permutations, seeds 1–3 | 30,499 – 38,094 |
| clause-interleaved | 29,595 |
| floor ⌈(7/4)^6⌉ | 29 |

The archive's own `order_closing` produces the same family as natural order on this instance.

### B-5 to B-8: the same family, other tasks and methods

| Task | Method | Unit cost | Bit cost |
|---|---|---|---|
| decide | all-true witness | 6m | — |
| count | product rule | m multiplications | Θ(m²); 17,076 at m = 64 |
| count | ordered decision diagram | 12m + 1 | 57,814 at m = 64 |
| represent | ordered decision diagram | **3m + 2 nodes**, exactly, for every m to 64 | — |
| build the diagram | conjunction clause by clause | grows about 4× per doubling of m: Θ(m²) in this implementation | — |
| enumerate | any | at least 7^m · n output symbols | — |
| enumerate | composition, m = 6 | 3.19 M operations for 2.12 M output symbols | — |

### B-9: Tseitin formulas

Amendment 001 restricted lower bounds to graphs whose expansion e(G) is computed exactly.

**Measured.** At every size where exhaustive computation is feasible, up to 20 vertices, e(G) is 3, 4 or 5: for the archive's Möbius ladders, for prisms, and for random 3-regular graphs. The resulting floors, at most 2 leaves, certify nothing at these sizes. No exponential lower bound is claimed.

Natural-order descent sizes:

| Family | 6 vertices | 20 vertices |
|---|---:|---:|
| Möbius ladder (the archive's) | 75 | 24,571 |
| prism | 67 | 23,547 |
| random 3-regular | 195 (8 vertices) | 33,107 |

**A-8.** The archive's own Tseitin clauses, taken from its generator, have resolution refutations by rung-by-rung variable elimination. Every step was checked independently.

| Vertices | 6 | 20 | 40 |
|---|---:|---:|---:|
| Resolution steps | 79 | 639 | 1,439 |

That is exactly 40 steps per added vertex. The 3SAT README calls this family the one "on which resolution is provably exponential"; for these graphs the refutations found are linear.

### B-10: other families

[Measured](evidence/cost/measurements.jsonl) with no value predicted. These cover signed and relabelled disjoint clauses, overlapping chains, and random 3-SAT at densities 1 to 6. Every region family was checked against exhaustion.

### E-1, exploratory: a construction that avoids the factor 7

A descent of my own splits only on a free variable of a clause not yet satisfied. Every family was checked as an exact disjoint cover.

| Family | Regions | At m = 6 |
|---|---|---:|
| disjoint, signed | exactly 3^m | 729, against the archive's 50,421 |
| chain | 239 | — |

It remains above the floor of `cover_bound`.

## Answer to the registered question

On the disjoint family, the growth of the composed family breaks down as follows:

- **Inherent to a flat list of cubes:** at least (7/4)^m regions, in any variable order. Proved.
- **Specific to the implementation, beyond that.** `compose` keeps splitting the variables of clauses already satisfied, which gives 7 regions per clause. Splitting only unsatisfied clauses gives 3 per clause.
- **Avoidable for deciding and counting** by sharing: a decision diagram of 3m + 2 nodes, or the product rule. Both cost O(m) unit operations, and Θ(m²) bit operations where the counts appear.
- **Inherent to the task for enumeration:** every method writes 7^m · n symbols. The composition is within a constant factor of that output.

## Not done in this stage

| Item | State |
|---|---|
| L-1: 3·7^(m−1) for a Lean model of `compose` | not started; holds in measurement for m ≤ 8 |
| L-3: decision-diagram size 3m + 2 in Lean | not started; holds in measurement for m ≤ 64 |
| mapping archive claims to theorem numbers | **BLOCKED**: manuscripts D-1 and D-4 |
| primitive Appendix O replay | **NOT_RUN**: draft D-2 |

## Limits

- One cloud machine: 2 cores, 8 GB, Python 3.13.
- **3SAT Appendix H and memory.** During each of the two full runs of H, the kernel killed a Python process at about 6 GB. H's matrix scores any non-zero exit as "caught", so a fault protocol killed for memory counts as a detection, just as a timeout does (A-1). H's output matched its log both times. Which fault's protocol was killed is unidentified.
- Unit-cost figures count calls weighted by a static operation count per function. They are an accounting model, reported beside the archive's own measures and never merged with them.
- Tseitin sizes are small, so the lower-bound machinery of Amendment 001 has nothing to certify. The A-8 refutations are upper bounds.
- The OxiLean and Nanoda executables are this machine's builds from the registered sources. Their digests differ from the VPS-accepted builds (Amendment 001 §2).

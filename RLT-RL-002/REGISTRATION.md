# RLT-RL-002A and 002B — Reproduction and computational cost: registration

2026-12-22. **Registration only.** No upstream script has been run, and no cost has been measured. Implementation starts on approval.

Three archives of David Swanagon's Relational Lysis are under test: the primitive architecture, the subset-sum paper (`pvnp`) and the 3-SAT paper (`3SAT`). Their files are read from the pins below and never changed. Reproduction, mathematical verification and cost comparison are reported as three separate things.

## Pins

| Item | Pin | Use |
|---|---|---|
| relational-lysis-primitive | `cded662d138f7c1e62d37df9da932cbfbdb7a03a` | read only |
| 3SAT | `348d7a258546cbcd83fa00bd0e8013d37cedd1d5` | read only |
| pvnp | `1c6810de094eb55497c94e315417175d88ae46fa` | read only |
| InfinityTwo, accepted 001A–D2 | `e6cea62a198a6f485364864ce99bd822a8c86321` | base of this branch; unchanged |
| RLT | `6514e29a59e2805b7feded176763318afe05b1d5` | read only; kernel and axiom sets unchanged |
| RLT-RV, accepted SDK 0.4.0+sdk004c | `59a69fb58921a924491b4fefa4c448f4a4f4c8ed` | workspaces: registration, reconciliation, replay |
| RLT-RV, 001A–D2 reader | `5b8a95e3541be478cee18e3a52305681daa41641` | export reading and engine adapters, as accepted |
| OxiLean | source `906967a9…`, executable `f6b54318…` | replay |
| Nanoda | `7aa17cf6…`, pinned and patched-candidate harnesses | replay; patched as sensitivity only |
| Lean | 4.37.0-rc1 (`0b77e129…`) | proofs and exports |

Lean, OxiLean and Nanoda implement one type theory, with the commitments 001C lists. Agreement among them counts as one foundation checked three times.

**Standing limit.** Bounded experiments on finite instance families are reported as measurements of those families. Nothing in this work is presented as bearing on P versus NP or any other open problem.

## 002A — Independent reproduction

### Replay

Each script runs from a clean copy at its pin, as an ordinary user, with fixed environment, and its output is compared with the published log.

| Verdict | Meaning |
|---|---|
| IDENTICAL | byte-identical to the log's output |
| EQUIVALENT | differs only in lines a registered rule names, such as paths, timings or package versions |
| DIFFERENT | any other difference; the first one is reported |
| NOT_RUN | a declared input is missing, such as the primitive draft PDF for Appendix O |
| FAILED | non-zero exit |

Archive specifics:

- **3SAT, 18 programs; pvnp, 5 programs.** Logs are program output. Python standard library only.
- **Primitive, 15 programs.** Each log is the script's text followed by a terminal session; the session part is compared. Needs sympy, mpmath, numpy, pdfplumber, pinned by 002A since the archive leaves versions open. Appendix O needs a document the archive lacks.

### Audit of the archives' own safeguards

| ID | Item | Registered hypothesis | Test |
|---|---|---|---|
| A-1 | 3SAT H.1 fault matrix | a protocol stopped by its 60-second timeout returns 124 and is scored "caught" | a fault that only slows a protocol; predicted: scored caught |
| A-2 | H.1 coverage | J, L and M are outside the matrix (the archive says why); a fault reaching only their code is undetected by H.1 | a fault in a path only J, L or M exercise; predicted: no matrix protocol fails |
| A-3 | H.4 log fidelity | compares seven of the eighteen logs (A–G) with fresh runs | read and confirm; 002A's replay covers all eighteen |
| A-4 | S, syntax-tree check of the composition | name-based: it bans named helpers and the literal `1 << n` | three mutants that enumerate through `2 ** n`, `1 << len(order)` and a renamed helper; predicted: all three pass the check |
| A-5 | L, import isolation of the classical methods | checks import statements only | a mutant reaching `resolution` through `importlib`; predicted: passes |
| A-6 | Primitive O.1, acyclicity | BY_CONSTRUCTION, as 001E EH-1 | shared with 001E |
| A-7 | Falsifiability statements | each README names failure modes; both companion READMEs also state that a classical method beating the assertion would show the repertoire incomplete, not the framework wrong | recorded as stated; reported results say which criteria a measurement can bear on |

Every mutant runs on a scratch copy. Each mutant has a predicted outcome; an independent mutant set (at least ten per archive, registered with the implementation commit before any is run) adds to the archives' own 25 and their H.2b composition faults.

### Acceptance criteria, 002A

1. Every program of the three archives has a replay verdict, with reasons for anything other than IDENTICAL.
2. A-1 to A-7 each confirmed or refuted, with the mutant and its output kept.
3. Upstream files byte-identical to their pins after every run.
4. The replay is registered and reconciled as an RLT-RV workspace at `59a69fb`: the published logs as the submission, the replay as the independent result.

## 002B — Computational efficiency

### The registered prediction

From the unmodified `composition.compose` of 3SAT, on m disjoint positive three-literal clauses (x₁∨x₂∨x₃), (x₄∨x₅∨x₆), … in natural variable order:

| Variables | Clauses | Assertion cost | Composed regions |
|---:|---:|---:|---:|
| 3 | 1 | 7 | 3 |
| 6 | 2 | 13 | 21 |
| 9 | 3 | 19 | 147 |
| 12 | 4 | 25 | 1,029 |
| 15 | 5 | 31 | 7,203 |
| 18 | 6 | 37 | 50,421 |

**Status: prediction, not established result.** The columns fit n + 1 + 3m and 3 · 7^(m−1). The second is read from the code as follows, to be tested: the descent stops only when every clause is satisfied, so each clause before the last is expanded into all 7 of its satisfying assignments, and the last into 3 regions.

### What is measured

Each cost is counted separately, by instruments outside the upstream code (call and allocation tracing of an unmodified import). The archive's two units are kept and a third is added for comparisons:

| Cost | Measure |
|---|---|
| assertion | the archive's structural acts, n + 1 + km |
| composition | calls of the descent, sector checks, boundary comparisons; the archive leaves these uncounted by design and 002B counts them |
| decision | operations to answer satisfiable or not |
| counting | operations to give the number of models |
| enumeration | operations to list all models |
| output | symbols written |
| memory | peak allocated bytes, and the number of regions held in the returned family |
| bookkeeping | everything else, reported apart |

**Matched comparison.** Every method is charged in one convention, the archive's RAM elementary operations (Cook–Reckhow), applied to the composition as well. The archive's own figures are reported beside them, in its own units.

### Predictions, 002B

| ID | Prediction |
|---|---|
| B-1 | the table above, exactly, from the unmodified function |
| B-2 | 3 · 7^(m−1) regions for every m, proved for a Lean model of `compose`; the model is linked to the Python by differential testing for m ≤ 6 |
| B-3 | **lower bound for any order**: every region is a cube on which all clauses hold, so it fixes a literal of each clause and holds at most 4^m of the 7^m models; any exact disjoint cover by such cubes, in any variable order, has at least ⌈(7/4)^m⌉ regions (Lean proof) |
| B-4 | other orders, including the archive's `order_closing` and a clause-interleaved order, lie between B-3's bound and 3 · 7^(m−1); measured, no value predicted |
| B-5 | counting from the clauses by the product rule takes O(m) operations, and gives 7^m; deciding takes O(n), with all variables true as witness |
| B-6 | an ordered decision diagram in natural order has 3m + 2 nodes; counting and deciding from it are O(m) |
| B-7 | enumeration costs at least 7^m · n output symbols for every method; on this task the composition is within a constant factor of the output |
| B-8 | memory grows with the region count; the archive's `held` figure (at most n + 1) measures the depth of one path, and is reported as such |
| B-9 | **unsatisfiable families**: on Tseitin formulas the composition returns no region and its descent grows exponentially in n; a descent that stops only at falsified clauses is a tree-like resolution refutation, and Tseitin formulas need exponential tree-like refutations |
| B-10 | random 3-SAT (the archive's densities and seeds plus new seeds) and independently generated families: measured, no value predicted |

**Expected conclusion if B-1 to B-9 hold.** The growth comes from representing answers as a flat list of disjoint regions. It is inherent to that representation (B-3), avoidable for counting and deciding by sharing or decomposition (B-5, B-6), and inherent to the task for enumeration (B-7). This is the hypothesis under test; a failed prediction is reported as such.

### Adversarial and independent families

| Family | Source |
|---|---|
| disjoint positive clauses | the registered prediction |
| the same with random signs and random variable labels | generated here |
| overlapping chains (x₁∨x₂∨x₃), (x₃∨x₄∨x₅), … | generated here |
| random 3-SAT, densities 1 to 8 | archive generator and an independent generator |
| Tseitin formulas on 3-regular graphs | archive generator and an independent one |
| planted instances | archive generator |

Every model set is checked against exhaustive evaluation where n ≤ 24, and against the archive's committed sets where they exist.

### Proofs

| ID | Statement | Tool |
|---|---|---|
| L-1 | B-2 for the Lean model, every m | Lean; replayed by OxiLean and Nanoda |
| L-2 | B-3, every m | Lean; replayed |
| L-3 | B-6, every m | Lean; replayed |

All three use `Nat` and the commitments 001C lists; the report says so. The link between the Lean model and the Python function is evidence, not proof.

### Acceptance criteria, 002B

1. B-1 to B-9 each confirmed or refuted from the unmodified function, with raw counts kept.
2. L-1 to L-3 proved, exported, and accepted by all three engines.
3. Every method's figures in the matched convention, with the archive's own figures beside them.
4. Results stated for the families and sizes run, with no extrapolation.

## Resource estimates

| Task | Estimate |
|---|---|
| 3SAT replay, 17 programs | 5–15 minutes; Q and S largest |
| 3SAT H, mutation audit | 30–90 minutes: up to 25 faults × 8 protocols, 60-second cap each |
| pvnp replay | under 5 minutes |
| Independent mutants | 1–2 hours CPU |
| B-1 | seconds; 50,421 regions |
| Larger m | 3 · 7^(m−1) regions: m = 7 has 352,947, m = 8 has 2.5 million (about 1 GB in Python). **Stop rule: m ≤ 8** |
| Tseitin descent | grows exponentially; **stop rule: 10 CPU minutes per instance**, recorded as TIMEOUT |
| L-1 to L-3 | 1–2 days |
| Acceptance run | 2–3 hours on a 2-core VPS, mostly the mutation audit |

## Boundaries

Upstream archives unchanged; no upstream issue, PR or message. RLT, RLT-RV and 001A–D2 unchanged. Private correspondence stays out of these files. Each stage stops for review before any correction is proposed to the author.

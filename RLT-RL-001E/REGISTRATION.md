# RLT-RL-001E — Finite-model foundations: registration

2026-12-22. **Registration only.** Nothing below has been measured, implemented or proved. Implementation starts on approval.

## Aim

For the primitive architecture of Relational Lysis, and for RLT's own arithmetic, record three things separately:

- what each result **states** and **uses**;
- which foundational commitments it **needs**;
- whether a **finite-model theory** can carry the bounded results, and what happens at its edge.

The 001C vocabulary applies throughout: *granted* by a theory, *detected* in a statement or proof, *demonstrated* necessary or removable, otherwise UNDETERMINED.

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

## Dependencies

| ID | Dependency | State | Blocks |
|---|---|---|---|
| D-1 | The primitive-architecture manuscript, as published (Zenodo record 21496929) | **missing**: the archive ships scripts and logs only | E1, E2 |
| D-2 | The draft that Appendix O actually read (`DRAFT_Relational_Lysis_Full_Proof_Final_in Review.pdf`, named in its published log) | missing | E2 for Appendix O |
| D-3 | Python packages the primitive scripts import: sympy, mpmath, numpy, pdfplumber; versions unstated | to be pinned | E2 replay part |
| D-4 | 3SAT and pvnp manuscripts (Zenodo 23401824, 23305964) | missing | E2 entries citing them |

With D-1 absent, the archive itself names eight axiom numbers: 2.1 to 2.4, 4.1, and 5.1 to 5.3 (5.3 titled "Genesis Capacity"), plus Rendering Postulate R1. The census in the Appendix O log reports nine axioms and two postulates. The inventory below starts from these and completes from D-1.

## E1 — Inventory of the nine axioms and two rendering postulates

For each foundation: statement as published; where it is cited (manuscript and the three archives); which results rest on it according to the paper's own dependency graph; and a classification.

| Field | Values |
|---|---|
| explicit commitment | what the statement itself asserts |
| implicit commitment | what using it requires and leaves unstated, e.g. unbounded integers, completed sets, real numbers, limits, floating point |
| finite reading | the statement holds in some finite structure: exhibited, refuted, or UNDETERMINED |
| status | as in 001C, relative to a named base |

### Predictions, E1

| ID | Prediction |
|---|---|
| EP-1 | The nine axioms and two postulates can be listed from D-1 with numbers matching the archive's citations |
| EP-2 | Each axiom has a finite reading, except where it is stated over all stages without bound; those stay UNDETERMINED |
| EP-3 | The rendering tier (π, e, √2, continuous geometry) has at least one implicit commitment to limits or real numbers, consistent with the paper's own separation of that tier |
| EP-4 | The bounded combinatorial claims tested in A–D (the 4N+1 triangle census, the 3N+1 circulation rank) are statements for every N; each instance is finite, and the general statement is a "for every k" claim of the kind 001F addresses |

## E2 — Correspondence between statements and experiments

For each of the fifteen appendices A–O: which numbered results it claims to test; what the script computes; and whether the computation can fail if the result is false.

| Class | Meaning |
|---|---|
| TESTS | the script's verdict depends on the result, and a fault in it is detected |
| INSTANCES | it checks finitely many cases of a general claim |
| ILLUSTRATES | it computes a quantity consistent with the claim, with no way to fail |
| BY_CONSTRUCTION | the verdict is fixed by how the input is built |
| UNMAPPED | no numbered result can be identified |

### Hypotheses registered from reading the code

These come from reading Appendix O; each will be tested, and either outcome recorded.

| ID | Hypothesis | Test |
|---|---|---|
| EH-1 | Check O.1 (acyclicity) is BY_CONSTRUCTION: edges are admitted only backward in the text, so no document yields a cycle | feed a document with a citation cycle; predicted: O.1 still passes |
| EH-2 | Without the document, Appendix O runs on a built-in synthetic graph and passes every check; its own banner says so | run without D-2; predicted: 10/10 and the synthetic banner |
| EH-3 | The published run read a draft; whether it equals D-1 is unknown | compare census and graph of D-1 with the log's 327 nodes and 1,183 edges |
| EH-4 | The published logs consist of the script text followed by a terminal session | confirmed by reading; replay compares the session part only |

## E3 — Candidate finite-model axiom set for RLT

**Design only in this stage.** RLT's kernel, its axiom registry and its existing arithmetic (PEANO-ADD, PEANO-ARITH, ROBINSON-Q) stay unchanged. The candidate is exercised through RLT's existing conditional mode: its axioms enter as declared assumptions Γ, which RLT already prints with every report (001C control L-3).

### Candidate FIN-SAT(t)

Language: RLT's existing 0, S, +, ×, =, with t a numeral.

| Axiom | Statement |
|---|---|
| F1 bound | ∀x (x = 0 ∨ x = 1 ∨ … ∨ x = t) |
| F2 top | S t = t |
| F3 injective below the top | ∀x ∀y (S x = S y → x = y ∨ (x = t ∧ y = t)) |
| Q2 | ∀x ¬(0 = S x) |
| Q3 | ∀x (x = 0 ∨ ∃y x = S y) |
| add, mul | the four recursion equations of ROBINSON-Q, unchanged |

001C found that saturating arithmetic on {0…t} satisfies every axiom of ROBINSON-Q except Q1. FIN-SAT(t) replaces Q1 by F2 and F3 and adds the bound F1.

### Alternatives kept on record

| Candidate | Change | Expected cost |
|---|---|---|
| FIN-CYC(n) | arithmetic modulo n | loses Q2; order fails; suits ring positions such as sites, unsuitable for counts |
| FIN-PART(t) | partial successor as a relation | needs a relation symbol, so a kernel change: out of scope |
| exact fractions | numerator tables over one shared denominator, as in 001D2 | the denominator doubles each stage, so a fixed table covers a fixed number of stages |

### Obligations, E3

| ID | Statement | Kind |
|---|---|---|
| ET-1 | FIN-SAT(t) has a model, the saturating structure on {0…t} | exhibited and checked by exhaustion for t ≤ 8 |
| ET-2 | it has no infinite model (F1) and, up to isomorphism, exactly one model | Lean proof, for every t |
| ET-3 | **bounded conservativity**: for a formula whose quantifiers are bounded by b and whose terms stay at or below t when evaluated in ℕ, FIN-SAT(t) proves it exactly when it is true in ℕ | Lean proof of the semantic half; RLT checks instances |
| ET-4 | **boundary**: `∃x S x = x` is provable from FIN-SAT(t) and false in ℕ | RLT conditional proof |
| ET-5 | overflow is visible: `t + 1 = t` is provable | RLT conditional proof |
| ET-6 | closure: + and × are total on {0…t}; exact division is partial; fractions follow the 001D2 tables | stated, with limits proved |
| ET-7 | the 118 library goals of 001C that use both Q1 and Q2 hold in FIN-SAT(t) for some t; how many are *provable* in RLT under it within the prover's limits | measured; reported per goal |

**Reporting rule.** A result proved under FIN-SAT(t) is reported with t, with ET-3's side condition, and as *relative to FIN-SAT(t)*. ET-4 and ET-5 are the reason: without the side condition, the theory proves statements that are false of the natural numbers.

## Controls

| ID | Input | Required |
|---|---|---|
| EC-1 | a bounded true statement within t, e.g. `2 + 3 = 5` with t = 8 | provable; side condition met |
| EC-2 | the same at t = 4 | provable as `2 + 3 = 4`; side condition **violated** and reported |
| EC-3 | `∃x S x = x` | provable; reported as false in ℕ |
| EC-4 | a statement over every k, such as 001B's `iter_add` | out of scope for FIN-SAT; reported UNDETERMINED |
| EC-5 | F1 dropped | an infinite model of the rest is exhibited (saturating arithmetic on {0…t} extended by infinitely many fixed points of S above t), so F1 is shown NECESSARY for finiteness |
| EC-6 | F3 weakened to drop the top case | no model with t ≥ 1: inconsistency derived |
| EC-7 | a Γ that silently contains Q1 | the report shows "infinite models only", as in 001C |
| EC-8 | 001D2's tables pushed to a fourth stage | `denominator_limit` fails the step; reported as overflow, never as a value |

## Acceptance criteria

1. E1 complete from D-1, with every citation in the three archives resolved to a numbered foundation, or listed as unresolved.
2. E2 classified for all fifteen appendices; EH-1 to EH-4 each confirmed or refuted with evidence.
3. ET-1 to ET-7 proved, checked or measured as stated; EC-1 to EC-8 behave as required.
4. RLT, RLT-RV and 001A–D2 unchanged; RLT proofs run from a scratch copy.
5. Sealed evidence, replayed by Dan Hawkley's independent VPS run.

## Resource estimates

| Task | Estimate |
|---|---|
| E1, E2 reading and inventory | half a day once D-1 is attached; no compute |
| Primitive replay (A–O) with pinned packages | under 30 minutes CPU; about 1 GB of packages |
| ET-1, EC checks | seconds |
| ET-2, ET-3 Lean proofs | the largest item: 1–3 days, with risk; ET-3 may be narrowed to quantifier-free and then bounded-existential formulas if needed |
| ET-7 over 118 goals | under 30 minutes CPU, using RLT's bounded prover with registered limits |
| Acceptance run | about 30 minutes on a 2-core VPS, Lean and RLT already built |

## Boundaries

No kernel change, no new axiom set in RLT's registry, no change to RLT-RV, no modification of the upstream archives, no upstream PR or message. Stop for review after the evidence.

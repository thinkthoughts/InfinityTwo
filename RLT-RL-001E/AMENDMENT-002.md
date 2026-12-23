# RLT-RL-001E — Amendment 002

2026-12-23. Recorded before the proofs, runs and reports it governs, on Dan Hawkley's review of the developer evidence `979b32e`. The registration (`4ecef13`), Amendment 001 (`5c8ef77`) and every committed result stay unchanged; 001C's reporter (`RLT-RL-001C/tools/rlt_report.py`) and its evidence stay as they are. Manuscript-dependent items E1, E2 and EH-3 stay **BLOCKED**.

## 1. The Lean obligations, as they will be proved

One Lean file, `lean/FinSat.lean`, under Lean 4.37.0-rc1 with Mathlib (the 001A project).

**Embedding.** A deep embedding of first-order arithmetic:

| Part | Content |
|---|---|
| Terms | de Bruijn variables, 0, S, +, × |
| Formulas | =, ⊥, →, ∧, ∨, ∀, ∃ |
| Semantics | Tarski semantics in any structure |
| Proof system | an inductive natural-deduction relation `Proves Γ φ`: hypothesis, →I/E, ∧I/E, ∨I/E, ⊥E, classical reductio, ∀I (de Bruijn shift), ∀E, ∃I, ∃E, reflexivity and Leibniz substitution of equals |

FIN-SAT(t) is written in this language exactly as in Amendment 001 §2.

| ID | Lean statement |
|---|---|
| SND | soundness: if `Proves Γ φ`, every structure satisfying Γ satisfies φ |
| ET-1′ | for t ≥ 1, saturating arithmetic on `Fin (t+1)` satisfies every axiom of FIN-SAT(t) |
| ET-2′ | every structure satisfying FIN-SAT(t) is isomorphic to it, by a bijection preserving 0, S, + and ×; so it has exactly t + 1 elements |
| ET-2a | FIN-SAT(0) has no model |
| ET-3a | for every bounded sentence that does not overflow at t: ℕ satisfies it exactly when the saturating structure does. Overflow is defined recursively, as in Amendment 001 §3 |
| ET-3b | for every sentence φ: FIN-SAT(t) proves φ exactly when the saturating structure satisfies φ; and it proves ¬φ otherwise. The proof is by induction on φ and does not use the completeness theorem |
| ET-2c | Q2 and F3′ are provable from N, F1, F2 and the recursion equations alone |
| EC-5 | for t ≥ 1 and every linearly ordered type E, saturating arithmetic on {0…t} plus E as fixed points of S satisfies every axiom except F1. Instances: E = ℕ gives an infinite model; E = Fin k gives a model with t + 1 + k elements |
| EC-6 | with F3′ replaced by full injectivity, no structure is a model, for any t ≥ 1 |

**Replay.** The theorems are exported and replayed by OxiLean and by Nanoda, both the pinned and the patched candidate, as in 002's L-2.

**Control.** A file stating that saturating arithmetic satisfies full injectivity must be rejected by Lean.

**Prediction.** All of the above are proved. If ET-3b cannot be completed, it is narrowed, in this order, to sentences with only bounded quantifiers and then to quantifier-free sentences, and the narrowing is reported.

## 2. Commitment reporter, version 2

A new tool, `tools/rlt_report2.py`, produces format `rlt-rl-001c/rlt-report/2`. It imports version 1 for its structures and leaves version 1 unchanged.

### Declared and used assumptions, reported separately

| Field | Source |
|---|---|
| declared | every `(assume …)` of the proof file, parsed from RLT's surface syntax into the canonical form of RLT's fingerprint |
| used | the assumptions RLT's `deps` reports |
| unused | declared less used |

**Parser self-check.** Every used assumption, as parsed, must equal RLT's fingerprint form exactly. Any mismatch makes the entry INCOMPLETE.

### Commitment classes

A commitment is given separately for "used axioms + used assumptions" and for "used axioms + declared assumptions". The first matching rule gives the class.

| Order | Class | Rule |
|---|---|---|
| 1 | **finite model: NAME** | a structure in the candidate list satisfies every formula of the set. The candidates are modulo 1; saturating 0…t for t up to 2 + the largest numeral; modulo 2 and 3 |
| 2 | **inconsistent** | a refutation is generated and **accepted by RLT's kernel**: a conditional proof of ¬(0 = 0) whose Γ is the set. Generated for the pattern "injectivity of S, plus a closed equation false in ℕ, plus either Q2 or a distinct-numerals assumption" |
| 3 | **infinite models only** | Q1 and Q2, or their assumption forms, are present, so no finite model exists. Every formula is shown true in ℕ: a registered axiom of the set, a closed quantifier-free sentence evaluated in ℕ, or the INJ or MISS form. The basis is stated |
| 4 | **no finite model; consistency UNDETERMINED** | Q1 and Q2 present, but some formula is not shown true in ℕ |
| 5 | **no small model found** | otherwise |

### Controls

Registered with their predicted outputs.

| ID | Input | Predicted: used | Predicted: declared |
|---|---|---|---|
| R2-1 | 001E EC7b | inconsistent | inconsistent |
| R2-2 | 001E EC7 | finite model: integers modulo 1 | inconsistent |
| R2-3 | 001E EC1 | finite model: integers modulo 1 | finite model: saturating 0..8 |
| R2-4 | 001E EC2, ET4, ET5 | finite model: integers modulo 1 | finite model: saturating 0..4 |
| R2-5 | a new proof using Γ = {Q1, Q2} with a goal true in ℕ | infinite models only | infinite models only |
| R2-6 | a new proof declaring {Q1, Q2, 5 = 4} but using only Q2 | finite model | inconsistent |

On the 159 library entries, which have Γ = ∅, the prediction is that every v1 commitment is unchanged. The 118 entries stay "infinite models only", now with the basis "every used axiom is an axiom of ROBINSON-Q, true in ℕ".

## 3. ET-7, as it will be measured

**Goals.** The 118 library goals that use Q1 and Q2.

**t_g.** For each goal, the least t from 1 to 214 at which saturating arithmetic satisfies the goal, recomputed here.

**First-order provability.**
- By ET-3b, FIN-SAT(t_g) proves the goal.
- The report says whether the goal is a bounded sentence and whether it overflows at t_g. Where it is outside ET-3a's class, its agreement with ℕ is not certified by ET-3a. It holds in ℕ by its Q proof.

**In RLT.**
- One goal file per goal:
  - the library proof's convention;
  - mode conditional;
  - Γ = FIN-SAT(t_g), declared in full, with F2 written as a numeral equation;
  - axioms PEANO-ARITH, the four recursion equations, so Q1 is absent.
- Run `rlt prove` with its default bounds, a wall limit of 60 s per goal and a 4 GiB address-space cap.
- Outcomes:
  - **PROVED**: the certificate is replayed by `rlt check`;
  - **NOT_FOUND_WITHIN_BOUNDS**;
  - **TIMEOUT**;
  - **OOM**;
  - **ERROR**, with its message.

Goals with t_g > 30 are run as well. Their Γ declares (t_g + 1)t_g/2 numeral inequalities, and the outcome is reported as it occurs.

**No numeric prediction is registered.** The expectation is that most goals end NOT_FOUND_WITHIN_BOUNDS or TIMEOUT, because RLT's search has no case analysis over F1's disjunction.

**Budget.** The registered "under 30 minutes CPU" is kept as a stop rule for the whole of ET-7: 118 × 60 s is more than that, so goals that would exceed the budget are recorded **NOT_RUN (budget)** in a fixed order, by t_g and then by id.

## Boundaries

No kernel change, no change to RLT or RLT-RV, no new axiom set in RLT's registry. RLT runs from the existing scratch copy at `6514e29`. No upstream change, no outreach.

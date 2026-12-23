# RLT-RL-001E — Amendment 001

2026-12-22. Recorded before any 001E measurement, on review of the [registration](REGISTRATION.md) (`4ecef13`), which stays unchanged. Where this amendment and the registration differ, this amendment governs.

## 1. F3 was wrong: FIN-SAT as registered has no model

The registered F3 reads `S x = S y → x = y ∨ (x = t ∧ y = t)`. Its exception already implies `x = y`, so F3 is plain injectivity. In any model, S(t−1) = t by the meaning of the numeral t, and S t = t by F2; injectivity then gives t−1 = t, and Q2 with injectivity refutes that. **The registered candidate is inconsistent for every t.** A second fault: at t = 0, F2 reads S 0 = 0, contradicting Q2.

A design probe, run before this amendment and kept in [design/](design/), enumerates the successor structure of every candidate model up to t + 2 elements. It confirms both faults and motivates the corrections below. It covers 0 and S only; the full obligations follow.

## 2. Corrected candidate FIN-SAT(t), for t ≥ 1

| Axiom | Statement |
|---|---|
| N distinct numerals | ¬(i = j), for each pair 0 ≤ i < j ≤ t |
| F1 bound | ∀x (x = 0 ∨ x = 1 ∨ … ∨ x = t) |
| F2 saturation | S t = t |
| F3′ injective except into the top | ∀x ∀y (S x = S y → x = y ∨ S x = t) |
| Q2 | ∀x ¬(0 = S x) |
| add, mul | the four recursion equations of ROBINSON-Q |

Here i is the numeral S^i(0). Q3 is dropped: F1 implies it. The saturation boundary is exactly this: S k = k + 1 for k < t, and S t = t.

### Obligations replacing ET-1 and ET-2

| ID | Statement | Kind |
|---|---|---|
| ET-1′ | **existence**: saturating arithmetic on {0…t} is a model | exhaustive check of all axioms, + and × included, for 1 ≤ t ≤ 8; Lean proof for every t ≥ 1 |
| ET-2′ | **uniqueness**: every model is isomorphic to it; so no infinite model | Lean proof for every t ≥ 1 |
| ET-2a | **t = 0 has no model** | Lean proof |
| ET-2b | **N is independent**: for t ≥ 2, saturating arithmetic on {0…t−1} satisfies every axiom except N | exhibited and checked; the probe predicts this |
| ET-2c | **F3′ and Q2 are derivable** from N, F1, F2: every element is a numeral, and S is fixed on numerals | prediction from the probe. If confirmed, both are kept for readability and reported as derivable |

## 3. Semantic agreement and provability, separated (replaces ET-3)

**Bounded sentences.** Built from equations between terms, with ¬, ∧, ∨, →, and quantifiers bounded by numerals:

- ∀x≤b φ abbreviates ∀x ((x = 0 ∨ … ∨ x = b) → φ)
- ∃x≤b φ abbreviates ∃x ((x = 0 ∨ … ∨ x = b) ∧ φ)

Unbounded quantifiers and free variables are excluded.

**Overflow at t.** A bounded sentence *overflows at t* if a quantifier bound b exceeds t, or if, for some choice of bound variables within their bounds, some subterm has value greater than t in ℕ. A value equal to t is no overflow. Overflow is decided by evaluation in ℕ: a finite meta-level computation, reported with every result.

| ID | Statement | Kind |
|---|---|---|
| ET-3a **semantic** | for every bounded sentence φ that does not overflow at t: ℕ ⊨ φ exactly when Sat_t ⊨ φ | Lean proof |
| ET-3b **syntactic** | for every sentence φ: FIN-SAT(t) proves φ in first-order logic exactly when Sat_t ⊨ φ | Proof, intended to be finitary. By F1, each quantifier becomes a finite conjunction or disjunction over numerals. Each closed equation is then decided by the recursion equations, F2 and N. The completeness theorem gives the same result, but its usual proof uses infinite constructions, so it is cited only as a cross-check |
| ET-3c **in RLT** | for particular sentences: whether RLT's kernel checks a derivation under Γ = FIN-SAT(t), within registered limits | measured per sentence. A failure is UNDETERMINED, never "false" |

Together, ET-3a and ET-3b give: for bounded sentences without overflow, FIN-SAT(t) proves exactly the true ones. Outside that class no agreement is claimed. ET-4 and ET-5 stay as registered and show why.

## 4. Controls re-derived against the corrected axioms

| ID | Registered | Amended |
|---|---|---|
| EC-2 | `2 + 3 = 5` at t = 4 provable as `2 + 3 = 4` | ET-3b gives a proof of `2 + 3 = 4` at t = 4; the subterm value 5 overflows, so ET-3a's agreement does not apply and the report says so |
| EC-5 | drop F1: an infinite model exists | Drop F1. The probe finds models with t + 2 and t + 3 elements, so the prediction is now: models of every size from t + 1 upward, and an infinite one. The infinite model is to be built and checked against the corrected axioms, + and × included; no construction is assumed. If it exists, F1 is NECESSARY for finiteness and uniqueness, relative to the remaining axioms |
| EC-6 | weaken F3: inconsistent | Replace F3′ by full injectivity (the registered F3): inconsistent for every t ≥ 1, by §1. Kept as a negative control |
| EC-6b | — | new: drop F3′ and Q2 together. Predicted: still exactly one model up to isomorphism (ET-2c) |
| EC-9 | — | new: drop N. Predicted: models with collapsed numerals (ET-2b) |
| EC-10 | — | new: t = 0. Predicted: no model (ET-2a) |

## 5. Blocked until the manuscripts are attached

| Item | Needs |
|---|---|
| E1: the statements of the nine axioms and two postulates, their explicit and implicit commitments, EP-1 to EP-4 | D-1 |
| E2: mapping each appendix to numbered results | D-1, and D-4 for the companion archives |
| EH-3: comparing D-1 with the graph that Appendix O read | D-1 and D-2 |

Marked **BLOCKED** and left unattempted. EH-1, EH-2 and EH-4 rest on the code and the logs alone, so they proceed. E3 depends on RLT, not on the manuscripts, so it proceeds under this amendment.

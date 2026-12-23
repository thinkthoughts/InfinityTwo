# RLT-RL-001E — Results under Amendment 002

2026-12-23. Developer evidence, **held for independent VPS acceptance**. Amendment 002 (`aad024b`) was committed before any of this work. [RESULTS.md](RESULTS.md) and the earlier evidence stay as they were.

Every result here is relative to FIN-SAT(t) as corrected in Amendment 001. Manuscript items E1, E2 and EH-3 stay **BLOCKED**.

## 1. The Lean obligations: all proved

[lean/FinSat.lean](lean/FinSat.lean) is a deep embedding of first-order arithmetic under Lean 4.37.0-rc1 with Mathlib. It contains:
- terms and formulas with de Bruijn variables;
- Tarski semantics in any structure;
- an inductive natural-deduction relation `Pf Γ φ` with the seventeen rules of Amendment 002 §1.

| ID | Lean theorem | Statement, as proved |
|---|---|---|
| SND | `soundness` | if `Pf Γ φ`, φ holds in every structure and environment that satisfy Γ |
| ET-1′ | `et1` | for t ≥ 1, saturating arithmetic on `Fin (t+1)` satisfies every axiom of FIN-SAT(t) |
| ET-2′ | `et2`, `et2_card`, `et2_full` | every model of N, F1, F2 and the recursion equations is isomorphic to it, by a bijection preserving 0, S, + and ×; every model of FIN-SAT(t) has exactly t + 1 elements |
| ET-2a | `et2a` | FIN-SAT(0) has no model |
| ET-2c | `et2c` | for t ≥ 1, Q2 and F3′ are **derivable** in `Pf` from N, F1, F2 and the recursion equations alone |
| ET-3a | `et3a` | for every bounded formula that does not overflow at t, ℕ and Sat_t agree on it; overflow is defined recursively, as in Amendment 001 §3 |
| ET-3b | `et3b`, `et3b_neg` | for t ≥ 1 and **every sentence** φ: FIN-SAT(t) proves φ exactly when Sat_t satisfies φ, and otherwise proves ¬φ |
| ET-3a + ET-3b | `et3_bounded` | for a bounded sentence that does not overflow at t ≥ 1: FIN-SAT(t) proves it exactly when it is true in ℕ |
| EC-5 | `ec5`, `ec5_not_f1`, `ec5_infinite`, `ec5_sizes` | for t ≥ 1 and any linearly ordered E, saturating arithmetic plus E as fixed points of S satisfies every axiom except F1. With E = ℕ the model is infinite; with E = Fin k it has t + 1 + k elements. So F1 is NECESSARY for finiteness, relative to the rest |
| EC-6 | `ec6` | for t ≥ 1, with F3′ replaced by plain injectivity, no structure is a model |

**How ET-3b is proved.**
- The completeness half is proved by induction on the formula, in `compl`. Each derivation is built explicitly:
  - a closed term is proved equal to the numeral of its value, from the recursion equations and F2;
  - a false closed equation is refuted from N;
  - each quantifier becomes a case analysis over F1's disjunction.
- The completeness theorem of first-order logic is not used.
- The meta-level argument uses Lean's classical axioms (`propext`, `Classical.choice`, `Quot.sound`, listed in [evidence/lean/axioms.txt](evidence/lean/axioms.txt)) for case analysis on truth in a finite structure. The object-level derivations themselves are finite trees of `Pf` rules.
- The registered narrowing was not needed: ET-3b holds for every sentence.

**Replay.**
- Export: 16 theorems with their dependencies, 5,814 records, SHA-256 `69612a67…`.
- OxiLean, Nanoda pinned and Nanoda patched candidate each accept every record ([replay.json](evidence/lean/replay.json)).
- **Proof-swap control.** The proof of `ec6` was replaced by the proof of `et1`. All three engines reject `ec6`, and only `ec6`.
- **Statement control.** [lean/FinSatControl.lean](lean/FinSatControl.lean) claims that Sat_1 satisfies plain injectivity. Lean rejects it ([control-lean.log](evidence/lean/control-lean.log)).

**Developer iterations before the recorded run.**
- With `et3b_neg` as the swapped-in proof, the engines refused the export: that proof is defined after `et3b`, so the swap made a forward reference.
- With `et3b` as the control target, OxiLean also rejected `et3_bounded` and `et3b_neg`, which depend on it, while both Nanoda builds rejected `et3b` alone. The registered criterion is "rejected at the target and nowhere else", so a target with no dependants, `ec6`, is used instead.

## 2. Commitment reporter, version 2

[tools/rlt_report2.py](tools/rlt_report2.py) reports declared and used assumptions separately, with a commitment for each set. Version 1 is unchanged.

**Parser self-check.** Every used assumption, as parsed from the surface syntax, equals RLT's fingerprint form. There are no INCOMPLETE entries.

| Control | Proof | Used: predicted, observed | Declared: predicted, observed |
|---|---|---|---|
| R2-1 | EC7b | inconsistent, **inconsistent** | inconsistent, **inconsistent** |
| R2-2 | EC7 | finite model (modulo 1), **same** | inconsistent, **inconsistent** |
| R2-3 | EC1 | finite model (modulo 1), **same** | saturating 0..8, **same** |
| R2-4 | EC2, ET4, ET5 | finite model (modulo 1), **same** | saturating 0..4, **same** |
| R2-5 | [rlt-v2/R2_5_q1_q2.rlt](rlt-v2/R2_5_q1_q2.rlt) | infinite models only, **same** | infinite models only, **same** |
| R2-6 | [rlt-v2/R2_6_declared_only.rlt](rlt-v2/R2_6_declared_only.rlt) | finite model, **saturating 0..1** | inconsistent, **inconsistent** |

**Inconsistency evidence.**
- Each "inconsistent" result rests on a generated refutation: a conditional proof of ¬(0 = 0) whose Γ is the set under test.
- RLT's kernel accepts each one. Every refutation uses f2 (5 = 4), Q1 and Q2, under `add_zero` and `add_succ`.
- So EC7b's earlier label "infinite models only" is corrected to **inconsistent**: its used assumptions have no model at all.
- R2-5's "infinite models only" carries its basis: no finite model, since Q1 and Q2 hold; and consistent, since ℕ satisfies both formulas.

**The 159 library entries.**
- Under version 2, no commitment differs from version 1 ([library.json](evidence/reporter2/library.json)).
- The 118 entries stay "infinite models only", now with the basis that every used axiom is an axiom of ROBINSON-Q, true in ℕ. The prediction held.

## 3. ET-7: the 118 goals under FIN-SAT(t_g)

[evidence/et7/et7.json](evidence/et7/et7.json); per-goal limit 60 s and 4 GiB; stop rule 1,800 s in total.

| Item | Result |
|---|---|
| t_g, the least t with Sat_t ⊨ goal | 1 for 22 goals, 2 for 7, … 213 for 48; all 118 found |
| First-order provability from FIN-SAT(t_g) | **all 118**, by ET-3b |
| In ET-3a's class, bounded and without overflow at t_g | **none** |
| Bounded, but overflow at t_g | 4: the `admissible.h45.distinct` goals |
| Outside ET-3a's class | 114: unbounded quantifiers, or bounds written through defined symbols such as `<` and `∣` |

| RLT `prove` outcome | Goals |
|---|---:|
| PROVED, the certificate accepted by `rlt check` | 14 |
| NOT_FOUND_WITHIN_BOUNDS | 27 |
| TIMEOUT | 20 |
| NOT_RUN, budget | 57 |

**What ET-7 shows.**
- Choosing the least t makes provability under FIN-SAT(t) nearly empty of content for these goals. Eight of the fourteen proved goals hold at t = 1, where every number above 0 collapses to 1. Their certificates use F1, F2 or both, and nothing else from Γ.
  - Examples: `order.below.30` (∀x. x < 30 → …) is proved from F1 alone.
  - `order.below30_at.7` is proved from F2 alone.
- For no goal does ET-3a certify agreement with ℕ. The truth of these goals in ℕ rests on their ROBINSON-Q proofs, as before.
- This confirms the reporting rule of the registration: a result under FIN-SAT(t) is reported with t and with ET-3's side condition.

**Caveat on timing.** ET-7 ran while the mutant re-scoring used the other core. TIMEOUT and NOT_FOUND counts may shift on an idle machine. The acceptance comparison therefore fixes:
- t_g, the class and the overflow flag;
- the PROVED set.

Other outcomes are compared and listed, but do not decide SAME.

## 4. Status

| Item | State |
|---|---|
| ET-1′, ET-2′, ET-2a, ET-2c, ET-3a, ET-3b, EC-5, EC-6 | proved in Lean, replayed by three engines |
| Reporter v2 | controls as predicted; library unchanged |
| ET-7 | measured as registered |
| E1, E2, EH-3 | **BLOCKED**: D-1, D-2, D-4 |
| VPS acceptance | pending; procedure in `RLT-RL-ACCEPT-002` on the acceptance branch |

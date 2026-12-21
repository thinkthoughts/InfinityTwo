# RLT-RL-001B — Dependency inventory

2026-12-21. Developer evidence, awaiting review. [Registration](REGISTRATION.md) `841afea`, committed before measurement. Subject: the 33 theorems of candidate `74376ec`, read from exports whose digests equal the accepted ones (`505c3ddd…`, `1b39a315…`).

## Answer to the question

**Yes, for the theory; the axiom list is silent about it.** Lean's type theory contains infinite types as ordinary objects. They enter by inductive declaration and through the universe hierarchy, and `#print axioms` reports neither. All 33 accepted statements rest on `Nat`, including the one whose bounds are all fixed.

**The commitment is wider than Lean.** RLT's own Robinson's Q has only infinite models: Q1 and Q2 together force an infinite domain. Of RLT's 159 library proofs, 118 use both.

**What 001A therefore establishes.** Its results hold relative to a theory with infinite types. They are silent on whether infinity is necessary, in either direction. Whether each result *requires* the commitment stays open; that is the subject of the [roadmap](ROADMAP.md).

| ID | Question | Finding |
|---|---|---|
| Q-A | Is checking finite? | Yes. Each run reads a finite file and stops within registered time and memory limits. This concerns the act of checking and leaves the meaning of the statements open |
| Q-B | Does the theory contain infinite objects? | Yes. Lean proves with zero axioms that an infinite type exists (`infinite_type_exists`), and that no small type indexes all small types (`no_small_index`), the latter with no recursive inductive type at all |
| Q-C | What do the 33 theorems use? | Table below |
| Q-D | What do they require? | Open. Two partial results: `iter_add` and `six_enumerated`, below |

## The 33 theorems

"Statement" is what the meaning rests on, with proofs embedded in definitions set aside. P, S, C are `propext`, `Quot.sound`, `Classical.choice`.

| Group | Theorems | Statement reaches `Nat` | Statement reaches `Real` | Axioms in the statement | Axioms reported by Lean |
|---|---:|---:|---:|---|---|
| RLCore | 18 | 18 | 0 | none | P, S, C for all 18 |
| RLHeat, finite (`loop_eq_folded`, `heat_read_correct`) | 2 | 2 | 0 | none | P, S, C for both |
| RLHeat, over ℝ | 13 | 13 | 13 | C for 12; none for `wave_relation_exact` | P, S, C for all 13 |

Per theorem: [RLCore](evidence/inventory-RLCore.json), [RLHeat](evidence/inventory-RLHeat.json).

Three observations:

1. **The reported axiom list carries no information about these proofs.** In all 33 cases the definitions named in the statement already bring in all three axioms, through proofs stored inside them. For RLCore the source is core Lean's `Rat.add`, `Rat.mul` and `Rat.inv`. The list would read the same whatever the proof.
2. **`six_site_example` is the sharpest case.** Six sites, two stages, small numbers. Its statement still reaches `Nat`, `Int`, `Rat` and configurations `Int → Rat` on infinitely many sites.
3. **For the theorems over ℝ, infinity is the subject.** They compare the finite rule with the classical equation, so the continuum belongs to the claim being compared.

## Two partial results on requirement

- **`iter_add`.** The composition law holds for any iterated map on any type, with no axioms. The three axioms reported for `stages_add` come from rational arithmetic. `Nat` remains, as the stage counter.
- **`six_enumerated`.** The six-site example restated over a six-element type of sites, a three-element type of values and a table of means. Statement and proof reach no recursive inductive type and no axiom. Its link to the accepted `six_site_example` is unproved, and stating that link would bring `Nat` back.

## RLT's axiom sets

| Set | Smallest model |
|---|---|
| PEANO-ADD, PEANO-ARITH | 1 element |
| ROBINSON-Q | infinite only |
| ROBINSON-Q without Q1 | 2 elements |
| ROBINSON-Q without Q2 | 1 element |

| Axioms used by the 159 library proofs | Theorems |
|---|---:|
| both Q1 and Q2: infinite models only | 118 |
| a subset with a model of 1 or 2 elements | 41 |

The bounded classification below 30 is among the 118. This describes the axioms each proof uses; a different proof or axiom set might use fewer. RLT's 20 inference rules hold in every nonempty structure, finite ones included (`docs/KERNEL-SOUNDNESS.md`), so in RLT the commitment sits in a named, replaceable axiom set. In Lean it sits in the type theory itself. [Evidence](evidence/finite-models.json).

## What RLT and RLT-RV report today

- **RLT** prints every axiom used. A reader can see Q1 and Q2; the consequence that together they force an infinite domain is stated nowhere.
- **RLT-RV and the 001A acceptance** record axioms by name and hold them to the permitted three. Infinite types and universes are unreported. Agreement among Lean, OxiLean and Nanoda is agreement within one theory.

This is a gap in reporting. No accepted verdict changes.

## Predictions and controls

| ID | Result |
|---|---|
| E-1, E-2 | met: 33 of 33, `six_site_example` included |
| E-3 | met under the registered definition of "statement"; `#print axioms` shows the opposite for the reason in observation 1 |
| E-4 | met: 12 of 15 |
| E-5, E-6 | met |
| **E-7** | **missed.** A proof of `stages_add` that cites no axiom still reports three, because its statement mentions rational arithmetic. `iter_add` was added after the miss |
| E-8, E-9 | met |
| K-1 to K-4 | as required |
| K-5 | closures and axioms equal to RLT-RV's reader and to the accepted audit, 33 of 33 |

## Limits

- **The tool finds recursive inductive types, by structure.** It reports `no_small_index` as clean although its content is about infinity. A clean report therefore means "none of the registered commitments found".
- It leaves unrecorded functions on infinite domains, impredicative quantification, and infinity assumed as a hypothesis.
- The recorded universe height is syntactic and says nothing about logical strength.
- Literature on Lean's strength concerns the whole theory. The strength these 33 theorems need was left unmeasured.
- The author's paper and exact wording of the question were unavailable here.
- The first replay differed in one field, a label for tied universe heights that followed Python's hash order. The tool now breaks ties by name; no other field changed.
- One developer environment. The 51 library proofs built from generated certificates were regenerated in a scratch copy of RLT.

## Reproduce

`sh reproduce.sh` with the paths listed at its top. AI disclosure: Claude (Anthropic) wrote the registration, tools, witnesses and reports under Dan Hawkley's direction.

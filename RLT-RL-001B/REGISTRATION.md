# RLT-RL-001B — Foundational dependency audit: registration

2026-12-21. Base: accepted candidate `74376ec1a459808162b7cea9d1899d0ca6efb852`. Written before any measurement below was run. Predictions are kept as written; misses go in [INVENTORY.md](INVENTORY.md).

## Question

David Swanagon asks whether Lean's foundational type system presupposes mathematical infinity when it verifies research that challenges infinity's necessity. This is the question as relayed by Dan Hawkley; the author's own wording is not in the repositories and should be confirmed with him (O-1).

It is split into four questions, because their answers can differ:

| ID | Question | Kind of evidence |
|---|---|---|
| Q-A | Is the act of checking finite? | description of the checkers |
| Q-B | Does the theory in which the statements are written contain infinite objects? | declarations, zero-axiom witnesses |
| Q-C | Which of those commitments does each accepted theorem, and its present proof, use? | dependency closure of the export |
| Q-D | Which commitments does each result *require*? | an alternative proof or formulation, or a proof that none exists |

Q-C bounds Q-D from above only. A dependency found in a proof is not thereby required.

## What does not count as evidence of independence

Finite syntax; fixed numerical bounds; an empty `#print axioms` list; absence of Mathlib; agreement between checkers that implement the same theory.

## Commitments recorded

| Code | Commitment | How it is detected |
|---|---|---|
| I | recursive inductive type outside `Prop` (Nat, List, …) | a constructor takes an argument whose type mentions the type being defined; by structure, never by name |
| N | `Nat` specifically | name |
| R | `Real` | name |
| Q | quotient primitives | export record kind |
| P, S, C | `propext`, `Quot.sound`, `Classical.choice` | export record kind |
| U | largest universe `Sort n` reached | level arguments instantiated from the root down |

Two closures are taken for each theorem:

- **Statement**: everything its meaning rests on. Types are followed everywhere; values are followed for definitions, and not for theorems.
- **Proof**: everything reachable.

## Predictions

| ID | Prediction |
|---|---|
| E-1 | All 33 statements reach `Nat` and at least one recursive inductive type |
| E-2 | `six_site_example`, with every bound fixed, is no exception |
| E-3 | The 18 RLCore statements reach none of the three axioms; the axioms enter through proofs |
| E-4 | At least one RLHeat statement reaches `Classical.choice`, through the real numbers |
| E-5 | Lean proves, with no axioms, that a type with an injective, non-surjective self-map exists |
| E-6 | With no recursive inductive type and no axioms, Lean proves that no small type indexes all small types; a search for recursive inductives alone therefore misses a source of infinity |
| E-7 | `stages_add` has a proof using no axioms, so its three reported axioms are not required |
| E-8 | The six-site example has an enumerated formulation whose statement and proof reach no recursive inductive type and no axiom |
| E-9 | RLT's PEANO-ADD and PEANO-ARITH have finite models; ROBINSON-Q has none, because Q1 and Q2 together force an infinite domain |

## Controls on the inventory tool

| ID | Input | Required |
|---|---|---|
| K-1 | enumerated types only (E-8) | reported clean: the tool is able to say so |
| K-2 | finite statement whose proof detours through `Nat` | flagged in the proof, clean in the statement |
| K-3 | `Nat` under another name | flagged by structure |
| K-4 | infinite type supplied by an explicit axiom | flagged as an axiom beyond the permitted three |
| K-5 | closure and axiom sets of all 33 theorems | equal to those from RLT-RV's reader (`5b8a95e`) and to the accepted audit |

Witnesses and controls are audit instruments. They extend neither the accepted Lean modules, RLT nor RLT-RV.

## Boundaries

RLT, RLT-RV and the accepted candidate are read only. No verifier, axiom set or reformulation is implemented. No push, upstream PR or message to the author. Stop for review after the inventory and [ROADMAP.md](ROADMAP.md).

# RLT-RL-001C — Foundational commitment reporting: registration

2026-12-21. Base `9cabbab` (001B). Written before the tool, the controls or any result below existed. Misses stay on record in [REPORT.md](REPORT.md).

## The author's question (gate G0)

David Swanagon responded to the 001A work with a question, paraphrased here: Lean's theory supplies infinite types by construction, and its axiom report leaves this unmentioned. How far can such a tool assess a commitment that is already part of its own foundation, when the research under test disputes that commitment? He raises it with later, harder equations in view, Navier–Stokes among them.

This replaces the paraphrase in 001B. It places the objection at the *theory*; whether it extends to potential infinity ("for every k") stays open.

> **Public version.** The original registration quoted his comment directly. The quotation is replaced by this paraphrase, since permission to reproduce his words has not been given. Nothing else in the registration differs. The original is kept privately: commit `de1b343f8c6e83533a3f61412033ab0e67bbad77`, file SHA-256 `738ca8063049889901a14bd36f736051dd0050d73388303ff57a4cfe90a8a3bb`.

## Three layers, reported separately

| Layer | Question | Source | Default |
|---|---|---|---|
| **Granted** | What does the theory make available, used or unused? | fixed per theory, listed on every report | never empty for Lean |
| **Detected** | What do this statement and this proof reach? | export closure; axioms a proof uses | — |
| **Demonstrated** | What is shown to be needed, or shown to be removable? | a named witness, checked | UNDETERMINED |

Status words for the third layer, each with what it is relative to:

- **NECESSARY**: a model or theorem shows the result fails, or the commitment follows, without it
- **REMOVABLE_BY_PROOF**: the same statement, proved without it
- **REMOVABLE_BY_RESTATEMENT**: another statement without it, with a proved link
- **UNDETERMINED**: neither shown

Two rules: detection never raises a status above UNDETERMINED; and the phrases "infinity-free", "finite" and "clean" are never emitted as a verdict. When nothing is found the report says "no registered commitment detected" beside the granted list and the blind spots.

## Universe commitments and infinite numerical domains

Reported in separate fields:

| Field | Meaning |
|---|---|
| `recursive_types` | recursive inductive types outside Prop: *candidates* for infinite numerical domains |
| `universe_quantified` | the statement, or a definition it reaches, ranges over types |
| `predicate_quantified` | the statement ranges over propositions or predicates |
| `max_sort` | highest universe reached; syntactic |

## Lean controls

| ID | Input | Required report |
|---|---|---|
| H-1 | axiom-free proof that an infinite type exists | recursive type in the proof; `universe_quantified` |
| H-2 | `no_small_index`: infinity through universes alone | `universe_quantified`, though no recursive type |
| H-3 | recursive type hidden behind a definition | detected in the statement |
| H-4 | quantification over types hidden behind a definition | `universe_quantified` |
| H-5 | Church numerals, `∀ α : Type, (α → α) → α → α` | `universe_quantified`, though no recursive type |
| H-6 | nested and mutual recursion | detected |
| H-7 | recursive type with no elements | detected, labelled candidate; emptiness proved |
| H-8 | infinity as a hypothesis on a type `D` | `universe_quantified`; the hypothesis itself is a declared blind spot |
| H-9 | proof-only detour | statement empty, proof flagged |
| H-10 | explicit axioms | flagged beyond the permitted three |
| H-11 | `six_enumerated` | nothing detected; granted list and blind spots still printed |
| H-12 | an export with one needed record deleted | INCOMPLETE, never a report |
| H-13 | a demonstration naming an absent witness | refused |
| H-14 | a demonstration resting on `sorry` | refused |

## RLT controls

For RLT, "granted" is the registered axiom set, "detected" is the axioms used by the proof and everything it cites, together with declared assumptions. Necessity is tested with finite countermodels: a model of the set without axiom *a* in which the goal fails shows *a* necessary **relative to that set**. Two families are used, both to be checked against the axioms by exhaustion at small sizes:

- saturating arithmetic on {0…t}: every axiom of Q except Q1
- integers modulo n: every axiom of Q except Q2

| ID | Input | Required report |
|---|---|---|
| L-1 | a proof using Q1 and Q2 | "infinite models only" |
| L-2 | a proof citing another file that uses them | same, through the citation |
| L-3 | conditional proof under PEANO-ADD that *assumes* Q1 and Q2 | "infinite models only": assumptions count |
| L-4 | an accepted equation under PEANO-ADD | finite model exhibited, with the note that every equation holds in the one-element model |
| L-5 | a goal needing neither Q1 nor Q2 although its proof uses both | used, and neither NECESSARY |

## Predictions

| ID | Prediction |
|---|---|
| CP-1 | all controls behave as required |
| CP-2 | the 001B tool misses H-2, H-4 and H-5; that is the gap this stage closes |
| CP-3 | among the 118 library proofs using both Q1 and Q2, some goals need neither, and most need both, relative to ROBINSON-Q |
| CP-4 | all 118 goals nevertheless hold in some finite saturating structure: an axiom can be necessary while an infinite domain is not forced by the goal |
| CP-5 | for the 33 accepted theorems, layer 3 is UNDETERMINED except where 001D supplies a witness |

## Boundaries

A reporting specification and an audit script. It judges no proof. 001A, 001B, RLT and RLT-RV are read only; scratch proofs stay outside RLT.

---
**Erratum, 2026-12-21, after the results.** The base commit is `9cabba377379d4c0b0732368058d52e173577370` (`9cabba3`). `9cabbab` above is a transcription error. Nothing else in this registration changed.

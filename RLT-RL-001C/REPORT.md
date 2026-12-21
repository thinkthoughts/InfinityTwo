# RLT-RL-001C — Foundational commitment reporting

2026-12-21. Developer evidence, awaiting independent review. [Registration](REGISTRATION.md) `de1b343` (public version: see the note there), committed first.

## The author's question

David Swanagon asks, in paraphrase, how far a verifier can assess a commitment built into its own foundation, when the work being verified disputes that commitment.

**It can check three things about the dependency, and it cannot act as a neutral judge of it.**

| A verifier that grants A can | Example here |
|---|---|
| show where A is **used** | every accepted 001A statement reaches `Nat` |
| show A is **removable** in a case, by producing the version without it | `six_site_example` restated finitely, with a proved link (001D) |
| show A is **needed** in a case, judged in a base without A | finite countermodels for Robinson's Q, below |

What it leaves open is the general claim. Acceptance in a theory that grants A means "this holds, given that theory". That supports neither "A is necessary" nor "A is unnecessary". In Lean the grant cannot be switched off, so a report must always state it.

**The practical consequence.** A challenge to A is best judged in a base that withholds A, with the link to the classical statement kept as a separate result. For Navier–Stokes, the classical side is a statement about the continuum. A finite reading can stand alone; any claim that it answers the classical question is a link, and the link carries the continuum with it. Part 3 would be easier to audit if it labels each claim as one or the other.

## What a report contains

| Layer | Content |
|---|---|
| **Granted** | what the theory makes available, printed every time |
| **Detected** | what the statement reaches, and separately what the proof reaches |
| **Demonstrated** | NECESSARY, REMOVABLE_BY_PROOF, REMOVABLE_BY_RESTATEMENT, each with its witness and what it is relative to. Otherwise UNDETERMINED |

Universe commitments and numerical domains have separate fields. When nothing is detected, the wording is "no registered commitment detected; the theory grants the listed items whether or not they are used". The tool refuses a demonstration whose witness is absent, rests on `sorry`, or proves another statement. It gives INCOMPLETE when the export lacks a needed declaration.

## Lean: the 33 accepted theorems

| Layer | Finding |
|---|---|
| Detected | all 33 statements reach `Nat`; none of the 33 ranges over types |
| Demonstrated | `six_site_example`: recursive types and axioms REMOVABLE_BY_RESTATEMENT. The other 32: UNDETERMINED |

So the infinity in these theorems is of the numerical kind (`Nat`, and ℝ built from it). The universe hierarchy is granted throughout and goes unused by the statements in their own terms.

## RLT: Robinson's Q

Of 159 library proofs, 118 use both Q1 and Q2 and therefore rest on axioms with infinite models only.

| Of those 118 goals | Count | Evidence |
|---|---:|---|
| need Q1 **and** Q2, relative to Q less that axiom | 102 | a finite countermodel for each |
| need Q2; Q1 undetermined | 2 | countermodel for Q2 |
| need neither | 1 | `order.below30_at.7`, proved again with **no axiom**, same statement fingerprint |
| undetermined for both | 13 | no countermodel in the two families |

**All 118 goals also hold in a finite structure**, saturating arithmetic on {0…t} for a suitable t. Two notions therefore separate:

- **A necessary axiom.** Within Robinson's Q, separating numbers takes Q1 and Q2.
- **A necessary infinite domain.** None of these goals forces one. The infinity comes from the axiom set chosen to prove them.

RLT is in the same position as Lean here, at a smaller scale: its axiom set grants an infinite domain that these results leave unforced. The difference is that RLT's grant is a named set which can be exchanged. Truth in a finite structure still falls short of a proof in a finite theory; that theory is yet to be designed (001E).

## Controls and predictions

**21 of 21** registered and added controls behave as required ([evidence](evidence/controls.json)).

| ID | Result |
|---|---|
| CP-1 | first run 20 of 21. For L-5 I had chosen a proof whose goal does need Q1 and Q2; the right case is `order.below30_at.7`. Requirement unchanged, [first run kept](evidence/controls-first-run-20-of-21.json) |
| CP-2 | met: the 001B tool reports no recursive type and no axiom for the three universe controls |
| CP-3 | met: most need both; one is shown to need neither |
| CP-4 | met: 118 of 118 |
| CP-5 | met |

Added during implementation: H-4b (a type stored as a field) and H-15 (a witness proving another statement).

**Misleadingly clean reports found**, each now covered:

- universe-only infinity, and Church numerals: no `Nat`, no recursive type, no axiom
- Q1 and Q2 entering as *assumptions* under PEANO-ADD: RLT's own report correctly prints them under Γ, and its list of axioms used shows only addition
- an accepted equation such as 29 + 1 = 30 under PEANO-ADD: it holds in the one-element model, so by itself it separates no two numbers

**A misleadingly heavy report** exists too: `Loop` is recursive and empty, so recursive types are labelled candidates.

## Limits

- An infinite hypothesis on a type variable is a blind spot in Lean, by declaration. For RLT, Q1 and Q2 as assumptions are recognised only in the two written forms covered by L-3; another formulation would read "no small model found" or a finite model.
- Universe detection covers ∀, type-valued arguments and stored fields. Types computed by recursion go unreported. Library definitions with type parameters (`Eq`, `List`) are used at particular types and are left uncounted.
- NECESSARY is always relative to a named base. A failed search for a countermodel shows nothing.
- The structures are evaluated by a script. Each one named was checked against the axioms by exhaustion; the evaluator itself is unverified.
- `GRANTED` and the blind-spot list are written by hand from Lean's documented theory.
- The specification lives beside this audit. RLT and RLT-RV are unchanged, and adopting it there is a separate decision.

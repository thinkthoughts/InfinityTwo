# RLT-RL-001E — Results of the work that needs no manuscript

2026-12-22. Developer evidence, **held for review**. [Registration](REGISTRATION.md) `4ecef13` and [Amendment 001](AMENDMENT-001.md) `5c8ef77` were committed before any of this was run. The Amendment's design probe is the only earlier run, and is kept in [design/](design/).

## Status by obligation

| ID | Obligation | Result | Kind of evidence |
|---|---|---|---|
| — | registered F3 | **no model for any t**: every candidate is inconsistent | probe; argument in Amendment §1 |
| ET-1′ | saturating arithmetic on {0…t} is a model | holds for t = 1 … 8, + and × included | exhaustion. **Lean proof for every t: pending** |
| ET-2′ | unique up to isomorphism | exactly one isomorphism class among all structures up to t + 2 elements, t ≤ 4 | exhaustion. **Lean proof: pending** |
| ET-2a / EC-10 | t = 0 has no model | none, up to 3 elements | exhaustion |
| ET-2b / EC-9 | distinct numerals N are independent | saturating arithmetic on {0…t−1} satisfies every axiom except N, t = 2 … 8 | exhaustion |
| ET-2c / EC-6b | F3′ and Q2 follow from N, F1, F2 | dropping both leaves the same models, t ≤ 4 | exhaustion; derivability as such unproved |
| EC-5 | without F1, larger models exist | saturating arithmetic plus 1, 2 or 3 fixed points of S satisfies every axiom except F1, t = 1 … 5 | exhaustion, so F1 is NECESSARY for uniqueness. **The infinite case uses the same construction; proof pending** |
| EC-6 | full injectivity in place of F3′ | no model, t ≤ 4 | exhaustion; kept as the negative control |
| ET-3a | semantic agreement on bounded sentences without overflow | **tested**, not proved; table below | random sentences, fixed seed |
| ET-3b | provability in first-order logic | **pending** | — |
| ET-3c, ET-4, ET-5, EC-1 to EC-3 | RLT conditional theorems | all accepted; below | RLT kernel at its pin |
| EC-7 | Q1 in Γ | see below | RLT and the 001C reporter |
| ET-6 | + and × total; division partial | true of the tables by construction | not tested separately |
| ET-7 | the 118 library goals of 001C under FIN-SAT(t) | **not run** | — |
| E1, E2, EH-3 | inventory of the nine axioms and two postulates; mapping appendices to numbered results | **BLOCKED**: manuscripts D-1, D-2, D-4 | — |
| EH-1, EH-2, EH-4 | Appendix O by construction; built-in graph; log format | confirmed; recorded in 002A | code and logs |

Evidence: [finsat.json](evidence/finsat.json), produced by [tools/finsat.py](tools/finsat.py).

## ET-3a, tested

Random bounded sentences with seed 20261222, 4,000 sentences per value of t, depth at most 3, numerals and quantifier bounds up to 5.

| t | Without overflow: agree / disagree | With overflow: agree / disagree |
|---:|---|---|
| 3 | 525 / **0** | 2,406 / 1,069 |
| 5 | 1,450 / **0** | 2,145 / 405 |
| 8 | 2,314 / **0** | 1,566 / 120 |

Of 4,289 sentences without overflow, ℕ and Sat_t never disagree. Every disagreement lies in the overflow class, as Amendment §3 requires. This is a test of the claim; the proof remains pending.

## RLT conditional theorems under Γ = FIN-SAT(t)

All six proofs are accepted by RLT's kernel at its pin. The kernel's own reports are in [evidence/](evidence/).

| Proof | Goal | t | Γ reported by RLT | Overflow |
|---|---|---:|---|---|
| ET5 | 4 + 1 = 4 | 4 | {5 = 4} | the subterm value 5 exceeds t: **false in ℕ** |
| ET4 | ∃x. x + 1 = x | 4 | {5 = 4} | **false in ℕ** |
| EC1 | 2 + 3 = 5 | 8 | ∅ | none: agrees with ℕ |
| EC2 | 2 + 3 = 4 | 4 | {5 = 4} | the subterm value 5 exceeds t: **false in ℕ** |
| EC7 | 4 + 1 = 4, with Q1 declared but unused | 4 | {5 = 4} | as ET5 |
| EC7b | 0 = 1, using Q1, Q2 and F2 | 4 | {5 = 4, Q1, Q2} | Γ is inconsistent |

Three observations:

1. **Reports must carry t and the overflow check.** RLT reports each result as conditional and names Γ. Nothing in RLT's output says the result is false in ℕ, so the overflow condition has to be reported beside it, as the Amendment requires.
2. **RLT lists only the assumptions a proof uses.** A declared but unused Q1 does not appear (EC7). That is correct: the conclusion follows without it. The registered EC-7 therefore needed EC7b, a proof that uses Q1.
3. **The 001C reporter's wording understates EC7b.**
   - For EC7b it reports "infinite models only". That is true, but Γ is outright inconsistent (EC7b derives 0 = 1), so no model exists at all.
   - For the other five it reports a one-element model, with its accepted note that every equation holds there. That is accurate, but it is a weak statement about these results.

   Both are wording limitations of 001C, for a later revision.

## What this stage establishes

FIN-SAT(t), corrected, behaves as Amendment 001 predicts at every size checked:

- one finite model;
- independent distinct numerals;
- redundant F3′ and Q2;
- F1 needed for uniqueness;
- agreement with ℕ exactly on bounded sentences without overflow, in tests.

RLT can already state its boundary results as conditional theorems, without any kernel change.

**Still pending:** every proof "for every t": ET-1′, ET-2′, ET-3a, ET-3b, and the infinite model of EC-5. These are the Lean items of the registration's estimate, 1–3 days. ET-7 is also pending.

## Boundaries kept

- RLT and RLT-RV are unchanged. The proofs ran from a scratch copy of RLT at `6514e29`.
- 001A–D2 are unchanged.
- No axiom set was registered in RLT.

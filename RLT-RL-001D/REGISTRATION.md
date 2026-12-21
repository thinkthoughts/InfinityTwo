# RLT-RL-001D — Initial finite verification: registration

2026-12-21. Base `9cabbab`. Written before any statement below was attempted in Lean. `six_enumerated` and `iter_add` come from 001B and were already proved there.

## Part 1 — `six_site_example` and `six_enumerated`

Three readings must stay apart: the finite statement, the accepted statement, and the *link*. With `pos` sending the six sites to 0…5 and `val` sending the three values to 0, 1, 2:

`Encodes U u` means that configuration `U` has period 6 and `U (pos i) = val (u i)` at every site.

| ID | Statement | Prediction |
|---|---|---|
| S-1 | `pos` and `val` are injective, and `pos` reaches exactly 0…5 | proved |
| S-2 | the table is exact: `Mean a b c ↔ (val a + val b)/2 = val c`, all 27 cases | proved |
| S-3 | `left` and `right` are −1 and +1 modulo 6 | proved |
| S-4 | **simulation**: if `Encodes U u`, then for every `v`: `Stage u v ↔ Encodes (step U) v` | proved |
| S-5 | each period-6 configuration with values in {0,1,2} has exactly one encoding | proved |
| S-6 | the table is partial: some `u` has no successor `v` | proved; the finite system covers less than `step` |
| S-7 | the accepted statement, word for word, from `six_enumerated` and S-4 | proved, without using `six_site_example` |
| S-8 | `six_enumerated` from the accepted statement and S-4 | proved, without using `six_enumerated` |
| S-9 | S-4, S-7 and S-8 reach `Nat` and rational arithmetic | yes: the finite statement stands alone, and its link lives in the larger theory |
| S-10 | the finite statement is confirmed by a 12-row enumeration outside Lean | confirmed |

Dependencies claimed in S-7 and S-8 are checked on the export.

## Part 2 — `iter_add`

| ID | Statement | Prediction |
|---|---|---|
| T-1 | `iter_add`: no axiom; `Nat` detected in its statement | yes. Axiom-free and unbounded together |
| T-2 | the same law over *any* counter with zero, successor, addition equations and induction | proved, with no axiom and no recursive type |
| T-3 | T-2 has a two-element counter as an instance, matching the alternating configuration | proved |
| T-4 | `iter_add` is the `Nat` instance of T-2 | proved |
| T-5 | when the iterated map is injective and misses the starting point, the counter's stages are all distinct | proved: here an infinite counter is **necessary**, and the infinity comes from the map |

T-2 replaces `Nat` by quantification over types and predicates. That trade is to be reported as a trade.

## Part 3 — Universes and numerical domains

One table placing `six_enumerated`, T-2, `iter_add`, `no_small_index` and `six_site_example` on the two axes of 001C.

## Negative controls

| ID | Fault | Required |
|---|---|---|
| F-1 | one wrong row in the mean table | S-2 fails to compile |
| F-2 | one neighbour redirected | S-3 fails to compile |
| F-3 | one value of `odd` changed | `six_enumerated` fails to compile, and the outside enumeration rejects it |
| F-4 | `Encodes` without the period | S-4 fails: a counterexample is proved |

## Stop

Results, limits and next questions, then independent review. No reproof of other 001A theorems, no new axiom set, no kernel change.

---
**Erratum, 2026-12-21, after the results.** The base commit is `9cabba377379d4c0b0732368058d52e173577370` (`9cabba3`). `9cabbab` above is a transcription error. Nothing else in this registration changed.

# RLT-RL-001D — Initial finite verification

2026-12-21. Developer evidence, awaiting independent review. [Registration](REGISTRATION.md) `de1b343`, committed first. Source: [Finite.lean](lean/Finite.lean). Every registered statement was proved, and every registered control detected its fault.

## 1. `six_site_example` and `six_enumerated`

**They are equivalent through a proved two-way link, and only the finite side stands alone.**

| Item | Rests on `Nat` | Axioms Lean reports |
|---|---|---|
| Finite statement `six_enumerated` | no | none |
| Accepted statement `six_site_example` | yes | 3 |
| Link, in either direction | yes | 3 |

**The link.** `Encodes U u` says that configuration `U` has period 6 and carries the value `u i` at site `i`. Then:

> `simulation`: if `Encodes U u`, then for every `v`, `Stage u v ↔ Encodes (step U) v`.

One table stage is exactly one stage of the accepted exchange, for every encoded configuration. The example is two uses of it.

| ID | Result |
|---|---|
| S-1 to S-3 | sites are 0…5, one each; the mean table is right in all 27 cases; neighbours are −1 and +1 modulo 6 |
| S-4 | the simulation above |
| S-5 | each period-6 configuration with values in {0,1,2} has exactly one encoding |
| S-6 | the table is **partial**: neighbours 0 and 1 have mean 1/2, which it lacks |
| S-7 | the accepted statement, identical in the export, derived from the finite one without using the accepted theorem |
| S-8 | the converse, without using the finite theorem |
| S-9 | the link reaches `Nat` and rational arithmetic |
| S-10 | twelve table rows confirm the finite statement outside Lean |

**Meaning for the author's question.** Lean, whose theory includes infinite types, was used to find and check a statement free of `Nat`. That statement can then be confirmed by hand from twelve rows, with Lean set aside. Saying that it *represents* the accepted theorem is a further claim, and that claim lives in the larger theory.

**How much this example tests: little.** In all twelve rows the two neighbours are equal, so only "mean of 0 and 0" and "mean of 2 and 2" are used. It is a sound test of the method and a weak test of finite arithmetic. The archive's (8,0,0,0,0,0) example, with real averaging over three stages, is the natural next case.

## 2. `iter_add`

**Axiom-free and unbounded are independent properties.** `iter_add` has no axiom and covers every natural number.

| ID | Result |
|---|---|
| T-1 | no axiom; `Nat` detected in the statement |
| T-2 | `iter_law`: the same law over *any* counter with zero, successor, the addition equations and induction. No axiom, no recursive type |
| T-3 | a counter with **two** elements satisfies it, and `conf_stage` shows the alternating six-site configuration running on that counter |
| T-4 | `iter_add` is the `Nat` instance |
| T-5 | `counter_forced`: if the iterated map is injective and never returns to its starting point, all stages are distinct |

So the composition law leaves the size of the counter open. The map decides: a configuration of period two needs a counter of two, and a map that never repeats needs an infinite one. T-5 is the one place here where infinity is shown to be **needed**, relative to those two hypotheses. Its own statement uses `Nat` to say "all stages".

T-2 is a trade. It removes `Nat` and adds quantification over types and over predicates, which the report shows.

## 3. Universes and numerical domains

| Theorem | Recursive type | Ranges over types | Ranges over predicates | Axioms |
|---|---|---|---|---:|
| `six_enumerated` | – | – | – | 0 |
| `parity_law`, `conf_stage` | – | – | – | 0 |
| `iter_law` | – | yes | yes | 0 |
| `no_small_index` | – | yes | – | 0 |
| `iter_add` | `Nat` | yes | – | 0 |
| `six_site_example` | `Nat` | – | – | 3 |

A dash means undetected; Lean grants all of it in every row. The two axes vary independently: `six_site_example` has an infinite numerical domain and ranges over no types, and `no_small_index` is the reverse. `iter_law` ranges over types and has finite instances, so universe quantification alone says little about numerical infinity.

## Controls

| ID | Fault | Result |
|---|---|---|
| F-1 | a wrong row in the mean table | `mean_exact` fails |
| F-2 | a redirected neighbour | `left_mod` fails |
| F-3 | a changed value in `odd` | `six_enumerated` fails; the enumeration outside Lean rejects it too |
| F-4 | the period dropped from `Encodes` | counterexample proved |

## Limits

- Lean checked every proof, including those about the finite side. The twelve-row enumeration is the only evidence outside it.
- `six_enumerated` covers these two transitions. `simulation` covers all encoded configurations, and is itself a statement in the larger theory.
- `table_partial` has a finite statement and a proof that reaches `Nat` and two axioms through automation. Detection in a proof is again no sign of need.
- The converse of T-5, that every map on a finite set of states can run on a finite counter, is unproved.
- No replay by OxiLean or Nanoda and no independent acceptance has been run on these modules.

## For review

1. Is `simulation` the right notion of "same example"?
2. Next case: the (8,0,0,0,0,0) example, with values 0, 2, 3, 4, 8 and a larger mean table?
3. 001E, a finite-model axiom set for RLT, now has a concrete target: the 118 goals that hold in saturating arithmetic.

# RLT-RL-001D2 — Finite verification with exact rational values

2026-12-21. Developer evidence, awaiting independent acceptance. [Registration](REGISTRATION.md) `8a77fa1`, committed first. **Every obligation was proved or confirmed, and all eleven faults behaved as predicted.**

## Result

Both three-stage evolutions are verified in a finite system, with exact fractions, and proved equivalent to three stages of the accepted exchange rule.

| Start | Stage 1 | Stage 2 | Stage 3 |
|---|---|---|---|
| (8,0,0,0,0,0) | (0, 4, 0, 0, 0, 4) | (4, 0, 2, 0, 2, 0) | (0, 3, 0, 2, 0, 3) |
| (1,0,0,0,0,0) | (0, 1/2, 0, 0, 0, 1/2) | (1/2, 0, 1/4, 0, 1/4, 0) | (0, 3/8, 0, 1/4, 0, 3/8) |

**How fractions stay finite.** A configuration is six numerators over one shared denominator. Averaging adds the two neighbouring numerators and doubles the denominator, so the system contains no division and no rounding.

## Three things, kept apart

| Part | File | Rests on `Nat` | Axioms |
|---|---|---|---:|
| Finite calculation: `finite_eight`, `finite_one` | [Fractions.lean](lean/Fractions.lean), importing nothing | no | 0 |
| Rules: `plus_exact`, `twice_exact`, `left_exact`, `right_exact` | [Correspondence.lean](lean/Correspondence.lean) | yes | 0 |
| Correspondence with `RL.step` | [Correspondence.lean](lean/Correspondence.lean) | yes | 3 |

**Rules.** The addition table is right in all 729 cases, the doubling table in all 16, and the neighbours are −1 and +1 modulo 6. Outside Lean, all 45 table rows hold by joining tally marks, with none missing.

**Correspondence.**

- `exchange_exact`: for *every* encoded configuration, a finite exchange with doubled denominator is exactly one stage of the accepted rule.
- `reduces_exact`: halving numerators and denominator together keeps the configuration, and no other row over the halved denominator does.
- Each trajectory of the accepted rule follows from the finite one, and the reverse.

The author's own `heat_read` returns the same six rows of exact fractions.

## What each check can see

| Fault | Rules | Start 8 | Start 1 |
|---|---|---|---|
| N-1 sum taken, denominator kept | caught | caught | caught |
| N-2 1 + 1 = 3 | caught | missed | caught |
| N-3 5 + 3 = 7 | caught | missed | missed |
| N-4 2 doubles to 2 | caught | missed | caught |
| N-5 3/8 reported as 3/4 | – | – | caught |
| N-6 numerators reduced alone | caught | caught | – |
| N-7 rounded down | caught | **missed** | caught |
| N-8 rounded up | caught | **missed** | caught |
| N-9 site and right neighbour | caught | caught | caught |
| N-10 neighbours two away | caught | caught | caught |
| N-11 left and right exchanged | caught | **missed** | **missed** |

- **The second start is necessary.** Every average in the first is a whole number, so rounding goes unnoticed. This is also proved: `rounding_hidden` and `rounding_seen`.
- **Checking rules separately is necessary.** Both trajectories are symmetric, so exchanged neighbours pass them. Only the rule check catches that.

N-2, N-3, N-4 and N-11 were also made in the Lean source; the named rule theorem failed each time.

## Meaning for the author's question

Non-integer values can be handled exactly with nothing infinite detected in the calculation: `finite_one` uses finite tables only. Two qualifications belong with that:

- The claim that the tables *are* rational averaging sits in the larger theory, where ℚ and `Nat` live.
- Each extra stage doubles the denominator. Three stages need denominators up to 8, and k stages need up to 2^k in general. A fixed table covers a fixed number of stages; "for every k" is a different statement.

## Limits

- The tables stop at numerator 8 and denominator 8 (`sum_limit`, `denominator_limit`). A fourth stage from (1,0,0,0,0,0) needs 16.
- The two starts use 15 of the 45 addition rows. The rest are covered by the rule check alone.
- Lean checks the finite file as well, so its theory is still present in the tool. The tally check is the evidence outside it.
- These are statements about the discrete exchange rule. The continuous heat equation is untouched here; 001A covers that relation.
- "Nothing detected" carries the blind spots listed in 001C.

## Next

1. `sum_limit` and `denominator_limit` mark where a finite-model axiom set for RLT (001E) would have to say what happens at the edge.
2. A result for every k, over any number of sites, belongs to 001F.

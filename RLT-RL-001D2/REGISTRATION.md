# RLT-RL-001D2 — Finite verification with exact rational values: registration

2026-12-21. Base `07f14a2`. Written before any Lean statement, script or control below existed. The stages of (8,0,0,0,0,0) are published in RLT-RL-001.md; the values for (1,0,0,0,0,0) were worked out by hand for this file.

## Finite formulation

A configuration is **six numerators and one shared denominator**, all from enumerated types: numerators 0…8, denominators 1, 2, 4, 8. Three rules, each a finite table:

| Rule | Meaning |
|---|---|
| `Plus a b c` | numerators add: a + b = c, for sums up to 8 |
| `Twice d e` | the denominator doubles |
| neighbours | `left`, `right` of 001B |

- **Exchange**: each new numerator is the sum of the two neighbours; the denominator doubles. This is averaging with no division.
- **Reduce**: every numerator is halved exactly (`Plus m m n`) and the denominator halved. The value is unchanged.

## Trajectories

| Start | Stage 1 | Stage 2 | Stage 3 |
|---|---|---|---|
| (8,0,0,0,0,0) | (0,4,0,0,0,4) | (4,0,2,0,2,0) | (0,3,0,2,0,3) |
| (1,0,0,0,0,0) | (0,1,0,0,0,1)/2 | (2,0,1,0,1,0)/4 | (0,3,0,2,0,3)/8 |

The first exchanges and reduces at every stage. The second only exchanges, and ends at 3/8 and 1/4.

## Obligations

**A. Rules, checked apart from any trajectory**

| ID | Statement | Prediction |
|---|---|---|
| R-1 | `Plus a b c ↔ a + b = c`, all 729 cases | proved |
| R-2 | `Twice d e ↔ e = 2d`, all 16 cases | proved |
| R-3 | neighbours are −1 and +1 modulo 6 | already S-3 of 001D |
| R-4 | the `Plus` rows, read from the Lean source, hold by joining tally marks, and all 45 sums up to 8 are present | confirmed outside Lean |

**B. Trajectories, in the finite system**

| ID | Statement | Prediction |
|---|---|---|
| T-1 | `finite_eight`, `finite_one`: the two trajectories above | proved; no `Nat`, no axiom, no universe quantification |
| T-2 | row-by-row check outside Lean | confirmed |

**C. Correspondence, in the larger theory**

`Encodes U u d`: `U` has period 6 and `U (pos i) = u i / d` at every site.

| ID | Statement | Prediction |
|---|---|---|
| C-1 | if `Encodes U u d` and `Twice d e`: `Exchange u v ↔ Encodes (step U) v e`, for every `v` | proved |
| C-2 | if `Twice e d`: `Reduces u v ↔` the two fractions are equal at every site | proved |
| C-3 | accepted `RL.stages` 1, 2, 3 of both starts, as rationals, from T-1 | proved |
| C-4 | T-1 from the statement of C-3 | proved |
| C-5 | the author's `heat_read` returns the same exact fractions | confirmed |
| C-6 | limits: some sum exceeds the numerators; no denominator follows 8 | proved |

## Negative controls

Each fault is judged by three separate checks. "caught" and "missed" are both predictions: a missed fault shows what that check is blind to.

| ID | Fault | Rules | Trajectory 8 | Trajectory 1 |
|---|---|---|---|---|
| N-1 | averaging: the sum is taken and the denominator kept | caught | caught | caught |
| N-2 | averaging: a used row wrong, 1 + 1 = 3 | caught | missed | caught |
| N-3 | averaging: an unused row wrong, 5 + 3 = 7 | caught | missed | missed |
| N-4 | denominator: 2 doubles to 2 | caught | missed | caught |
| N-5 | denominator: 3/8 reported as 3/4 | – | – | caught |
| N-6 | denominator: reduction halves the numerators only | caught | caught | – |
| N-7 | rounding: each mean rounded down | caught | **missed** | caught |
| N-8 | rounding: each mean rounded up | caught | **missed** | caught |
| N-9 | neighbours: the site itself and its right neighbour | caught | caught | caught |
| N-10 | neighbours: two sites away | caught | caught | caught |
| N-11 | neighbours: left and right exchanged | caught | **missed** | **missed** |

N-7 and N-8 say why the second start is needed: every mean in the first is a whole number. N-11 says why rules are checked apart from trajectories: both trajectories are symmetric. N-2, N-3, N-4 and N-11 are also applied to the Lean source, and must fail in the named rule theorem.

## Boundaries

Finite calculation and correspondence are separate files, and the finite file imports only core Lean. RLT, RLT-RV and 001A–001D are unchanged. No kernel work.

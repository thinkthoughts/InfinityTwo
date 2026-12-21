# RLT-RL-001A — Finite readings and classical equations

Do the finite and continuous formulations pose the same mathematical problem? For the heat equation and viscous Burgers, no. For the other four, the finite reading gives exact nodal values of a classical solution, once data have been prepared from that solution or its integrals.

| Equation | Finite problem solved exactly | Data preparation (where the continuum enters) | Relation to the classical solution | Evidence |
|---|---|---|---|---|
| Advection | shift positions by k C/Q | samples of u0, rounded to 1/Q | **Exact** along characteristics | direct substitution; archive B |
| Wave | u(k+1) + u(k-1) = u(i+1) + u(i-1) | stage 1 is the solution at t = h, built from both d'Alembert families, so the integral of the rate is already in it | **Exact** at nodes given that stage 1. With stage 1 built from the rate by a first difference: error 0.092 at M = 64 | Lean `wave_relation_exact`; probe H-7 |
| Laplace | affine interpolation | held ends, rounded | **Exact** | Lean `laplace_exact` |
| Poisson | 2u(i) - u(i-1) - u(i+1) = G(i) | G(i) is the integral of the source against the hat function at i | **Exact** at nodes given that integral. With G = h² f: error 2.5e-4 at N = 63 | classical nodal identity, not formalized here; probe H-7 |
| Heat | T^k V, T = (S + S⁻¹)/2 | samples of u0, rounded | **Not exact. Convergent** for a fixed mode: at most (2/3) n⁴ t h² for n h ≤ 1 | Lean `no_stage_matches`, `mode_convergence` |
| Viscous Burgers | ratio of two T^k values | exp of the integral of u0 | **Not exact. Convergent**, second order as measured (ratios near 4 from M = 128 to 256) | archive F.7; inherits the heat result; not formalized |

Rounding to 1/Q applies to every row and is accounted by the archive (C.10, D.7, E.10).

## Heat: persistence against decay

On 2m equally spaced sites take u(x,0) = 1 + cos(m x). The samples are (2,0,2,0,…).

- **Exchange:** stage k is 1 ± cos(m x) at the sites. The amplitude is 1 at every stage (`alternating_persists`), so an even ring whose two parity classes have different totals never approaches the uniform configuration.
- **Classical:** every classical periodic solution with this initial function equals 1 + e^(-m² κ t) cos(m x) (`HeatSolution.unique`), and its amplitude lies strictly between 0 and 1 for t > 0.
- **Conclusion:** at no t > 0 and no stage k do the samples agree, already at site 0 (`no_stage_matches`; `six_sites` is the proposal's case m = 3). This holds for every way of assigning times to stages.

Changing the coefficient does not repair this. On six sites no r and no elapsed time make one application of I - rL equal to the sampled heat flow on modes 1, 2 and 3 together (`no_exact_coefficient`).

The counterexample concerns exact equality under point sampling. It leaves the finite identity intact, and `mode_convergence` proves the correspondence that does hold: refinement at a fixed mode. The archive measures the same thing (E.10, ratio 16.0 from M = 64 to 256).

## Heat: which premises give 1/2

For linear, uniform, radius-one rules a u(i) + b u(i-1) + c u(i+1) on a ring of at least three sites:

| Premises | What remains | Lean |
|---|---|---|
| constants kept (or the total kept, which implies it) and reflection | exactly the family T_r = I - rL | `family_iff`, `constants_of_total` |
| the same, plus bounds, for any r in [0, 1/2] | still the whole interval; r = 1/4 is a witness | `family_admissible`, `four_premises_insufficient` |
| constants, reflection, **nothing retained** | r = 1/2 only | `exchange_unique` |
| constants, reflection, exact reversal of the alternating configuration | r = 1/2 only | `reversal_iff_half` |

Removing constants, reflection, zero retention or radius one admits another rule in each case (`premises_needed`). Linearity and uniformity are part of the definition of a rule here; their necessity was not examined.

In the archive the premise appears in the docstring of `E_heat.py`: each count "divides equally across its two adjacencies at every stage". That sentence contains zero retention. In heat-equation terms, choosing r = 1/2 is choosing the stage length h²/(2κ). Whether P1 Thm 63.2 derives it from something more primitive could not be checked: P1 is not in the archive.

# RLT-RL-001 — Exact finite exchange and PDE correspondence

**Status:** proposed independent verification; not a completed audit  
**Upstream:** [theorem46/InfinityTwo](https://github.com/theorem46/InfinityTwo)  
**Intake revision:** [`b79c4275c2fe1aa81ced189aba3a7786e02d363b`](https://github.com/theorem46/InfinityTwo/tree/b79c4275c2fe1aa81ced189aba3a7786e02d363b)  
**Paper:** David Swanagon, [The Boundary Replaces Infinity II](https://doi.org/10.5281/zenodo.25438011)  
**Verification framework:** [RLT](https://github.com/thinkthoughts/rlt) · [RLT-RV](https://github.com/thinkthoughts/rlt-rv)

## 1. Positive starting point

The archive is a useful candidate for independent examination: it supplies MIT-licensed Python sources, exact rational arithmetic, deterministic experiments, recorded logs, comparison implementations, and an explicit mutation audit. Its README reports 259 passing checks and 65 detected injected faults. These are **author-reported results**, not independent reproductions at this stage.

The first objective is to verify the finite mathematics on its own terms. The second is to establish exactly what correspondence, if any, it has with the classical equations. Acceptance of the first does not imply acceptance of the second.

## 2. What the heat calculation actually establishes

For a periodic ring with M ≥ 3 sites, let S denote the cyclic shift. On rational-valued configurations, define

```
L = 2I − S − S⁻¹
T = I − L/2 = (S + S⁻¹)/2
u(k) = Tᵏ u(0)
```

Since S and S⁻¹ commute, the binomial theorem gives

```
Tᵏ = 2⁻ᵏ Σ[j=0..k] binom(k,j) S^(2j−k).
```

This directly explains the path-count algorithm in [exchange_core.py](https://github.com/theorem46/InfinityTwo/blob/b79c4275c2fe1aa81ced189aba3a7786e02d363b/Scripts/exchange_core.py). The six-site example follows exactly:

| Stage | Configuration |
|---|---|
| 0 | (8,0,0,0,0,0) |
| 1 | (0,4,0,0,0,4) |
| 2 | (4,0,2,0,2,0) |
| 3 | (0,3,0,2,0,3) |

These are valid results for the specified finite dynamics. Candidate Lean theorems include direct-versus-iterated equality, total conservation, maximum/minimum bounds, reflection covariance and composition across stages. The rational domain is important: equal splitting need not preserve integer counts, e.g. a single unit becomes two halves.

## 3. A correspondence control: period two versus heat decay

On an even ring, take the nonnegative alternating vector

```
v = (2,0,2,0,2,0).
T v = (0,2,0,2,0,2)
T² v = v.
```

The alternating component is an eigenvector of T with eigenvalue −1, so it reverses sign at each stage without decay. The archive itself records this parity property in [E_heat.py](https://github.com/theorem46/InfinityTwo/blob/b79c4275c2fe1aa81ced189aba3a7786e02d363b/Scripts/E_heat.py).

Now fix a continuous ring of circumference 2π with six equally spaced sample sites xᵢ = iπ/3. Take the smooth initial function u(x,0) = 1 + cos(3x). Its samples are precisely v above. For positive diffusivity κ the classical periodic heat equation has the solution

```
u(x,t) = 1 + exp(−9κt) cos(3x).
```

At every positive finite continuous time, the alternating amplitude is strictly between zero and one, whereas the finite exchange amplitude is still one in absolute value. In particular, the first finite stage reverses the alternating component, but the continuous heat solution retains its sign and decays.

This discrepancy is not a numerical roundoff effect. It concerns two distinct mathematical evolution laws. It is a counterexample to unrestricted exact equality of the finite rule with pointwise samples of classical heat evolution under this natural sampling map. It is **not** a refutation of the finite exchange identity, nor of every possible alternative correspondence map.

The archive explicitly compares departures from continuum solutions. The research question is whether its broader claims require equality, convergence under refinement, or a different definition of the problem.

## 4. Is the exchange coefficient forced?

For rational r in [0, 1/2], the family

```
Tᵣ = I − rL
(Tᵣu)ᵢ = (1−2r)uᵢ + r uᵢ₋₁ + r uᵢ₊₁
```

has a uniform radius-one rule, reflection symmetry, preservation of constants, conservation of total count and a maximum/minimum bound. For r = 1/4 it retains half the local count; for r = 1/2 it retains none.

Thus those properties alone do not force r = 1/2. The author may have an additional primitive axiom or normalization which specifically determines complete redistribution. An independent formalization should identify it and record precisely which assumptions are sufficient and necessary, rather than silently importing the desired coefficient.

For the usual heat finite-difference interpretation, r = κ Δt/h². At r = 1/2 the resulting update is exactly T. Its relationship to the continuous heat equation depends on the sampling, spacing, time step, diffusivity and regularity assumptions. A convergence theorem is a different claim from exact finite equality.

## 5. Efficiency and falsifiability

The archive measures computational cost against selected classical comparators. That is a useful experiment, but a finite set of comparisons cannot establish a universal optimality result.

The independent audit should:

- Fix the same input, output, accuracy requirement, time/space resolution and arithmetic model for every comparator.
- Distinguish exact evaluation of Tᵏ from approximation of the continuum heat equation.
- Compare with exact matrix powering or cyclic polynomial powering by repeated squaring, and include appropriate direct classical formulas where applicable.
- Record wall time, memory, operation counts, denominator/numerator bit lengths and arbitrary-precision arithmetic costs. In particular, forming 2ᵏ may require k+1 bits; counting it as a small number of abstract RAM operations does not imply constant bit cost.
- Register in advance a performance counterexample criterion and preserve unfavorable results.

The README's falsifiability section treats a better-performing classical method as evidence that the asserted boundary was incomplete. This raises a methodological question: what independently specified boundary-completeness condition would allow an adverse performance comparison to count against the claimed general efficiency principle? A testable formulation must prevent changing the success criterion after seeing the result.

Similarly, the 23 tested withdrawal moves can support a statement about those 23 cases. An exhaustive trichotomy over all admissible methods would require a defined domain of methods and a general proof.

## 6. Independent acceptance plan

| ID | Claim or check | Proposed evidence |
|---|---|---|
| RL-A01 | Archive reproducibility | Pin source; run A–G, J and H; retain exit codes, hashes, logs and tool versions |
| RL-A02 | Mutation detection | Reproduce 65 registered faults; add independent negative controls and distinguish detected faults from mere crashes |
| RL-F01 | Exact exchange identity | Lean proof of the shift/binomial formula and equivalence with iteration |
| RL-F02 | Invariants | Lean proofs of conservation, bounds, reflection and composition |
| RL-C01 | Parity correspondence | Exact periodicity proof on even rings; independently establish the continuous-mode mismatch |
| RL-C02 | Uniqueness | Formalize the r-family and identify the extra assumption selecting r = 1/2 |
| RL-C03 | General PDE correspondence | State each boundary, sampling, interpretation and error/convergence obligation separately for all six equations |
| RL-P01 | Performance | Reproducible matched-comparator benchmarks and pre-registered counterexample criteria |

Author results, independent replay, kernel acceptance, statement fidelity, continuum correspondence and physical observations must remain distinct. A kernel-checked finite theorem tells us which mathematical relationship follows from its premises; it does not by itself demonstrate that the premises describe a physical heat process.

For formal results, record declarations and axiom dependencies; where supported, replay proof exports with independent checkers through RLT-RV. Record PASS, FAIL, UNSUPPORTED and TIMEOUT without turning a missing check into acceptance.

## 7. Questions for the author

1. Is the intended claim exact equality with classical PDE solutions, convergence under refinement, or exact evaluation of a different finite problem?
2. Which primitive assumptions select full redistribution rather than other members of the conservative radius-one family?
3. What independent criterion decides whether a boundary is complete before an efficiency comparison?
4. Would you welcome a reciprocal verification report reproducing the archive and recording both agreement and counterexamples, with no requirement to accept either framework's interpretation?

The goal is a collaborative, falsifiable investigation of the written relationships, not an endorsement or dismissal of Relational Lysis. The finite heat example offers an excellent bounded starting point. No experimental replay or Lean proof has yet been completed for this proposal.

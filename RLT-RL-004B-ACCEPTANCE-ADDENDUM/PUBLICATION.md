# RLT-RL-004B — Boundary optimization and minimal representation

**Publication package · December 29, 2026 · independently accepted within the registered finite scope**

An independent RLT-FRO study of David Swanagon's Relational Lysis archive (InfinityTwo), following the accepted
RLT-RL-004A cost study. David identified boundary optimization and minimal representation, including acyclic derivation
from an initial act of distinction, as the next research question. This study gives that question a registered,
finite, falsifiable form, and records separately which parts belong to the study and which remain his to specify.

## 1. Result in brief

Three questions about a boundary have three different answers. Which components a reading needs (sufficiency), how
few bits can carry them (minimality), and what it costs to build and read them (computational cost) are separate
measurements, and in the registered cells they are minimized by different representations. Acyclic derivation fixes
every derived value uniquely; uniqueness also arises in some cyclic specifications. Upstream construction and downstream
evaluation trade off in both directions.

| Evidence | Value |
|---|---|
| Axis records | 3,654, reproduced exactly on an independent VPS (3,471 OK · 182 NOT_APPLICABLE · 1 TIMEOUT) |
| Output agreement | 3,345 method outputs equal the exact GMP oracle; 0 disagreements |
| Exhaustive instances | 196,781 in 42 complete cells, counted by two independent counters |
| Transfer cases | 34,404 across six boundary domains, each equal to its own independent exact oracle |
| Kernel-checked theorems | 9, core Lean 4.37.0-rc1 (`propext`, `Classical.choice`, `Quot.sound` where axioms appear) |
| Hypotheses | 49 registered entries; 8 hypotheses refuted and kept with their registered wording, 4 of them refuted as predicted (H-23, H-24, H-30a, H-30b) |
| Acceptance | strict comparison NOT_REPRODUCED (one control, P-1, reporting the acceptance layer itself) · reconciliation RECONCILED · VPS archive SHA-256 `f17ac86f…fabe97` |

Evidence classes: PROOF (written proof), PROOF-KERNEL (Lean-checked), CERTIFIED-FINITE (exhaustive over a stated
domain, with independent oracles), INSTRUMENTED (counted operations under a registered cost model), MEASURED (timing).

## 2. Boundary sufficiency

The published heat boundary carries a site count M, a parity list P, the heat values V, a stage list Q and a step k.

- **P is derivable and check-only.** P always equals [2i + 1]; the reading uses it in a length test alone. Replacing P
  by zeros leaves every exhaustive output and every heat transfer output unchanged (H-1).
- **M is derivable** from len(V). The published reading accepts a V one entry longer than M and truncates it (N-12).
- **Q and k are indispensable exactly when the task varies them** (H-3, H-4).
- **V is indispensable, with one exact exception.** When 4 divides M, the exchange operator has a two-dimensional kernel
  (rank T = M − 2), and for k ≥ 1 V reduces to a quotient representative V − V₀p − V₁q (H-5, kernel-checked).
- **Transfer is representation-level.** In all six published boundaries (heat, viscous, advection, Poisson, wave,
  Laplace), P is its site-count rule and every list has one entry per site. Which inputs a reading distinguishes depends
  on the reading: on a 4-site ring the viscous reading returns 1 at every site for every positive input and every k ≥ 1;
  the wave reading at k = 0 and k = 1 reads half of its boundary (H-26 to H-28).

## 3. Representation minimality

- **The information bound is attained or bracketed exactly.** For fixed-length and uniquely decodable codes the bound is
  ⌈log₂ N⌉ over the N distinguishable outputs; Kraft sums hold for every registered code, and Huffman means lie in
  [H, H + 1) in every cell (H-7 to H-9).
- **Exact output classes.** For example M = 8 heat, k ≥ 1: 4,225 classes over 6,561 inputs; M = 4: 25 over 81.
- **Minimal depends on the convention.** Under fixed-length coding, the kernel-quotient representation R-KER is smaller
  than the integer representation R-INT only when M < 2b + 2; on X-C (M = 8, b = 2) R-KER needs 18 bits, R-INT 16 and the
  bound is 15 (H-11).

## 4. Computational cost

The study charges discovery, cold construction, caching and instantiation separately, under single, repeated and
reusable-preprocessing regimes.

| Cell `B1:k=M:M64`, one reading | Stored bits | Upstream U | Downstream D | Total |
|---|---:|---:|---:|---:|
| R-INT | 422 | 0 | 24,497 | **24,497** |
| R-RED | 422 | 505 | 24,496 | 25,001 |
| R-KER | 447 | 266 | 24,566 | 24,832 |
| R-ANS (stored answer) | 9,111 | 24,911 | **64** | 24,975 |
| R-PUB (published reading) | 1,205 | 128 | 29,361 | 29,489 |

The smallest representation, the cheapest reading and the cheapest total are three distinct representations here, and
in `B1:k=3:M8` all three differ strictly (H-13′: strict in the single and preprocessing regimes; in repeated readings
size is tied between R-INT and R-RED). Reuse changes the winner: reusable preprocessing becomes cheapest from 15
instances at M = 64 and 9 at M = 6 (H-16). Four acyclic derivations of the same heat output differ in total cost by up to
a factor of 26.8 at M = 6, k = 10⁴ (H-21).

## 5. Acyclicity

- **Acyclic derivation determines every derived value uniquely** (H-18, kernel-checked `unique_of_acyclic`).
- **Acyclicity is sufficient for uniqueness, and broader than necessary.** Cyclic systems C-U1 and C-U2 are uniquely
  determined; u = Tu gives a line of solutions; C-N1 has none (H-19′, proved for every registered M ≤ 128).
- **A single starting node fixes rule constants only.** Starting from one distinction σ, the closure under the admitted
  rules is {1, 2, ½}, invariant across all 39,312 registered instances; P's ancestors are σ and M, and the remaining
  components enter as further roots (H-22′).
- **Different acyclic derivations reach the same value.** The four registered graphs agree with the oracle on all 96
  cells and always differ in edge count (H-20, both readings in §6).

## 6. Refuted hypotheses

Each refutation is kept with its registered wording and evidence.

| ID | Registered prediction | What the records show |
|---|---|---|
| H-14 | the gcd-reduced representation R-RED is cheaper than the kernel quotient R-KER | R-KER's total is lower in 57 of 60 cells: Euclid over M + 1 values costs more than forming the representative |
| H-19 (as written) | acyclicity is necessary for uniqueness | cyclic C-U1 and C-U2 are unique; the sufficient direction holds as H-19′ |
| H-20 (B-16 rule) | the acyclic derivations are distinguishable by node count | 12 cells have equal node counts. Under the as-written criteria (no disagreement, no coinciding graphs) H-20 is CONFIRMED; both entries stand |
| H-25 (as written) | the costlier-to-build representation saves strictly from ⌈ΔC/Δs⌉ readings | equality holds at that count when Δs divides ΔC: R-RED and R-INT tie at R = 47 and separate from 48. The accounting identity T_a − T_b = ΔC − RΔs and the corrected H-25′, H-25″ are proved |
| H-23 (predicted) | construction and evaluation follow a monotone trade-off | 1,241 dominated (U, D) pairs |
| H-24 (predicted) | total cost is conserved across representations | in all 126 cells a total lies outside ±10% of the median |
| H-30a, H-30b (predicted) | upstream cost bounds downstream cost, or the reverse | both directions fail in every regime; H-30c, both signs occurring, is confirmed |

Control findings: N-2 and N-20 were built to be missed by the eight-instance sample and caught only by exhaustive
decoding; the sample caught them too (for N-20 the draw contained the faulty instance, a chance of 8 in 243).
Exhaustive decoding caught every planted fault.

## 7. The study's definitions and David's formulations

The study's operational readings are registered as the study's own and attributed to no one else. David's
formulations enter only through an amendment registered before evaluation.

| Item | Study's operational reading (tested) | David's formulation |
|---|---|---|
| C-1 initial act of distinction | one starting node σ with registered rule constants (H-22′) | NOT_REGISTERED |
| C-2 admitted derivation rules; where acyclicity lives | registered rule set; acyclicity of the derivation graph | NOT_REGISTERED |
| C-3 sense of "minimal" | bits under E-FIX, E-SD, E-RANK and Huffman, each named | NOT_REGISTERED |
| C-4 construction–evaluation relationship | three neutral forms H-23 to H-25 and H-30a–c, none attributed to him | NOT_REGISTERED; his inequality will be tested on fresh inputs (seed 20261230) once supplied |
| C-5 transfer domains | the six published boundaries | NOT_REGISTERED |
| C-6 object of uniqueness | value uniqueness (H-18); derivations compared separately (H-20) | NOT_REGISTERED |
| C-7 worked examples | independent oracles and frozen fixtures | NOT_REGISTERED |

The refutations in §6 concern the study's registered predictions. They test the study's readings, and each of David's
formulations stays open until he specifies it.

## 8. Scope and limits

Finite results on registered domains: site counts M from 3 to 128 and the registered exhaustive boxes.
Cost totals are counted operations under the registered models, with wall time measured separately. The study makes no
asymptotic, general complexity, continuum or Navier–Stokes claim, and David's endorsement is not implied. Paper III was
not a prerequisite.

## 9. Evidence

- Acceptance: `RLT-RL-004B-ACCEPTANCE-ADDENDUM/ACCEPTANCE.md` (this folder)
- Developer results: [RESULTS.md at `5909125`](https://github.com/thinkthoughts/InfinityTwo/blob/5909125c80a85c9c082522ce3399cabeed8158fb/RLT-RL-004B/RESULTS.md) · written proofs [PROOFS.md](https://github.com/thinkthoughts/InfinityTwo/blob/5909125c80a85c9c082522ce3399cabeed8158fb/RLT-RL-004B/PROOFS.md) · registration [REGISTRATION.md](https://github.com/thinkthoughts/InfinityTwo/blob/5909125c80a85c9c082522ce3399cabeed8158fb/RLT-RL-004B/REGISTRATION.md)
- Hardening: [RESULTS-H001.md at `c9706bb`](https://github.com/thinkthoughts/InfinityTwo/blob/c9706bb05ccf7c7a79deaa88c5f00225bd0ee5b9/RLT-RL-004B-ACCEPT/RESULTS-H001.md)
- Reconciliation: [RESULTS-R001.md at `b70b75c`](https://github.com/thinkthoughts/InfinityTwo/blob/b70b75c674c8071251e70d15bd6c55ff4d44c571/RLT-RL-004B-RECONCILE/RESULTS-R001.md)
- Base: [RLT-RL-004A acceptance at `154b036`](https://github.com/thinkthoughts/InfinityTwo/blob/154b03662948aa7af94952a0f4930b409d94a7a8/RLT-RL-004A-ACCEPTANCE-ADDENDUM/ACCEPTANCE.md)

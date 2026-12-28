# RLT-RL-004A — Results

2026-12-28. Developer evidence, held for independent VPS acceptance. The candidate is `4a4866f` (implementation and [Amendment 001](AMENDMENT-001.md)), run from a fresh clone between 07:52 and 08:37 America/Denver. It produced 3,887 records, one per roster entry, under the approved limits (AC-2). Evidence is in `evidence/dev/`, 1.1 MB in total.

## Answer to the question

Within the registered ranges, the outcome depends on the tier and on how M, k and R relate. The finite boundary itself contributes a fixed re-encoding cost of 2M operations; the reading's savings come from folding and pairing.

| Situation | Lowest total, MODEL-UNIT | Lowest total, MODEL-LOG |
|---|---|---|
| One reading, k ≤ M (A-1 at k = 3, M − 1, M) | IT-N streaming, in every cell | IT-N streaming |
| One reading, k = 2M (A-1) | the published reading (RL), for every M ≥ 8; IT-N streaming for M ≤ 7 | IT-N streaming (RL at M = 8) |
| One reading, growing k at M = 6 (A-2) | IT-N streaming for k ≤ 8; RL for 13 ≤ k ≤ 144; CD-MC for every k ≥ 233 | IT-N streaming for k ≤ 21; CD-MC from k = 34 on |
| One reading, growing k at M = 64 (A-2) | IT-N streaming for k ≤ 55; RL for every k ≥ 89 | IT-N streaming for k ≤ 233; RL for 377 ≤ k ≤ 1597; CD-MC from k = 2584 on |
| One reading, input magnitude b = 1 … 4096 (A-4) | RL at M = 6, k = 64, for every b; IT-N streaming in the other six series | CD-MC at M = 6, k = 64; RL at M = 64, k = 64, single-site data, b ≥ 256; IT-N streaming elsewhere |
| Every stage requested (A-3 shape b) | IT-N retaining for R ≥ 4; IT-N streaming for R ≤ 2 | the same |
| Random stages requested (A-3 shape c) | IT-N retaining for R ≥ 2 at M = 6 and R ≥ 4 at M = 64; RL or RL-R below that | IT-N retaining for R ≥ 2; IT-N streaming at R = 1 |
| Many vectors at one k (A-3 shape a) | IT-N streaming for R ≤ 4; for R ≥ 16, CD-MC (M = 6, R = 16; M = 64) or CD-MD (M = 6, R ≥ 64) | IT-N streaming, except CD-MD at M = 6 for R ≥ 16 |

Across all 191 axis cells, RL or RL-R is lowest in 43 cells under MODEL-UNIT and in 8 under MODEL-LOG. Every comparison was made only after exact output agreement (AC-6).

## 1. Correctness, verified first

| Measure | Result |
|---|---|
| Cells | 199 |
| CERTIFIED | **199**. Every completed source agrees, and at least one oracle confirms it |
| Oracle coverage | O-3 (GMP, C) on all 199 cells; O-2 (exhaustive path enumeration) on 101; O-1 (the Lean-checked tables) on the 4 fixtures |
| DISAGREE | 0 |
| O-4 invariant failures | 0 |
| MODEL output equal to MEASURED output, every run (P-11) | yes |

## 2. Incomplete results, kept as recorded (AC-5)

Of 3,887 records, 3,858 are OK. The remaining 29 are all incomplete, and none is a disagreement.

| Status | Count | Where |
|---|---:|---|
| TIMEOUT (120 s CPU) | 15 | CD-MD at M ≥ 256 (MODEL) and M = 1024 (MEASURED); CD-B, IT-F retaining and IT-N retaining in MODEL mode at M = 6, k = 10⁵; CD-MD at M = 64, R = 64 (A-3 b, c); IT-F retaining, IT-N retaining and RL-R in MODEL mode at A3:M64:a:R256 |
| OOM (2 GiB) | 4 | IT-F retaining and IT-N retaining in MEASURED mode at M = 6, k = 10⁵; IT-F retaining in MODEL mode at M = 64, k = 6765 and at M = 1024, k = 2048 |
| STOPPED (series rule) | 10 | the later cells of the series above |

One of these is an instrument effect. RL-R's MODEL run at A3:M64:a:R256 holds all 256 boundaries in its state, and every storage snapshot traverses them; its MEASURED run completed, and so did RL's MODEL run.

The six-hour budget guard never acted: the run took 45 minutes.

## 3. Hypotheses

| ID | Verdict | What the evidence shows |
|---|---|---|
| H-0 | CONFIRMED | RL and CD-B return identical outputs in all 199 cells. By the code, `path_weights` folds the binomials C(k, j) at displacements ±(k − 2j) mod M, and `heat_read` sums mirrored pairs. That is the binomial expression with its terms grouped |
| H-1 | CONFIRMED | all nine methods identical in every cell where they completed |
| H-2 | CONFIRMED | every oracle-covered cell CERTIFIED |
| H-3 | CONFIRMED | RL and RL-R have equal INSTANTIATE charges per request in all three MODEL tiers. They differ only where the boundary is built: COLD per request for RL, CACHE once per vector for RL-R |
| H-4 | CONFIRMED | boundary construction = **2M** MODEL-UNIT exactly, for every M. Every P equals [2i + 1], derivable from M |
| H-5 | REFUTED, as Amendment 001 K-9 predicted | the boundary's excess over the input record is the P component plus exactly **9 bits per site**: the published encoding stores each count as a Fraction with denominator 1. P alone is 1.80 to 7.99 × M log₂ M over M = 3 … 1024. Per AC-4, this describes the registered encoding only |
| H-6 | CONFIRMED (MODEL-UNIT); MODEL-LOG sub-verdict REFUTED | for 3 ≤ k < M, RL charges 1.24 to 4.31 times fewer MODEL-UNIT operations than IT-F streaming, in 35 cells. Under MODEL-LOG, RL stays cheaper (margin 1.09 to 2.72), and the margin shrinks in every cell except three (A1:k=3:M4, A1:k=M-1:M4, A2:M6:k3). The comparison the archive's E.9 makes is with rational stepping; integer-numerator stepping (IT-N) is cheaper than RL in these same cells |
| H-7 | CONFIRMED, k* = **233** | at M = 6, CD-MC charges fewer MODEL-UNIT operations than RL at every measured k ≥ 233. At k = 10⁵: CD-MC 3,617, RL 800,398. Under MODEL-LOG, CD-MC is lower from k = 34 on, and at k = 10⁵ it is about 1,000 times lower |
| H-8 | CONFIRMED, R* = 1 | with every stage requested, IT-F retaining and IT-N retaining charge less than RL at every R, for both M. At M = 64, R = 256, per reading: IT-N retaining 724, RL 28,182 |
| H-9 | REFUTED, as Amendment 001 K-8 predicted | RL-R recomputes its weights at every reading, so its totals equal RL's in every shape-(a) cell, and they stay above CD-B's |
| H-9′ | CONFIRMED | CD-B, CD-MD and CD-MC build their cache at the first request only. RL and RL-R pay the same per reading throughout. CD-B's amortized total falls as R grows |
| H-10 | REFUTED at M = 3 only | the registered storage ordering IT-N ≤ RL ≈ CD-B < CD-MD holds in all 20 A-1 cells with 4 ≤ M ≤ 128 where the four methods completed. In the 3 cells at M = 3, RL's peak (107 to 153 bits) exceeds CD-MD's (72 to 133 bits) |
| H-11 | REFUTED in part | MODEL-UNIT is identical across b for the five integer methods (CD-B, CD-MC, CD-MD, IT-N in both modes) in every series, and for every method on single-site data. On uniform random data it varies with b for RL, RL-R and IT-F, whose gcd outcomes depend on the values. MODEL-LOG grows with b in every series, and fails the registered 10% affine-residual criterion in 14 series, all with uniform random data, at M = 6 or at M = 64 with k = 3 |
| H-12 | CONFIRMED | RL's MODEL-UNIT per site at k = 3 stays between 63.2 and 69.5 for M = 8 … 1024. For every measured k ≥ M, terms per site ≤ ⌊M/2⌋ + 1 (484 (M, k) pairs) |
| H-13 | CONFIRMED | identical outputs give identical departure from the classical heat solution. The largest departure measured is 4.55, at small M with k = 2M |
| H-14 | CONFIRMED | the floating-point spectral evaluation agrees with the exact answer to a relative error of 5.4 × 10⁻¹⁵, reported as approximation error |

## 4. What the boundary contributes, phase by phase (AC-3)

| Phase | RL | Classical direct methods | Iterative methods |
|---|---|---|---|
| COLD | 2M per request (boundary assembly) | 0 | 0 |
| CACHE | 0 (RL-R: 2M once per vector) | weights or matrix power, once per distinct k | retained stages (retaining mode) |
| INSTANTIATE | weights rebuilt from k at every reading, then ≤ ⌊M/2⌋ + 1 terms per site | M(k + 1) (CD-B) or M² (CD-MD, CD-MC) products per reading | k stages (streaming), or a lookup (retaining) |

Example, A1:k=2M:M64 in MODEL-UNIT:

| Method | COLD | CACHE | INSTANTIATE |
|---|---:|---:|---:|
| RL | 128 | 0 | 29,773 |
| CD-B | 0 | 512 | 49,937 |

So the boundary's own cost is small and fixed. RL's advantage where it has one comes from its reading, which folds the weights mod M and pairs mirrored sites. The two methods are equivalent mathematically (H-0).

## 5. Storage

- **Persistent size.** Measured in the registered encoding only (AC-4). The boundary adds P (derivable from M) and a Fraction denominator per count. Other encodings would hold less.
- **Peak intermediate storage.**
  - At M = 1024, k = 2048: IT-N streaming 4.2 Mbit, CD-MC 5.2 Mbit, RL 6.3 Mbit, CD-B 7.2 Mbit, IT-N retaining 2.1 Gbit.
  - At M = 6, k = 10,000: IT-N streaming 0.12 Mbit, CD-MC 0.17 Mbit, RL 0.20 Mbit, CD-B 72 Mbit (it holds all k + 1 binomials).

## 6. MEASURED, one machine

The machine is a two-core Intel Xeon at 2.1 GHz, running Python 3.13.18, gcc 13.3.0 and GMP 6.3.0. MEASURED figures describe this machine only, and `process_time` resolves about 4 ms here. CD-B has the lowest phase CPU in most cells, because its few interpreter operations each run a large integer operation in C. Examples:

| Cell | Phase CPU |
|---|---|
| A2:M6:k100000 | CD-MC 0.012 s; RL 1.22 s; IT-F streaming 66.9 s |
| A2:M64:k10000 | CD-MC 0.06 s; RL 0.17 s; IT-N streaming 0.17 s |

MODEL and MEASURED rankings differ, and neither stands in for the other.

## 7. Controls

| Control | Result |
|---|---|
| P-1 to P-7, P-9 to P-12 | PASS |
| P-8 | REPORTED |
| P-5 | PASS at the corrected recount of 186, registered in Amendment 001 before measurement; the value first written, 180, is kept |
| P-7 | the archive's own operation formula holds on all 8,716 RL and RL-R readings |
| P-9 | the upstream and base-branch readings agree on all 398 measured RL and RL-R runs |
| N-1 to N-11, with N-3b | each behaved as predicted, including the predicted misses. N-3 (left and right exchanged) is invisible to every output check, as predicted, because the exchange operator is symmetric |
| N-baseline | the unmutated methods pass every check |

## 8. Limits

- Every conclusion is bounded by the registered ranges: M ≤ 1024, k ≤ 10⁵, R ≤ 256, b ≤ 4096. No asymptotic statement is drawn.
- MODEL charges follow the registered conventions, gcd charged as a primitive included. A different convention gives different totals.
- Storage peaks are taken at statement granularity (Amendment 001 §2.2).
- Where a method timed out, ran out of memory or was stopped, it is absent from that cell's ranking, and its absence is listed in §2.
- This is the finite exchange on a ring. The classical PDE enters only through P-8 and H-13.
- There is no dependency on Paper III, and no claim about P versus NP or Navier–Stokes regularity.

## 9. David's forthcoming construction

The construction is NOT_REGISTERED. Evaluating it as a fourth method needs items B-1 to B-10 of [the registration](REGISTRATION.md) §10. This study supplies the frame those items would enter: the same inputs, outputs, tiers, phases and oracles.

## 10. Independent acceptance

`tools/accept.sh COMMIT quick|full WORKDIR` runs these stages from a fresh clone:
1. seal check;
2. preflight;
3. plan comparison;
4. run;
5. roster verification;
6. agreement;
7. controls;
8. analysis;
9. strict comparison with this evidence;
10. receipt with five sections.

The VPS needs `libgmp-dev`. Quick mode compares against `evidence/dev/quick/`, and full mode against `evidence/dev/`.

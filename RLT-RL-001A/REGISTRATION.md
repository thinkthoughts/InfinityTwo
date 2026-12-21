# RLT-RL-001A — Registration

2026-12-20. Written before any change to `Scripts/` and before any claim below was executed. Machine-readable source: [registration.json](registration.json).

`RLT-RL-001.md` is read as a set of hypotheses. An expectation here is a prediction, and a missed prediction stays on record in [FINDINGS.md](findings/FINDINGS.md).

## Already seen when this was written

- all thirteen source files were read
- programs A-G and J were run once (exit 0, stdout identical to the published logs); superseded by the registered baseline run
- the mutation audit H was started; no verdict had been read
- no claim H-*, no control N-*, no comparator P-* and no Lean statement had been executed

## Claims

| ID | Class | Claim | Expected |
|---|---|---|---|
| B-1 | replay | A-G, J and H exit 0 at the pinned revision with 52+20+36+19+24+21+30+32+25 = 259 PASS lines and no FAIL line | reproduced |
| B-2 | replay | each program's stdout is byte-identical to the published log | reproduced on CPython 3.13; other minor versions measured without a prediction |
| B-3 | replay | 65 of 65 registered faults make a named protocol exit non-zero | reproduced |
| B-4 | replay | each of the 65 detections is a protocol verdict ([FAIL] line) rather than a crash | some detections are crashes (H.run treats any non-zero exit, tracebacks and timeouts included, as caught) |
| F-1 | lean-core | k-fold iteration of (u(i-1)+u(i+1))/2 equals the binomial path sum over 2^k, for every u, k, i | proved |
| F-2 | lean-core | conservation of the ring total, maximum/minimum bounds, reflection covariance, composition across stages, period preserved | proved |
| F-3 | lean-mathlib | the residue-folded weights read by exchange_core.heat_read give the same configuration on a ring of M sites | proved |
| F-4 | lean-core | the exchange rule fixes exactly the uniform configurations on a ring (archive E.6, tested there on one-unit bumps only) | proved |
| U-1 | lean-core | a linear uniform radius-one rule a*u(i)+b*u(i-1)+c*u(i+1) is determined by its action on period-M configurations when M >= 3 | proved |
| U-2 | lean-core | constants preserved and reflection covariance hold together exactly when the rule is T_r = I - r L with r = b = c, a = 1-2r | proved |
| U-3 | lean-core | adding 'nothing is retained' (a = 0) forces r = 1/2 | proved |
| U-4 | lean-core | every r in [0,1/2] keeps constants, total, reflection and max/min bounds, so those four alone leave r free | proved, with r = 1/4 as witness |
| U-5 | lean-core | each of constants, reflection, zero retention and radius one is needed: removing any one admits another rule | proved by four witnesses |
| U-6 | lean-core | on even rings r = 1/2 is equivalent to exact sign reversal of the alternating configuration | proved |
| C-1 | lean-core | on every even ring the alternating configuration has exact period two and never decays | proved |
| C-2 | lean-mathlib | 1+exp(-9 kappa t)cos 3x solves u_t = kappa u_xx, has the samples (2,0,2,0,2,0) at t=0, and at no t>0 are its six samples equal to any stage of the exchange | proved |
| C-3 | lean-mathlib | the same holds for every classical 2pi-periodic solution with that initial function (uniqueness by the maximum principle) | attempted; UNPROVED is an admissible result |
| C-4 | lean-mathlib | for a fixed sampled mode n with n h <= 1 and t = k h^2/2 the exchange and heat amplitudes differ by at most (2/3) n^4 t h^2 | proved: the correspondence is convergence under refinement |
| C-5 | lean-mathlib | for six samples no r and no tau > 0 make T_r equal to the sampled heat flow on modes 1, 2 and 3 | proved |
| C-6 | audit | for each of the six equations, state the boundary, sampling, data preparation, and whether the correspondence is exact, convergent or absent | advection, wave, Laplace and Poisson exact on nodes given prepared data; heat and viscous Burgers convergent only |
| H-1 | defect | heat_read with a negative stage returns an all-zero configuration instead of refusing | reproduced |
| H-2 | defect | wave_split with V1 longer than V returns a wrong split instead of refusing | reproduced |
| H-3 | defect | certify_classical (C, D, E, F) inspects only the first name of an import statement, so 'import math, wave_core' is certified as independent | reproduced |
| H-4 | test-gap | the operations charged for the path weights are not guarded by any verdict: charging nothing for them leaves E, F and A passing | reproduced |
| H-5 | premise | the boundary's minimality is a property of the wrapper: heat_read needs only (V, k), and M, P and Q enter through a length check and a rescaling | reproduced |
| H-6 | premise | the 'load-bearing' verdicts of Appendix A measure where the guards were placed: the Laplace formula evaluated in exact ratios without any guarded object returns the reading | reproduced |
| H-7 | premise | for the wave, Poisson and viscous rows the integral (and exp) is evaluated while the boundary is prepared: with the rate, source or potential prepared without it the exact agreement is lost | reproduced |
| H-8 | generalization | 'there is no fourth outcome' is a statement about 23 moves: a finite classical method with a free parameter that does not affect the answer is classified 0 by G's own classify() | reproduced |
| H-9 | generalization | the claim that a reading 'can never cost more than its own projection at the same resolution' fails in the archive's own RAM model | stepping is cheaper at k = 1; exact repeated squaring is cheaper at small M and large k |

## Negative controls

| ID | Tests | Fault | Expected |
|---|---|---|---|
| N-1 | exchange identity checker | one binomial weight off by one | detected |
| N-2 | comparator equality gate | comparator raised to k-1 | detected, and its cost is not reported |
| N-3 | baseline verifier | one byte of a replayed log changed | detected |
| N-4 | baseline verifier | one source file changed | detected |
| N-5 | Lean axiom audit | a theorem proved by sorry | detected |
| N-6 | Lean statement audit | r = 1/2 replaced by r = 1/4 in the uniqueness statement | does not compile |
| N-7 | export replay | the value of one theorem in the export replaced by another theorem's value | never PASS on that record |
| N-8 | regression tests of each correction | run against the unmodified upstream source | fail |

## Performance comparison

- **Task:** exact T^k V on a ring of M rationals; identical input and identical exact output for every method; a method whose output differs is excluded and recorded.
- **Methods:** reading (exchange_core.heat_read, unmodified); exact stepping; cyclic polynomial repeated squaring, schoolbook, common denominator 2^k; cyclic polynomial repeated squaring by integer packing; the reading's own formula with integer numerators and one common denominator.
- **Grid:** M in [6, 8, 16, 64, 256], k in [1, 2, 3, 10, 100, 1000, 10000, 100000].
- **Measures:** RAM operations in the archive's own convention; 64-bit word operations with schoolbook multiplication (instrumented); wall time, median of 5 (1 when a run exceeds 5 s); peak traced memory; largest numerator bit length.
- **Limit:** 60 s per run, recorded as TIMEOUT.
- **Counterexample criterion:** a cell where a non-reading method returns the identical exact answer with fewer RAM operations in the archive's own convention refutes 'never costs more'. Wall time and word operations are reported separately and decide nothing about the RAM claim.
- **Favourable cells:** cells where the reading is cheapest are reported with equal prominence.

## Reciprocal checking

- **Interface:** thinkthoughts/rlt-rv commit 5b8a95e3541be478cee18e3a52305681daa41641 (branch rlt-oxi-001-integration, O2 accepted at source 1ce59dd), rlt_rv.backends.engines, unmodified.
- **Engines:** Lean 4.37.0-rc1 (native source); OxiLean 0.1.7 @ 906967a; Nanoda pinned @ 7aa17cf; Nanoda patched candidate (sensitivity only).
- **Limits:** accepted O2 limits: 900 s, 4096 MiB.
- **Outcomes kept apart:** PASS, FAIL, UNSUPPORTED, TIMEOUT, ERROR, NOT_RUN.
- **Expected:** no prediction for the replay engines; whatever is returned is recorded.
- **Permitted axioms:** propext, Classical.choice, Quot.sound.

## Fidelity limit

The paper and P1 (Thm 63.2 and others) are not in the archive. Statements about them rest on what the archive quotes; whether P1 supplies the zero-retention premise is an open question for the author.

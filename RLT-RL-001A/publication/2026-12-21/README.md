# RLT-RL-001A — Independent VPS acceptance

**Accepted 2026-12-21.** Operator: Dan Hawkley. Developer candidate: [74376ec](https://github.com/thinkthoughts/InfinityTwo/tree/74376ec1a459808162b7cea9d1899d0ca6efb852). Upstream intake: [b79c427](https://github.com/theorem46/InfinityTwo/tree/b79c4275c2fe1aa81ced189aba3a7786e02d363b). RLT-RV pin: [5b8a95e](https://github.com/thinkthoughts/rlt-rv/tree/5b8a95e3541be478cee18e3a52305681daa41641).

## Evidence

- [Original sealed VPS archive](rlt-rl-001a-vps-20261221.tar.gz)
- [External receipt](rlt-rl-001a-vps-20261221.receipt.txt)
- Archive SHA-256: `647ab4a7a08cf4747f600258bc2da8a0fe2c6e32b92268ac07871f1d6d858f90`
- Manifest SHA-256: `6ca5db6999941afffb144508ca24c8e23f8618db795b5d95c9687b3db8a0738e`

All 84 evidence files matched the manifest; the archive digest matched the external receipt. The pinned replay verifier and roster were retrieved from the candidate, their Git blob identities checked, and the verifier was rerun against the native reports in the uploaded archive. Exit 0, `REPLAY_VERDICT=VERIFIED`. This review checked the recorded evidence, not a second execution of the proof kernels.

## Accepted results

| Check | Result |
|---|---|
| Acceptance stages | 14/14 PASS |
| Upstream and corrected experiments | 259/259 checks each, all nine logs byte-identical |
| Mutations | 65/65 detected; three crash-based detections explicitly classified |
| Regression suite | 8/8 corrected; six expected failures on upstream, no import errors |
| Lean | 33 theorems, Lean 4.37.0-rc1; only propext, Classical.choice, Quot.sound |
| Hardening | 47/47 as registered (44 adversarial, 3 positive) |
| Negative proof control N-7 | FAIL for the registered type mismatch in all three engines |

| Module | Records | OxiLean 0.1.7 | Nanoda pinned | Nanoda patched (sensitivity) |
|---|---:|---:|---:|---:|
| RLCore | 4,463 | 4,463 PASS | 4,463 PASS | 4,463 PASS |
| RLHeat | 27,641 | 27,641 PASS | 27,641 PASS | 27,641 PASS |
| Total | 32,104 | 32,104 PASS | 32,104 PASS | 32,104 PASS |

All local and closure outcomes agree. The patched Nanoda is a sensitivity run, not a third independent implementation; the official Lean build and two distinct external checker implementations are the primary comparison.

## Research conclusions

The archive's finite formulas are correct within the audited scope. Six implementation/test defects were corrected without changing the published logs. The heat exchange is exact for the discrete law; the persistent alternating mode rules out unrestricted exact equality with sampled classical periodic heat flow, while a fixed-mode convergence bound is proved. The four stated radius-one properties do not force the coefficient 1/2 without the additional no-retention premise. Matched exact comparators refute universal cost dominance in 24 of 40 tested cells under the archive's charge model; this does not invalidate its original tabled comparisons. The classifier's claimed exhaustive trichotomy has a counterexample.

See [findings](../../findings/FINDINGS.md), [hardening report](../../HARDENING.md) and [correspondence](../../CORRESPONDENCE.md). The paper and foundational P1 were not read in this audit, Poisson nodal identity and Burgers convergence are not formalized, and no conclusion about physical observations or the entire Relational Lysis framework follows.

The evidence authenticates agreement with the registered artifact and recorded outputs; it does not establish host honesty, source-to-export fidelity beyond the recorded checks, or general checker correctness.

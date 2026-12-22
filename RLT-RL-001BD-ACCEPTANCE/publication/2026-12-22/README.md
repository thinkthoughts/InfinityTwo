# RLT-RL-001B–D2: independent VPS acceptance

**PASS — December 22, 2026.** Accepted candidate: [`e6cea62a198a6f485364864ce99bd822a8c86321`](https://github.com/thinkthoughts/InfinityTwo/commit/e6cea62a198a6f485364864ce99bd822a8c86321). This publication commit adds evidence only; it does not change the accepted candidate or upstream.

- All twelve registered stages passed on the independent VPS (Linux x86_64, Python 3.10.12, Lean 4.37.0-rc1).
- All 36 sealed files and the manifest match the receipt; the original archive is included unchanged.
- 4,727 records accepted by each of OxiLean, pinned Nanoda and patched Nanoda. Each rejects exactly the deliberately exchanged proof. The patched build is a sensitivity check, not a separate independent kernel implementation.
- 21 reporting controls and the 11 D2 faults behaved as registered; all 159 RLT library proofs were inventoried.
- The candidate's registered quotation check passed (9 commits, 179 files, 74 digests; no matches). A separate check of the archive, including decompressed replay reports, also found no registered quotation shingles.
- Comparing the developer and VPS replay records shows identical per-record outcomes. Environment-dependent logs and raw-report digests can differ.

## Evidence

- [Original VPS archive](rlt-rl-001bd-vps.tar.gz)
- [Final receipt](rlt-rl-001bd-vps-receipt.txt)
- [Consolidated acceptance instructions](../../README.md)

Archive SHA-256: `2ee3949d00f14f65e38654d124bcb68e76c99b6da834b420fc3bc1c78a656a55`.

Manifest SHA-256: `4080e2b804ed99fcf59cc392f9acc2155d8ad2329cb103781e17b8fb99bfb13a`.

## Scope

The exact finite exchange trajectories reproduce, including the unit start with fractional values. No dependence on an infinite type or a named axiom was detected in the bounded finite calculation; the correspondence to rational arithmetic still uses the larger theory. All checkers share Lean's theory. This does not establish that Lean itself is independent of infinitary commitments, nor resolve the general foundational question. A finite-model axiom set for RLT (001E) remains proposed, not accepted.

Implementation and proof generation: Claude under Dan Hawkley's direction. Independent VPS operator: Dan Hawkley. Archive inspection and publication: ChatGPT under Dan Hawkley's direction. The author's foundational concern is paraphrased; no endorsement is implied.

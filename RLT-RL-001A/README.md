# RLT-RL-001A — Independent verification and corrective engineering

Branch `rlt-rl-001a`. Developer candidate, **held for independent VPS acceptance**. Main, upstream and RLT-RV are unchanged; no upstream PR has been opened.

- [FINDINGS.md](findings/FINDINGS.md): start here
- [CORRESPONDENCE.md](CORRESPONDENCE.md): finite against continuous, equation by equation; which premises give 1/2
- [HARDENING.md](HARDENING.md): the acceptance procedure under attack
- [REGISTRATION.md](REGISTRATION.md): claims, expectations and controls, committed first
- [lean/](lean/): `core/RLCore.lean` (no Mathlib), `heat/RLHeat.lean`
- [corrections/](corrections/): patch for upstream, PR draft, proposed README wording
- [evidence/](evidence/), sealed by [SHA256SUMS](SHA256SUMS)

## Acceptance

```sh
git clone --branch rlt-rl-001a https://github.com/thinkthoughts/InfinityTwo && cd InfinityTwo
export RLT_SDK_OXILEAN_VERIFY=… RLT_SDK_OXILEAN_PROVENANCE=… RLT_SDK_NANODA_PINNED=… RLT_SDK_NANODA_PATCHED=…
RL_COMMIT=<candidate> sh RLT-RL-001A/acceptance.sh ~/rl-001a-acceptance
```

`RL_ACCEPTANCE=PASS` needs all fourteen stages, a checked seal and an archive read back against it. A missing backend gives `INCOMPLETE`. Options and exit codes are at the top of [acceptance.sh](acceptance.sh).

The procedure was hardened after `e7f8b47`: [HARDENING.md](HARDENING.md). The dry run of the earlier procedure is kept in [evidence/dryrun-011f0a7-stages.tsv](evidence/dryrun-011f0a7-stages.tsv).

AI disclosure: Claude (Anthropic) wrote the registration, tools, proofs, corrections and reports under Dan Hawkley's direction. Follows the [RLT research policy](https://github.com/thinkthoughts/rlt/blob/main/POLICY.md).

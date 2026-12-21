# RLT-RL-001A — Independent verification and corrective engineering

Branch `rlt-rl-001a`. Developer candidate, **held for independent VPS acceptance**. Main, upstream and RLT-RV are unchanged; no upstream PR has been opened.

- [FINDINGS.md](findings/FINDINGS.md): start here
- [CORRESPONDENCE.md](CORRESPONDENCE.md): finite against continuous, equation by equation; which premises give 1/2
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

`RL_ACCEPTANCE=PASS` needs every stage. Any missing backend gives `INCOMPLETE`, never `PASS`. Options and exit codes are at the top of [acceptance.sh](acceptance.sh).

AI disclosure: Claude (Anthropic) wrote the registration, tools, proofs, corrections and reports under Dan Hawkley's direction. Follows the [RLT research policy](https://github.com/thinkthoughts/rlt/blob/main/POLICY.md).

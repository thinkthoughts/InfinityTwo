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

The developer dry run at `011f0a7` (fresh clone, non-root, 83 minutes, all 13 stages PASS) is in [evidence/dryrun-011f0a7-stages.tsv](evidence/dryrun-011f0a7-stages.tsv). It ran on the development host and does not count as independent acceptance. Later commits change only the time and memory notes and one stage label in `acceptance.sh`, this file and the dry-run record.

AI disclosure: Claude (Anthropic) wrote the registration, tools, proofs, corrections and reports under Dan Hawkley's direction. Follows the [RLT research policy](https://github.com/thinkthoughts/rlt/blob/main/POLICY.md).

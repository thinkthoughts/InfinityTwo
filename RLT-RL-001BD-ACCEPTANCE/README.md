# RLT-RL-001B to 001D2 — Consolidated acceptance

Developer candidate, **held for independent acceptance**. Stages and predictions: [REGISTRATION.md](REGISTRATION.md).

```sh
git clone --branch rlt-rl-001 https://github.com/thinkthoughts/InfinityTwo && cd InfinityTwo      # a full clone: history is checked
export RLT_SDK_OXILEAN_VERIFY=… RLT_SDK_NANODA_PINNED=… RLT_SDK_NANODA_PATCHED=…                   # the backends used for 001A
RL_COMMIT=<candidate> sh RLT-RL-001BD-ACCEPTANCE/acceptance.sh ~/rl-001bd-acceptance
```

Requirements and options are at the top of [acceptance.sh](acceptance.sh). `RL_ACCEPTANCE=PASS` needs all twelve stages, a checked seal and an archive read back against it.

**Public wording.** David Swanagon's comment is paraphrased throughout, since permission to reproduce it has not been given. Stage S02 searches every commit after `74376ec` for his wording, using digests of five-word runs in [quotation-shingles.txt](quotation-shingles.txt). The unedited registration is held privately; its commit and digest are in the 001C registration.

**What a PASS establishes.** The recorded evidence is reproduced on another machine, and the new Lean modules are accepted by two further checkers. All three checkers implement the same type theory and read the same export, so their agreement leaves the author's foundational question where 001C puts it. The replay engines accept declared axioms; which axioms are used is checked in S05 to S07.

**Tried and refused**, on throwaway clones: an uncommitted change; altered evidence; a changed 001A file; a file outside the seal; and a quotation committed and later deleted. The replay judge also refuses eight altered records on every run, and nine for the control.

A developer run takes about 16 minutes on two cores with Lean and Mathlib already present.

AI disclosure: Claude (Anthropic) wrote the registrations, tools, proofs and reports under Dan Hawkley's direction.

# RLT-RL-004B — Boundary optimization and minimal representation

Built on the independently accepted RLT-RL-004A baseline (`154b036`). Read in this order:

| File | Content |
|---|---|
| `REGISTRATION.md`, `registration.json` | the registration (hypotheses H-1 to H-29, controls, limits); the machine-readable roster |
| `AMENDMENT-001.md` | registered corrections before implementation approval (primed hypotheses, H-30, frozen inputs, completeness gate) |
| `AMENDMENT-002.md` | implementation clarifications registered before measurement (transfer oracles, H-30 accounting, the nine amortization cases, every evaluation rule) |
| `PROOFS.md` | written proofs; `lean/RL4B.lean` holds the kernel-checked statements |
| `plan/` | frozen transfer inputs, published boundaries, the 004A baseline roster, axis inputs, job roster, exhaustive domains |
| `pinned/` | byte-verified copies of the published sources |
| `tools/` | the implementation; `tools/accept4b.sh COMMIT quick\|full WORKDIR` runs an independent acceptance |
| `RESULTS.md`, `evidence/dev/` | developer results and sealed evidence (after developer execution) |

Evidence classes are kept apart: `PROOF`, `PROOF-KERNEL`, `CERTIFIED-FINITE`, `INSTRUMENTED`, `MEASURED`. Every result is
finite and bounded by the registered domains; the study makes no general complexity or continuum claim. David
Swanagon's framework is paraphrased; his own formulation of the boundary questions (author items C-1 to C-7) remains
NOT_REGISTERED until he supplies it, and no request goes to him before independent acceptance.

Requirements for acceptance: git, python3 ≥ 3.10, gcc with the GMP headers, and Lean `leanprover/lean4:v4.37.0-rc1`
(core only; no Mathlib).

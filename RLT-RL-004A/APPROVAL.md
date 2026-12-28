# RLT-RL-004A — Approval record

2026-12-28, 07:15 America/Denver. Recorded before any implementation. The registration it approves is [REGISTRATION.md](REGISTRATION.md) at commit `55a9c16f5eb439eb800114bdd42ef38927cacbc5` (SHA-256 `5910909faca0be532060bbad2ddc38db7c4b08b6e8fc6087902ddbca85534a1f`). The registration's text stays as committed.

**Decision (Dan Hawkley):** registration approved, with six conditions.

| ID | Condition | How it binds the study |
|---|---|---|
| AC-1 | Circulant matrix exponentiation (CD-MC) is approved as a classical direct-evaluation comparator | CD-MC stays in the method roster as registered |
| AC-2 | 120 s CPU and 2 GiB per run, six hours total developer runtime, 2 GB evidence cap | the limits of registration §8 are fixed as approved |
| AC-3 | Cold construction, cached construction and repeated instantiation are kept distinct across methods | every record carries three phase labels, COLD, CACHE and INSTANTIATE, charged and reported separately in every tier; they are combined only in the amortized figure D-6, which keeps its parts beside it |
| AC-4 | Boundary representation overhead is specific to the registered encoding, not inherent to all possible boundary representations | every statement about D-2 or H-5 names the encoding it measured; no result is phrased as a property of boundaries in general |
| AC-5 | Timeout, memory exhaustion and mathematical disagreement are distinguished; every incomplete result is preserved | run statuses TIMEOUT, OOM, DISAGREE, ERROR, REFUSED and STOPPED are separate values; every run, complete or incomplete, keeps its record |
| AC-6 | Exact output agreement is verified before costs are compared | the cost analysis reads only cells whose agreement stage has run and passed, and fails closed otherwise |

**Authorized:** implementation, the registered experiments, sealing of the evidence, and preparation of the independent VPS acceptance procedure. Work stops at the independent VPS acceptance gate.

**Unchanged:** RLT-RL-003A's accepted scope and all earlier sealed evidence; upstream, RLT and RLT-RV; the standing exclusions (Paper III, P versus NP, Navier–Stokes regularity); no contact with David Swanagon.

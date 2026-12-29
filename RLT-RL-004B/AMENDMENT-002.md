# RLT-RL-004B — Amendment 002: implementation clarifications, registered before measurement

2026-12-28. The acceptor approved the registration as amended by Amendment 001 (commit `9da1da4`) and required three
clarifications before measurement: independent exact oracles for each transfer domain (B-1), construction across every
instance in H-30's reusable-preprocessing regime (B-2), and every sign combination and equality case of the
amortization formula (B-3). This amendment registers them together with every implementation definition the
measurement depends on (B-4 to B-20). It is committed and pushed with the tools and the generated plan before any
registered measurement runs.

**Preservation.** `REGISTRATION.md` and `AMENDMENT-001.md` are unchanged; every original and primed hypothesis keeps its
wording and prediction. `registration.json` keeps every key and gains `amendment_002`. No earlier sealed file changes.

## B-1. Independent exact oracles for every transfer domain

| Domain | Oracle | Method | Shares code with |
|---|---|---|---|
| D-HEAT | O-3 (`RLT-RL-004A/tools/o3.c`, byte-verified against the 004A seal) | integer stepping of the numerators with GMP | nothing in 004B |
| D-VISC | O-10 (`tools/transfer_oracle.c`) | φ(k) by k steps of φ ← Sφ + S⁻¹φ on GMP integers; σᵢ = φᵢ₊₁/φᵢ₋₁ in lowest terms | nothing |
| D-ADV | O-11 | each position stepped k times by C/Q from 2i + 1 in GMP rationals, then reduced into [0, 2M); count Vᵢ/Q | nothing |
| D-WAVE | O-12 | the leapfrog u(s+1)ᵢ = u(s)ᵢ₋₁ + u(s)ᵢ₊₁ − u(s−1)ᵢ from u(0) = V, u(1) = V1, GMP integers, reading u(k)/Q | nothing |
| D-LAP | O-13 | the N × N system 2uᵢ − uᵢ₋₁ − uᵢ₊₁ = 0, u₀ = A, u_N₊₁ = B by dense Gauss–Jordan elimination over ℚ (GMP) | nothing |
| D-POIS | O-14 | the same system with right side Gᵢ | nothing |

Each oracle is written from the defining equation that the archive's docstring states for its reading (the reading's
specification), never from the reading's code. The published readings compute by other methods: path weights (heat,
viscous), a closed-form displacement (advection), a parity-chain split into directions (wave), a one-pass step formula
(Laplace, Poisson).

**Certification of a transfer slice.** A slice is complete only when every frozen case was read, every case's published
output equals its oracle's output byte for byte, the oracle covers every case, and the two class counters agree in every
sub-cell: O-5a counts distinct published outputs in Python, O-5b counts distinct oracle outputs with `tools/counter.c`.
Any shortfall makes the slice INCOMPLETE, and H-27 then takes INCOMPLETE (A-8 applied to transfer). The 004A heat
oracle certifies only D-HEAT and the exhaustive heat domains.

## B-2. H-30: upstream cost counts every instance's construction

For every (pair, cell, regime, MODEL tier): U is the sum, over every request of the cell's workload, of the charges
labeled DISCOVER, COLD and CACHE; D is the sum of the charges labeled INSTANTIATE. In the reusable-preprocessing regime
(PP, axis B4) the workload is N instances with one reading each, so U includes the preprocessing once (where the method
reuses it) and the construction of all N instances. In RR, a method that rebuilds per request (RL) is charged every
rebuild in U. Phase map: COLD is construction, CACHE is preprocessing for input-independent tables and construction
for instance-dependent ones (frozen in `plan/baseline_roster.json` for the 004A methods; B-6 for the 004B ones).

## B-3. The amortization formula: all nine sign cases

**H-25″** (`PROOF`, accounting identity; evaluated beside H-25 and H-25′). With totals T_a(R) = C_a + R s_a and
T_b(R) = C_b + R s_b over reading counts R ≥ 1, ΔC = C_a − C_b, Δs = s_b − s_a and x = ΔC/Δs when Δs ≠ 0,
T_a(R) − T_b(R) = ΔC − R Δs, and:

| ΔC | Δs | Equality | a strictly lower | b strictly lower |
|---|---|---|---|---|
| + | + | at R = x when x is an integer ≥ 1 | for R > x, from ⌊x⌋ + 1 | for R < x |
| + | 0 | never | never | every R |
| + | − | never | never | every R |
| 0 | + | never (R = 0 only) | every R ≥ 1 | never |
| 0 | 0 | every R (TIE_ALL) | never | never |
| 0 | − | never | never | every R ≥ 1 |
| − | + | never | every R | never |
| − | 0 | never | every R | never |
| − | − | at R = x when x is an integer ≥ 1 | for R < x | for R > x, from ⌊x⌋ + 1 |

In the rows with a crossing, x < 1 puts every R ≥ 1 on one side: for (+, +), a is lower from R = 1; for (−, −), b is.

**Evaluation.** For every pair of methods in the R = 64 and N = 64 cells (B3, B4), the linear model is fitted from the
first two readings (s = T(2) − T(1), C = T(1) − s). When both methods' increments are constant over all 64 readings,
the formula's predicted sign of T_a − T_b at every R must equal the recorded sign at every R; any difference counts as a
formula disagreement. When increments vary, the located signs are reported and no agreement is claimed.

## B-4. Development testing, disclosed

While writing the tools, they were run only on inputs outside every registered cell (M = 7, 9, 10 rings, a 3- and
4-site box {0, 1}, crafted transfer cases with M = 5 and 7, random rank matrices) and on the crafted packaging fixtures
of N-13 to N-15. Those outputs were discarded. No registered input was read by any method, oracle or counter before this
commit.

## B-5. Exhaustive domains: additions and chunking

| ID | Domain | Purpose |
|---|---|---|
| X-F | T-4: M ∈ {3, 4}, V ∈ {0, 1, 2}ᴹ, Q ∈ {1, 2, 3, 4}, k ∈ {1, 2} | H-3 (the registration names no exhaustive T-4 domain) |
| X-P4 | M = 4, V ∈ {0, 1}⁴, k = 1 | P-4 |

**P-4, hand count, registered here before the counters run.** ker T is spanned by p = (1, 0, −1, 0) and q = (0, 1, 0, −1).
Two vectors of {0, 1}⁴ are output-equivalent exactly when they differ by ap + bq, which holds exactly when V₀ + V₂ and
V₁ + V₃ agree. Each sum takes the values 0, 1, 2, so **N = 9**.

The registered enumeration order is k outer, then Q, then V in lexicographic order of the box. Each exhaustive cell runs
in chunks of at most 4096 instances, each chunk its own process under the per-run limits; a chunk that ends otherwise
than OK leaves its cell INCOMPLETE (G-2). Every exhaustive cell is listed in `plan/exhaustive.json` with its case count.

## B-6. The 004B representations as implemented (`tools/reps.py`)

| Label | Construction (phase) | Instantiation | Applies to |
|---|---|---|---|
| R-INT | the dict {M, V, Q, k} holding the given integers (COLD, no arithmetic) | the published `heat_read` on the integers, divided by Q | T-1, T-2, T-3, T-5 |
| R-RED | g = gcd(Q, V₀, …) by Euclid's algorithm, then (V/g, Q/g) (COLD) | as R-INT | T-1, T-2, T-3, T-5 |
| R-KER | DISCOVER: the test M mod 4 = 0, once per task; COLD: the representative V − V₀p − V₁q | `heat_read` on the representative, divided by Q | T-1, T-3 with 4 ∣ M and k ≥ 1 |
| R-W | CACHE: the published `path_weights(M, k)` and their nonzero residues, once per k | Σ_d w_d V₍ᵢ₊d₎ mod M at the requested sites only, divided by Q | T-1, T-3, T-5 |
| R-ANS | COLD: IT-N streaming's numerators and `itn_finish`, stored | a copy of the stored answer (one charged copy per value) | T-1, T-3 |

The 004A methods keep their frozen labels (A-7.2). R-RANK has no axis-cell implementation: on axis cells its class
table has 2ᴹᵇ entries, beyond the limits, so it appears in the THEORETICAL block and with sizes on the exhaustive cells
only, and its cost is NOT_MEASURED (A-3.3).

**T-5 with the 004A methods.** Their serve functions return all M readings; the requested sites are selected outside
the meter, uncharged. R-W computes the requested sites only.

## B-7. The instrument

The 004A meter (`RLT-RL-004A/tools/meter.py`) is imported read-only after its seal is verified and is extended only by
subclassing (`tools/load4b.py`, class `Meter4B`): a DISCOVER phase, and rational `%` decomposed as CPython computes it
(q = ⌊(n_a d_b)/(d_a n_b)⌋, then a − bq), each integer operation charged. The published readings call the builtins
`sum` and `any`; `tools/reps.py` replaces them in the namespace with metered equivalents written in the meter's restricted
style (`any` charges one truth test per element examined). The rewrite's bookkeeping exclusion covers assignments only,
so the author's operation counters in two return expressions (`return ..., ops + M` in `viscous_read`, `M + 1` in
`_chain_means`) are charged one addition each; this is recorded as an instrument artifact of a few units per call.

## B-8. H-1's replacement test

For every case of every exhaustive heat domain and of D-HEAT, the published reading is run a second time with P replaced
by [0] × M (same length). P is CHECK-ONLY when every output is unchanged. The same test runs on every transfer slice and
is reported per domain (it is expected to change the advection outputs, whose addresses read P).

## B-9. H-28's matched cells and methods

One matched cell per domain, data from `random.Random(20261232)`, drawn in the order D-HEAT, D-VISC, D-ADV, D-WAVE,
D-LAP, D-POIS: M = N = 6, k = 6; heat, advection, wave and Poisson data in [−8, 7], viscous counts in [1, 8]; advection
C = 3, Q = 2; Laplace and Poisson ends A, B in [−8, 7]; Q = 1 elsewhere. Two methods per domain, both metered: **PUB**,
the published reading on the boundary as its constructor builds it (`pub_*` in `reps.py`, reproducing each wrapper's
output map), and **STEP**, direct stepping in exact arithmetic (`step_*`: numerator stepping for heat and viscous,
k additions of C/Q for advection, the leapfrog for wave, the tridiagonal (Thomas) elimination for Laplace and Poisson).
Verdict: H-28 is CONFIRMED when the label with the lower MODEL-UNIT total differs between at least two domains,
REFUTED when one label is lower in all six. Both outputs are checked against the domain's oracle.

## B-10. Axis inputs

`tools/plan4b.py` draws one `random.Random(20261229)` stream in the order of the frozen axis-cell list. Values are
uniform in [−2ᵇ⁻¹, 2ᵇ⁻¹). Q = 1 in every axis cell. Cell shapes:

| Axis | Task, regime | Requests |
|---|---|---|
| B1, B2, B5 | T-1, S | one vector, one request (0, k) |
| B3 T-2 | T-2, RR | one vector, stages 0 … R − 1 |
| B3 T-5 | T-5, RR | one vector, k = M, R site sets of size ⌈M/4⌉, each sorted, drawn by `sample` |
| B4 | T-3, PP | N vectors, one request (n, M) each |

A series' largest cell (R = 64, N = 64) is drawn at the series' first cell and the smaller cells take prefixes (A-2).
B1 cells form one series per k form, ordered by M. The quick subset: B1 with M ≤ 16; B2 with M ∈ {6, 8} and k ≤ 233;
B3 and B4 with M = 6; B5 with M ∈ {6, 8} and b ≤ 16; the exhaustive cells marked quick; all transfer slices; ranks for
M ≤ 32; graphs on the quick T-1 cells.

## B-11. Oracles on axis cells

O-3 runs on every axis cell; every OK method output must equal it (`tools/verify4b.py`), else DISAGREE. O-4 (004A's
invariants) runs in MEASURED mode on readings of all sites.

## B-12. Runner

`tools/run4b.py` repeats 004A's runner rules: each run its own process (120 s CPU, 2 GiB address space, 300 s wall),
two workers, a series stops a method after its first TIMEOUT or OOM, later cells recorded STOPPED, NOT_APPLICABLE jobs
recorded without running, a 6-hour budget.

## B-13. Encoding conventions, exactly

| Convention | Definition |
|---|---|
| E-SD | an integer x: one sign bit and the Elias-δ codeword of \|x\| + 1; a Fraction: its numerator as an integer, then δ(denominator); a list: δ(length + 1), then its elements; a record: its fields' values in sorted field-name order, names unencoded (the representation's schema fixes them) |
| E-FIX | per position of each field, ⌈log₂ (range size)⌉ bits; on exhaustive cells the range size is max − min + 1 over the domain for integer positions and the number of distinct values for rational positions; a field constant over the domain costs 0 |
| E-PUB | 004A §5.4 (`ser_bits` of 004A's child, imported byte-verified) |
| E-RANK | ⌈log₂ N⌉ bits per instance; shared part: the class table, its outputs under E-SD |

Stored size of a representation for a cell's workload (H-13′): header once, shared once per distinct k, instance per
vector, all under E-SD. Kraft sums (P-5) are exact rationals over the distinct instance codewords of each cell.

## B-14. N-2 sample, and N-20

The sampled AGREEMENT-ONLY check uses 8 instances of X-A M = 5, k = 1 drawn by `random.Random(20261231).sample`. N-2 is
kept exactly as registered; its predicted miss by sampling is likely to fail, since the quotient by (1, −1, 0, …) is
wrong on every instance with V₀ ≠ 0, and such a failure is reported as a finding. **N-20** (added): a scheme wrong on
exactly one instance, V* = (2, 2, 2, 2, 2) stored as (0, 0, 0, 0, 0). Predicted caught by O-8 with exactly one mismatch and
missed by the same sample.

## B-15. P-1 procedure

Every `SHA256SUMS` tracked outside `RLT-RL-004B/` is verified. Two pre-existing properties are registered here:
`RLT-RL-001BD-ACCEPTANCE/SHA256SUMS` lists paths relative to the repository root and is verified from there; and
`RLT-RL-003A/SHA256SUMS` lists one untracked bytecode file, `./tools/__pycache__/pvnp_prim.cpython-313.pyc`, documented in
`RLT-RL-ACCEPT-003A/CORRECTION-002.md`, reported as KNOWN_DOCUMENTED. `RLT-RL-001A/baseline/SOURCE-SHA256SUMS` is a pin of
upstream source bytes, not a seal of this tree; it is verified against the blobs of upstream commit `b79c427`. P-1
passes when every other manifest entry and every pinned source verifies,
`git diff 154b036 -- . ':!RLT-RL-004B'` is empty and the worktree outside `RLT-RL-004B/` is clean.

## B-16. Evaluation rules

| Hypothesis | Cells | Rule |
|---|---|---|
| H-1 | every exhaustive heat cell, D-HEAT, the published heat boundary | P equals [2i + 1]; Boundary.used holds P; B-8 leaves every output unchanged |
| H-2 | the registered instances; the six published boundaries | len(V) = M by the constructor; N-12 reported beside |
| H-3 | X-F; Lean `reading_scale` | Q witness pair; R-RED decodes every instance; an equal-V/Q pair with different (V, Q) |
| H-4 | X-D | k witness pair |
| H-5 | O-6 for M = 3 … 128; exhaustive heat cells; Lean `step_p`, `step_q` | rank T = M − 2 (4 ∣ M) or M; rank T² = rank T; R-KER sufficient on 4 ∣ M, k ≥ 1 cells; N = \|D\| elsewhere |
| H-8, H-8′ | X-A, X-B, X-C, X-P4 | N = \|D\| exactly when 4 ∤ M or k = 0, each cell through the gate |
| H-9, H-9′ | X-C (box B(M, 2)) | largest class ≤ 2²ᵇ; log₂ N ≥ Mb − 2b |
| H-10, H-10′ | every instance of the T-1 and T-6 exhaustive cells and every T-1 axis cell (the cells registered when H-10 was written) | the itemized E-PUB difference, exact per instance; X-F (added later) is reported as an observation outside the hypothesis |
| H-11, H-11′ | exhaustive cells whose box size is a power of two (X-B, X-C, X-P4), the form B(M, b) the bound is stated for | R-INT's E-FIX instance bits equal ⌈log₂ N⌉ when 4 ∤ M or k = 0; R-KER within M − 2 bits of Mb − 2b; X-A gaps reported outside the prediction |
| H-12 | T-1 axis cells with RL and R-INT OK | U(R-INT) < U(RL) and D(R-INT) ≤ D(RL) in every MODEL tier |
| H-13 | axis cells by regime | as written: CONFIRMED where some cell has three different minimizers, REFUTED where one representation wins all three everywhere, **UNCLASSIFIED** otherwise (a verdict added here for the gap A-4 names) |
| H-13′ | axis cells by regime and tier | A-4; a cell with any applicable record not OK is INCOMPLETE (G-5) |
| H-14 | T-1 axis cells with 4 ∣ M, k ≥ 1 | total(R-KER) > total(R-RED), MODEL-UNIT |
| H-15, H-15′ | B3 series | as written on the grid; primed from the R = 64 cells' cumulative totals |
| H-16, H-16′ | B4 series, M = 64 | "with reusable preprocessing" = CD-B, CD-MD, CD-MC, R-W; as written on the grid; primed from prefix sums |
| H-17 | the frozen 972 records | exact equality |
| H-20 | T-1 axis cells | four graphs agree with O-3, pairwise different node counts |
| H-21 | B2, M = 6 | RL > CD-MC at k ∈ {233, 1024, 10⁴}; RL > 10 CD-MC at k = 10⁴ |
| H-22, H-22′ | X-A instances for M = 3 … 8, k ∈ {0, 1, 2, 3} | A-5 |
| H-23 | every axis cell, MODEL-UNIT | F-1 REFUTED when any pair is dominated in (U, D) |
| H-24 | every axis cell, MODEL-UNIT | F-2 CONFIRMED when every total lies within ±10% of the cell's median |
| H-25, H-25′, H-25″ | pairs in the R = 64 and N = 64 cells | B-3 |
| H-26 | the six frozen published boundaries | P equals its site-count rule; one entry per site in every list |
| H-27 | the frozen slices | per sub-cell, N < cases means reducible; B-1's certification |
| H-28 | B-9 | B-9 |
| H-30a to c | every axis record, every regime and MODEL tier | B-2 |

BAND_TIE for MEASURED figures is ±5%; MEASURED figures carry no verdict.

## B-17. Kernel checks without Mathlib

O-7 runs core Lean 4 (`leanprover/lean4:v4.37.0-rc1`, the toolchain pinned for RLT-RL-001A) on `lean/RL4B.lean`, with no
library dependency: `positions_length`, `positions_det` (H-1), `iter_scale`, `reading_scale` (H-3), `step_p`, `step_q`
(H-5, the kernel vectors for every M with 4 ∣ M), `unique_of_acyclic` (H-18′, uniqueness; existence by the evaluator),
`cu1`, `cm1` (H-19′). `#print axioms` is recorded for each; a statement that depends on any axiom outside propext,
Classical.choice and Quot.sound, or fails, is PROOF_OPEN. The kernel dimension for general M and C-U2, C-N1 rest on the
written proofs in `PROOFS.md` and on O-6 for the registered M.

## B-18. Evidence layout

Developer evidence goes to `evidence/dev/` (runs, every experiment's JSON, verification, analysis, controls, logs,
stage record) and `evidence/dev/quick/` (the quick-mode analysis and controls for the quick acceptance comparison).
`tools/pipeline4b.sh` runs every stage from a clean checkout and checks the checkout clean before and after;
`tools/accept4b.sh` clones a commit, verifies the seal, runs the pipeline, compares strictly (`tools/compare4b.py`, with
the machine-dependent fields named in its header) and writes the receipt (`tools/receipt4b.py`).

## B-19. Unchanged

Scope, limits, exclusions, every prediction, the attribution rule and the standing rule that no request goes to the
author, and nothing is published, before independent acceptance.

## B-20. Next

Developer execution, sealing and push, then a stop for independent review and VPS acceptance.

# RLT-RL-004B — developer results

Developer candidate for independent review and VPS acceptance. Registration `63c85ee`, Amendment 001 `9da1da4`,
Amendment 002 with the implementation `f3a13f7` (pushed before any registered measurement), fixes F-1 to F-5 in the
analysis, verification and developer-run scripts only (`FIXES.md`; no method, oracle, counter, input or rule changed).
The sealed evidence in `evidence/dev/` comes from a fresh clone of `831c1d3` (`tools/devrun4b.sh`: the full pipeline,
then the quick-mode analysis on the quick records). Three earlier full executions, from fresh clones of `f3a13f7`,
`34a0224` and `fb9519e`, gave records strictly identical to it under `tools/compare4b.py` (3,654 axis records and every
experiment JSON the same, no machine-dependent status difference). A developer dry run of `tools/accept4b.sh` in quick
mode, from GitHub at `6a3a245`, replays strictly identical to this evidence (2,175 records and every JSON the same);
that dry run is what found F-4 and F-5. Every result below is finite and holds on the registered domains only.

## 1. Run

| Item | Value |
|---|---|
| Machine | the two-core developer workspace; CPython 3.13.18, gcc, GMP 6.3.0, Lean 4.37.0-rc1 (core) |
| Wall time | 13 min 30 s from clone to the end of the quick-mode analysis (limit 6 h); exhaustive domains under 3 min (limit 2 h); Lean under 2 s (limit 30 min); quick acceptance about 4 min (limit 30 min) |
| Axis jobs | 3,654 records: 3,471 OK (3,345 method runs and 126 O-3 oracle runs), 182 NOT_APPLICABLE, 1 TIMEOUT (CD-MD, MODEL, `B3:M64:T-2:R64`: 64 dense matrix powers exceed 120 s CPU) |
| Agreement | every OK axis output equals O-3's: 3,345 agree, 0 disagree |
| Exhaustive cases | 196,781 instances in 42 cells, every cell complete through the gate G-1 to G-4 |
| Transfer cases | 34,404 frozen cases in 7 slices, every case equal to its independent exact oracle |
| Evidence | 0.87 MB after compression (`evidence/dev/`), within the 2 GB allowance |

## 2. Verdicts

Evidence class in brackets. Primed hypotheses are evaluated beside their originals; refuted predictions keep their
registered wording.

| ID | Verdict | Finding |
|---|---|---|
| H-1 | CONFIRMED [PROOF; CERTIFIED-FINITE] | P equals [2i + 1] in the published heat boundary; the reading consumes P only in its length test: with P replaced by [0] × M, every output of every exhaustive heat case and of D-HEAT is unchanged. P is DERIVABLE and CHECK-ONLY |
| H-2 | CONFIRMED [PROOF] | the constructor gives len(V) = M everywhere. The published `read_heat` reads V[:M], so it accepts a V one entry too long and truncates it (N-12); R-INT refuses it |
| H-3 | PROVED [PROOF, PROOF-KERNEL `reading_scale`] | on X-F (T-4) Q has a witness pair, and (V/g, Q/g) decodes all 864 instances exactly |
| H-4 | PROVED [PROOF] | X-D witness: same V, stages differ, outputs differ |
| H-5 | PROVED [PROOF, PROOF-KERNEL `step_p`, `step_q`; CERTIFIED-FINITE] | rank T = M − 2 exactly when 4 ∣ M (M otherwise) and rank T² = rank T for every M = 3 … 128; R-KER decodes every instance of every 4 ∣ M, k ≥ 1 cell |
| H-6 | PROVED [PROOF] | definitional |
| H-7, H-7′ | PROVED [PROOF] | Kraft sums ≤ 1 for every E-SD and E-RANK code (P-5); Huffman Kraft sum 1 and H ≤ mean < H + 1 in every cell (P-10) |
| H-8, H-8′ | CONFIRMED [CERTIFIED-FINITE] | N = \|D\| exactly in the cells with 4 ∤ M or k = 0 (table 3.1); both counters agree in all 42 cells |
| H-9, H-9′ | PROVED [PROOF; CERTIFIED-FINITE] | on X-C the largest class has exactly 16 = 2²ᵇ points |
| H-10, H-10′ | CONFIRMED [CERTIFIED-FINITE] | the itemized E-PUB difference holds on all 196,013 registered instances; on X-F (added after H-10 was written) it fails on 100 of 864 instances, exactly those with g > 1, where R-RED also saves the gcd: an observation outside the hypothesis |
| H-11, H-11′ | CONFIRMED [PROOF; CERTIFIED-FINITE] | on the power-of-two boxes R-INT attains ⌈log₂ N⌉ when the reading is injective, and R-KER stays within M − 2 bits of Mb − 2b (on X-C M = 8 it uses exactly M − 2 = 6 bits more) |
| H-12 | CONFIRMED [INSTRUMENTED] | R-INT builds for less than R-PUB and reads for no more, in every MODEL tier, on all 96 T-1 cells |
| H-13 | CONFIRMED (as written) | some cell of every regime has three different minimizers |
| H-13′ | THREE_WITH_TIES [INSTRUMENTED] | STRICT_THREE in S and PP in every MODEL tier. In RR the smallest stored size is always tied between R-INT and R-RED, so the strict form never occurs; three different minimizers occur with that tie (for example `B3:M64:T-5:R2`: size R-INT or R-RED, instantiation R-STG, total R-W). One RR cell INCOMPLETE (the TIMEOUT) |
| H-14 | **REFUTED** [INSTRUMENTED] | R-KER's total is below R-RED's in 57 of 60 cells: R-RED's gcd pass (Euclid over M + 1 values) costs more than forming the representative |
| H-15, H-15′ | CONFIRMED [INSTRUMENTED] | T-5: R-W below RL from R_lt = 1 (M = 6 and 64); T-2: retaining iteration lowest from R_lt = 3 |
| H-16, H-16′ | CONFIRMED [INSTRUMENTED] | reusable preprocessing becomes cheapest from N_lt = 15 at M = 64 (and N_lt = 9 at M = 6); first grid point N = 16 |
| H-17 | CONFIRMED [INSTRUMENTED] | the 972 frozen 004A MODEL records reproduce exactly from 004A's own runner |
| H-18, H-18′ | PROVED [PROOF-KERNEL `unique_of_acyclic`] | axioms: propext, Classical.choice, Quot.sound |
| H-19 | **REFUTED** (as written) | necessity clause refuted by C-U1 and C-U2 (cyclic, uniquely determined); its example u = Tu (a line of solutions) holds |
| H-19′ | PROVED [PROOF; CERTIFIED-FINITE; PROOF-KERNEL `cu1`, `cm1`] | C-U2 unique, C-M2 a line, C-N1 empty, for every registered M ≤ 128 |
| H-20 | **REFUTED** under the registered B-16 rule [CERTIFIED-FINITE] | the four acyclic graphs give O-3's output exactly on all 96 T-1 cells, and in 12 cells two of them have equal node counts (their edge counts always differ). The as-written refutation clauses, a DISAGREE or coinciding graphs, are both unmet |
| H-21 | CONFIRMED [INSTRUMENTED] | at M = 6, RL against CD-MC: 2,246 against 2,053 (k = 233), 8,588 against 1,920 (k = 1,024), 80,400 against 2,995 (k = 10⁴, a factor 26.8) |
| H-22 | CONFIRMED (as written) | an acyclic derivation of the heat boundary exists with M from len(V) and P from M; it takes M, k, Q as further roots |
| H-22′ | CONFIRMED [PROOF; CERTIFIED-FINITE] | the σ-closure is {1, 2, ½}, invariant across all 39,312 registered X-A instances (M = 3 … 8, k ∈ {0, 1, 2, 3}); no boundary component is σ-determined; P's ancestors are σ and M |
| H-23 | REFUTED (as predicted) [INSTRUMENTED] | F-1 fails: 1,241 dominated (U, D) pairs |
| H-24 | REFUTED (as predicted) [INSTRUMENTED] | F-2 fails: in all 126 cells some total lies outside ±10% of the median |
| H-25, H-25′, H-25″ | PROVED [PROOF] | 401 pairs located; in the 140 with constant increments the formula's sign matches the record at every reading count; eight of the nine sign cases occur (all but (+, 0)) |
| H-26 | CONFIRMED [PROOF; CERTIFIED-FINITE] | in all six published boundaries P is its site-count rule and every list has one entry per site; every published reading agrees with its independent oracle |
| H-27 | CONFIRMED [CERTIFIED-FINITE] | table 3.3 |
| H-28 | CONFIRMED [INSTRUMENTED] | the cheaper of PUB and STEP: PUB for advection, Laplace, Poisson; STEP for heat, viscous, wave |
| H-29 | CONFIRMED (cross-reference) | consistent with 003A's accepted finding; nothing re-measured |
| H-30a | REFUTED (as predicted) | U ≤ D fails in every regime (for example CD-MC and the retaining methods in PP) |
| H-30b | REFUTED (as predicted) | U ≥ D fails in every regime (for example IT-N streaming, U = 0) |
| H-30c | CONFIRMED | both signs of U − D occur in every regime and tier |

## 3. Tables

### 3.1 Output classes on the exhaustive heat domains (O-5a = O-5b in every cell)

| Cells | N / \|D\| |
|---|---|
| X-A, 4 ∤ M (M = 3, 5, 6, 7), every k | N = \|D\| (27, 243, 729, 2,187) |
| X-A, M = 4, k ≥ 1 | 25 / 81 |
| X-A, M = 8, k ≥ 1 | 4,225 / 6,561 |
| X-A, k = 0 | N = \|D\| |
| X-B, M = 12, k ∈ {1, 3} | 3,969 / 4,096 (k = 0: 4,096) |
| X-C, M = 4 / M = 8 | 49 / 256; 30,625 / 65,536 |
| X-D (T-6) | 2,673 / 2,916 |
| X-F (T-4), M = 3 / M = 4 | 91 / 108; 78 / 324 |
| X-P4 | 9 / 16, the registered hand count (P-4) |

### 3.2 Size against cost: three answers in one cell

`B1:k=M:M64` (T-1, one reading, MODEL-UNIT; size E-SD of header + shared + instance):

| Representation (method) | Stored bits | U | D | Total |
|---|---:|---:|---:|---:|
| R-INT | 422 | 0 | 24,497 | **24,497** |
| R-RED | 422 | 505 | 24,496 | 25,001 |
| R-KER | 447 | 266 | 24,566 | 24,832 |
| R-ANS | 9,111 | 24,911 | **64** | 24,975 |
| R-PUB (RL) | 1,205 | 128 | 29,361 | 29,489 |
| R-CIRC (CD-MC) | 2,672 | 115,305 | 16,719 | 132,024 |
| R-STG (IT-N retaining) | 173,383 | 24,705 | 335 | 25,040 |

Smallest stored: R-INT and R-RED (tied); cheapest reading: R-ANS; cheapest total: R-INT. On the 8-site cell
`B1:k=3:M8` the three are R-KER, R-ANS and R-INT, all different (STRICT_THREE). Under E-FIX on X-C (M = 8, b = 2)
R-KER needs 18 bits against R-INT's 16 and the bound ⌈log₂ N⌉ = 15: forming the class representative coordinate by
coordinate costs one bit per coordinate, so the quotient representation is smaller in FL bits only when M < 2b + 2.
The smallest representation, the cheapest instantiation and the cheapest total are three separate questions with
three separate answers in these cells.

### 3.3 Transfer: what each boundary's reading distinguishes

| Domain | Sub-cells | N / cases | Reducible | Prediction |
|---|---|---|---|---|
| D-HEAT | M = 4, 8 | 25 / 81; 4,225 / 6,561 | yes | yes, exactly when 4 ∣ M |
| D-HEAT | M = 5, 6 | N = cases | no | holds |
| D-VISC | M = 4 | **1 / 81** | yes | holds |
| D-VISC | M = 5 / M = 6 | 241 / 243; 625 / 729 | yes | holds |
| D-ADV | S1 (C, Q fixed) | N = cases | no | holds |
| D-ADV | S2 (joint) | 100 / 108; 308 / 324 | yes | holds |
| D-POIS | every (N, A, B) | N = cases | no | holds |
| D-WAVE | k = 0, 1 / k = 2 | 2ᴹ / 2²ᴹ; 100, 464, 1,600 / 2²ᴹ | yes | measured |
| D-LAP | N = 1 / N = 2, 3 | 9 / 25; 25 / 25 | yes for N = 1 | measured |

On a 4-site ring the viscous reading returns 1 at every site for every positive φ and every k ≥ 1:
(Tφ)ᵢ₊₁ and (Tφ)ᵢ₋₁ are both (φᵢ + φᵢ₊₂)/2 when M = 4. The wave reading at k = 0 and k = 1 returns V and V1
respectively, so the other half of the boundary is unread there.

## 4. Controls

All positive controls P-1 to P-11 behaved as predicted: every earlier manifest and the RLT-RL-001A source pin verify,
nothing outside `RLT-RL-004B/` changed, the 004A reproduction and harness checks are exact, P-4's hand count of 9 equals
both counters. All adversarial controls behaved as predicted except two, kept as findings:

| Control | Predicted | Observed |
|---|---|---|
| N-2 | the lossy quotient caught by O-8, missed by the 8-instance sample | caught by O-8 (162 of 243) and **caught by the sample** (5 of 8), as Amendment 002 B-14 anticipated |
| N-20 | the one-instance fault caught by O-8, missed by the sample | caught by O-8 (exactly 1 mismatch) and **caught by the sample**: the sample (seed 20261231) contains index 242, the faulty instance itself, a chance of 8/243 |

Both controls still show what they were built to show: O-8's exhaustive decoding catches every fault. The predicted
blind spot of sampling did not occur in this draw.

## 5. Answers to the registered questions, within the evidence

1. **Sufficiency** (H-1 to H-6): relative to each task, the heat boundary's P and the domain-fixed fields are redundant,
   M is derivable, Q and k are indispensable exactly when the task varies them, and V is indispensable unless 4 ∣ M and
   k ≥ 1, where it is reducible to a rank-(M − 2) quotient.
2. **Size bounds** (H-7 to H-11): ⌈log₂ N⌉ is the FL and UD bound; the exhaustive counts and Huffman means give the exact
   theoretical minimum per cell; the representations come within the predicted gaps.
3. **Size and cost separate** (H-12 to H-16, H-13′): different representations minimize size, instantiation and total;
   the reduced representation (R-KER) is cheaper than R-RED to use (H-14 refuted) and, under E-FIX, not always smaller.
4. **Acyclic derivation** (H-18 to H-22′): it fixes each derived value uniquely; uniqueness also holds for some cyclic
   specifications (H-19 refuted as written); four acyclic derivations of the same output differ in total cost by a factor
   up to 26.8 at M = 6 (H-21); a single starting node determines only rule constants (H-22′).
5. **Construction against evaluation** (H-23 to H-25″, H-30): no monotone trade-off and no conservation; amortization is
   an identity whose break-evens the records locate exactly; both signs of upstream minus downstream cost occur. The
   author's own inequality is still to be supplied (C-4) and will be tested on fresh inputs (seed 20261230).
6. **Transfer** (H-26 to H-28): representation-level properties transfer (P derivable from the site count in all six
   boundaries); reducibility and cost orderings depend on the reading.

## 6. Quick mode

The quick subset (Amendment 002, B-10) covers 75 axis cells, 27 exhaustive cells, every transfer slice, ranks for
M ≤ 32 and the quick graphs. Hypotheses whose registered cells lie outside it (for example H-16 at M = 64, H-21 at
k = 10⁴) take INCOMPLETE in quick mode; `evidence/dev/quick/` holds the developer's quick-mode verdicts, against which
a quick replay is compared.

## 7. Open items and stop

Author items C-1 to C-7 (with 004A B-1 to B-10 and 003A S-1 to S-8) remain NOT_REGISTERED. No author outreach and no
website publication before independent acceptance. Next: independent review of this candidate and VPS acceptance with
`tools/accept4b.sh <candidate commit> quick|full WORKDIR`, compared strictly against `evidence/dev/`.

# Correction 004 — Conclusions

The rules and predictions were registered in [../CORRECTION-004.md](../CORRECTION-004.md) at commit `dda7705`, before any implementation. This file reports each prediction as CONFIRMED or REFUTED, and says whether each published conclusion of RLT-RL-003A survives, survives in part, or fails.

All figures are in [evidence/controls004.json](evidence/controls004.json). The sealed evidence of candidate `8a02d03` is read and left as it is.

## What was recomputed

| Layer | Runs | Tool | Tier |
|---|---:|---|---|
| every finished M-C run | 3,477 | `c/mc004.c` (R-04, R-05) | MODEL-UNIT, MODEL-LOG, MODEL-WORD |
| O-CE1 without ENUM, every F1 and F2 instance with ENUM | 169 | `c/mc004.c` | MODEL |
| every finished A-COMP and A-PROD plain M-PY run | 1,254 | `tools/mpy_child004.py` (R-01, R-02) | answers exact; phase CPU MEASURED |
| every sealed `h14-read` run | 66 | `tools/ast_charge.py` (R-03) | MODEL-UNIT, MODEL-LOG |

The M-C and AST layers are deterministic. A-CL, O-SAT, the oracle, the certificates, H-13 and the primitive runs fall outside every rule and were left as sealed.

**Per-rule diffs:**
- `c/mc004.diff` against `c/mc.sealed.c`, a byte copy of the candidate's `mc.c`;
- `tools/mpy_child004.diff` against the candidate's `mpy_child.py`.

## Predictions

| Objection | Prediction | Verdict | Figures |
|---|---|---|---|
| B-04 | O-BDD construct rises by 2^20 + (m+1)·2^18 + Σ(2^20 + 2c) over growths | **CONFIRMED** | exact on all 768 O-BDD runs, UNIT and LOG |
| B-04 | O-BDD count rises by peak nodes | **CONFIRMED** | all runs |
| B-04 | O-CNT count rises by n | **CONFIRMED** | 410 of 410 |
| B-04 | A-COMP bands rise by n + 2, construct by 2 · calls of `go` | **CONFIRMED** | 1,020 of 1,020 |
| B-04 | O-DPLL search rises by 3 + 2P + 4 · branches | **CONFIRMED** | 811 of 811 |
| B-04 | F1 m = 8: O-BDD 3,408,666; A-COMP 403,147,155 | **CONFIRMED** | exact |
| B-04 | F1 m = 5: A-COMP 787,575 and O-BDD 2,621,750 | **REFUTED** | O-BDD is 2,621,742. The registered figure carries an arithmetic slip of +8; the per-run formula above holds at m = 5 |
| B-04 | F1 m = 6: A-COMP 6,417,920 and O-BDD 2,884,024 | **CONFIRMED** | exact |
| B-04 | crossover: O-BDD above A-COMP for m ≤ 5, below from m = 6 | **CONFIRMED** | m = 1 … 8 |
| B-04 | F1 m = 8 ratio A-COMP / O-BDD about 118 | **CONFIRMED** | 118.27 |
| B-05 | O-CE1 construct equal with and without ENUM | **CONFIRMED** | 169 of 169 (control P4-4) |
| B-05 | O-CE1 construct with ENUM falls by one per stored cube; F1 m = 8 gives 641,317 | **CONFIRMED** | all runs; ENUM rises by cubes + growth moves (F1 m = 8: +6,561 + 7,168) |
| B-03 | MODEL-UNIT constant across b and above 97 | **CONFIRMED** | 233 (WORKED), 234 (SECOND) at every b |
| B-03 | MODEL-LOG linear in b, zero residual, slope ≥ 151 / ≥ 154 | **CONFIRMED** | slopes exactly 151 and 154, residual 0; intercepts at b = 0 are 989 and 966 (sealed 484 and 464) |
| B-02 | counts and model-set hashes identical to the sealed records | **CONFIRMED** | 1,254 of 1,254, with every other answer field too |
| B-01 | every M-PY witness accepted by `check_model` | **CONFIRMED** | 996 certified, 678 of them a different witness from the sealed one |
| B-01 | M-PY DECIDE CPU no greater on every run with ≥ 1,000 cubes (MEASURED) | **CONFIRMED** | 309 of 309; median ratio 0.011 |
| B-02 | ENUM CPU falls on every T3 row with sealed ENUM ≥ 0.05 s (MEASURED) | **CONFIRMED** | 4 of 4 rows (below) |

**20 confirmed, 1 refuted.** The refuted prediction is an error of the registration's own arithmetic. It is reported here as registered and left uncorrected.

### T3 under R-02 (F1, M-PY phase CPU seconds, MEASURED)

| Row | Sealed ENUM, with hash | R-02 ENUM | R-02 CERTIFY |
|---|---:|---:|---:|
| `compose` enum, m = 6 | 0.137 | 0.075 | 0.072 |
| `compose` enum, m = 7 | 1.70 | 0.608 | 0.531 |
| `produce` enum, m = 5 | 0.0512 | 0.0252 | 0.0108 |
| `produce` enum, m = 6 | 0.255 | 0.170 | 0.0755 |

The rows below 0.05 s lie under the registered noise floor and carry no prediction.

## Controls

| Control | Result | Detail |
|---|---|---|
| P4-1 | PASS | 3,477 M-C runs: every non-charge field equals the sealed record, using the E-1 value for O-DPLL:first peaks. `frames_popped` is a new field, the counter P of R-04(b) |
| P4-2 | PASS | known function: MODEL-UNIT 65, as computed by hand |
| P4-3 | PASS | 66 instrumented readings: output identical to the uninstrumented reading and to the sealed RAM count 46 |
| P4-4 | PASS | 169 O-CE1 pairs: construct equal with and without ENUM |
| A4-1 | PASS | mutant without the per-clause cache charge: construct short by exactly 3 · 2^18 = 786,432 on F1 m = 3 |
| A4-2 | PASS | hidden integer loop of 2^b: MODEL-UNIT 257 at b = 8 and 4,097 at b = 12 |
| A4-3 | PASS | F1 m = 7: the sealed DECIDE examines all 352,947 cubes, R-01 examines 1; the sealed DECIDE is flagged non-conforming |
| A4-4 | PASS | the phase audit flags the sealed child's two hashing ENUM phases (lines 132 and 177) and finds none in `mpy_child004.py`; all 1,254 rerun records carry a separate CERTIFY phase |

## Deviations, kept as found

- **I-4, rerun-harness race.** In attempt 1 of the M-C rerun, the two worker threads shared one temporary instance path per (instance, order). Fifty-nine runs exited nonzero because the other job had removed their file. Each job now gets its own path, and only those 59 were rerun (attempt 2, marked `"attempt": 2`). Every one finished. Attempt 1 and its failed keys are kept:
  - `evidence/c004.attempt1.jsonl`
  - `evidence/c004.attempt1-failed-keys.jsonl`
- **Registration count.** B-03 says 68 `h14-read` runs. The sealed evidence holds 66, two bases × 33 values of b, and all 66 were recomputed.
- **I-5, verification script.** The first fresh-clone run of `verify004.sh` compared `mc004.diff` byte for byte, and a diff's header carries file times, which a clone resets. The check now compares diff bodies, and every check exits on failure. That first run is otherwise reported in the commit after it: VERIFY004=SAME, CONTROLS004=PASS.
- **MEASURED sharing.** Attempt 2 of the M-C rerun ran beside the first M-PY reruns, about 230 records. Their phase times shared the two cores. Both directional predictions held regardless.

## Do the published conclusions survive?

| RLT-RL-003A conclusion | Verdict | Under Correction 004 |
|---|---|---|
| `boundaries` is an exact, invertible re-encoding (H-1′) | **survives** | no rule touches it |
| construction cost tracks the search: Tseitin V = 20, `compose` 3,143,679 calls | **survives** | MODEL-UNIT 216,962,032 → 223,249,390; the calls, the empty answer and the CaDiCaL/DRAT comparison are unchanged |
| the flat cube family is large where models are many (F1 m = 8, 2,470,629 cubes; ROBDD 26 nodes) | **survives** | these are representation sizes; R-04 changes construction charges only |
| counting and NTH through `produce` emit models (H-9, H-10) | **survives** | emission counts are unchanged; O-DPLL:all search rises 384,800,509 → 430,918,914 |
| F1 m = 8 matched table, construction column | **survives in part** | A-COMP 391,343,041 → 403,147,155; O-CE1 647,878 → 641,317; O-BDD 794 → 3,408,666. A-COMP still costs most at m = 8, by about 118 × over O-BDD |
| F1 m = 8 matched table, readings | **survives in part** | O-BDD COUNT 72 → 182; O-CNT 300,125 → 300,149; A-PROD DECIDE 1,077 → 1,178; O-CE1 ENUM 210,003,465 → 210,017,194; A-COMP DECIDE 25, COUNT and NTH unchanged |
| A-COMP versus O-BDD construction, every instance (an implicit comparison; RESULTS states it only at F1 m = 8) | **reverses on 434 of 732 matched pairs** | O-BDD's fixed tables (2^20 + (m+1) · 2^18 element initializations) now count. On small and middle-sized instances O-BDD's construction costs more than A-COMP's. The size of that table is our comparator's design choice: see the open question below |
| H-8: `produce_first` 1,077 against A-COMP's whole construction | **survives** | 1,178 against 403,147,155 |
| H-14 structural reading: RAM 46, MODEL-UNIT 97, MODEL-LOG slope 151 / 154 | **survives in part** | the archive's count stays constant, and the slopes are exactly as published. The constant 97 was an undercount: charging every integer operation gives 233 / 234 |
| T3 ENUM column (A-COMP and A-PROD "with hash") | **survives** | without the hash, A-COMP and A-PROD ENUM finish faster than all four A-CL methods at m = 6, and A-COMP faster than `enumerate_all` at m = 7 (the one A-CL method run there), by wider margins than published |
| H-2 … H-7, H-9 … H-13, certification counts | **survive** | answers, counts, hashes, Ledger fields and certificates are identical |

## Open question for the acceptor (outside this correction's rules)

R-04(a) charges every element our O-BDD initializes: a fixed unique table of 2^20 entries, and a computed table of 2^18 entries cleared before every clause. These sizes are our comparator's choice. A table sized to the instance would cut the charge, and so would a cache invalidated by generation number instead of clearing. Correction 004 charges the comparator as built and sealed. Whether a smaller-table comparator should be registered as a further control, and how its tables would be sized, is a question for the acceptor. It is recorded here, and nothing in this correction depends on its answer.

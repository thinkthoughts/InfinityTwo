# RLT-RL-001A — Acceptance hardening: result

2026-12-20. [Registration](HARDENING-REGISTRATION.md) `e857bce`, before any control ran. Baseline `e7f8b4775a1629c5f471dae4498bc2e36752f047`. Developer evidence; independent VPS acceptance is pending.

| | Baseline `e7f8b47` | Corrected |
|---|---|---|
| 44 adversarial controls | 40 wrongly accepted, 3 refused, 1 INCOMPLETE where FAIL is required | 44 with the required verdict |
| 3 positive controls | accepted | accepted |

All 47 baseline predictions were met. Records: [baseline](hardening/baseline-e7f8b47.json), [corrected](hardening/corrected.json).

## Corrections

| Gap | Correction |
|---|---|
| AH-1 Rosters | [roster.json.gz](reciprocal/roster.json.gz) fixes both modules, three engines, all 32,104 records in order with their members, 33 theorems with statement digests and axioms, and N-7. [verify.py](reciprocal/verify.py) requires exactly that, local and closure |
| AH-2 Outcomes | every outcome must be present and in the vocabulary. The verdict names what was found: FAIL, ERROR, TIMEOUT, UNSUPPORTED or NOT_RUN. Each engine's own report is now kept, and the verifier derives every local outcome from it again without RLT-RV |
| AH-3 N-7 | exactly one record rejected, in every engine, with the registered type-mismatch diagnostic, on the registered altered export `dc268b4e…a9c8` |
| AH-4 Seal | [finalize.py](finalize.py) requires the fourteen stages once each and in order, seals, checks the seal, archives, reads the archive back and compares it. Only then does it report. The verdict stands in a receipt outside the archive |
| AH-5 N-8 | the six registered tests must fail on upstream, with no import error |

RLT-RV is unchanged at `5b8a95e3541be478cee18e3a52305681daa41641`. As in O2, its `run_backend` is called through a recorder that passes the result on untouched. `Scripts/`, `tests/`, both Lean modules, the export digests and the upstream patch are byte-identical to the baseline. No new defect was found in them.

## Found on the way

The first run of the corrected tree gave [45 of 47](hardening/first-run-45-of-47.json).

- **F08:** the stand-in `tar` was meant to leave a file out, and its pattern matched nothing. The control was empty; the stand-in was corrected, and the required verdict was unchanged.
- **P03:** the regression tests can be imported only from the repository root. The harness ran elsewhere, so the baseline's "upstream rejected" there was an import error counted as success, which is AH-5 itself. S08 and S09 now set the directory. The earlier dry run was started from the root, and its log shows the eight tests running and the six registered ones failing.

## Limits

- The verifier holds a record to its registration. It cannot show that an engine was honest, or that someone who controls the host did not forge a whole consistent record. The executables' digests are recorded for comparison with the accepted ones.
- Closure outcomes come from RLT-RV. The verifier checks them against the local outcomes: when every record is PASS, every closure must be.
- All engines read the same export bytes.

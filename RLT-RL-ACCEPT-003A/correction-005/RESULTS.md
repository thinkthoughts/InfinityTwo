# Correction 005 — Results

Registered at `cbec71c`; Addendum 1 (G-07b) at `5fac4b9`. Implementation at `fd9a923`. Rules, gaps and controls are in [../CORRECTION-005.md](../CORRECTION-005.md).

## Reproduction

All 15 gaps reproduce on the tools at the base commit `093bfdd`. That is G-01 … G-14 as registered, plus G-07b from Addendum 1.

| Gap | Base-commit tool, on the adversarial input |
|---|---|
| G-01 | `py004.jsonl` absent: VERIFY004=SAME |
| G-02 | `c004.jsonl` cut to 100 of 3,477 records: VERIFY004=SAME |
| G-03 | a duplicated record, fresh side and committed side: VERIFY004=SAME |
| G-04 | a record without `measured`: traceback (KeyError); a line that is not JSON: traceback (JSONDecodeError) |
| G-05 | an extra evidence file: VERIFY004=SAME |
| G-06 | `verify004.sh WORK --ful`: runs quick mode, exit 0, prints VERIFY004=SAME |
| G-07 | the same run creates `WORK/tmp004` |
| G-07b | the same run leaves two `__pycache__` folders in pristine upstream clones (0 ignored entries before, 2 after) |
| G-08 | a fresh M-PY record with its CERTIFY phase removed: VERIFY004=SAME |
| G-09 | `ADOPTED WITH CHANGES: …`, and separately `ADOPTEDX`: ACCEPTED_SCOPED |
| G-10 | the acceptor's file reads `AGREED? to be decided`, the receipt says AGREED: ACCEPTED_SCOPED |
| G-11 | a reconciliation report from no replay at all (counts only, no receipt): ACCEPTED_SCOPED |
| G-12 | the control report `{"controls":[{"pass":true}]}`: ACCEPTED_SCOPED |
| G-13 | no verification report: ACCEPTED_SCOPED |
| G-14 | a malformed `reconciliation.json`: traceback, no receipt |

## Controls

**CONTROLS005 = PASS: 54 of 54**, run from a fresh clone at `fd9a923`. The report is [evidence/controls005.json](evidence/controls005.json).

| Group | Controls | Result |
|---|---|---|
| Reproduction | R5-01 … R5-14 (R5-06 and R5-07 through the shell driver), with R5-03c, R5-04b, R5-07b and R5-09b | 18 of 18 reproduce |
| Adversarial regression | A5-01 … A5-19, with A5-02q, A5-02u, A5-03c, A5-04b, A5-07b and A5-09b | 25 of 25 rejected, each with the registered verdict and reason |
| Positive | P5-01, P5-02 (static P5-02s and the fresh quick run), P5-04, P5-05, and P5-06 for each of C-1, C-2, C-3, C-4, C-5, C-7 | 11 of 11 |

Notes on particular results:
- **A5-11 and A5-14** fail C-2 as well as C-1. A report with no categories leaves its counts unbound, so both conditions fail.
- **A5-13** fails C-4 as well as C-7. The control report digest is checked against the verification report, and here that report is missing.
- **P5-06** breaks one condition at a time. In each case exactly that condition fails, and the result is NOT_ACCEPTED_SCOPED.

**Fixtures.** P5-04 to P5-06, R5-09 to R5-14 and A5-09 to A5-19 run on synthetic fixtures made in a private temporary folder. The ACCEPTED_SCOPED of P5-04 shows the tool's logic only, and accepts nothing.

## Developer full verification (P5-03)

`verify005.sh full`, run at `fd9a923` on the developer machine, from the fresh clone, gave **VERIFY005_REPORT = SAME**:
- VERIFY005 is SAME on every rostered record: 3,477 + 169 + 1,254 + 66 = 4,966. The run reported nothing INVALID and nothing DIFFERENT.
- CONTROLS004 is PASS, and the regenerated `controls004.json` is byte-identical to the committed report.
- All nine checks are OK: checkout before and after, pins, sealed source, both documented diffs, the controls, and the upstream clones left unchanged.

The report is [evidence/developer-full/verify-report.json](evidence/developer-full/verify-report.json); the fresh records are kept as digests in that report.

This is developer evidence, and under S-R5 it carries no independence. The tool rejects it for C-7, because its host fingerprint is listed in [evidence/developer-host.json](evidence/developer-host.json). Control A5-16 checks that rejection on a fixture.

## Unchanged

- the candidate;
- the strict verdicts (REPRODUCTION DIFFERENT, ACCEPTANCE NOT_SAME) and the strict receipts;
- the errata and the reconciliation tools;
- the Correction 004 evidence, rerun tools, `verify004.py` and `verify004.sh`;
- the sealed comparator and `mc004.c`.

Revision 1 of `scoped_receipt.py` and of Amendment 001 remains at `093bfdd`. The amendment is PREPARED, NOT ADOPTED, and bookkeeping is BLOCKED. [Sensitivity 001](../sensitivity-001/REGISTRATION.md) is registered and unimplemented.

## Independent run (for the acceptor)

The command runs at one commit throughout, C, the commit given for review.
- OUT is the existing strict replay folder.
- REP is its reconciliation report folder.
- Both are only read. The upstream clones under `$OUT/work/up` are used read only, from a private `git archive` copy.

```sh
C=<commit given for review>; OUT=<replay folder>; REP=<reconciliation report folder>; W=$HOME/rl3a-c005
git clone https://github.com/thinkthoughts/InfinityTwo.git "$W/repo" && cd "$W/repo" && git checkout -q --detach "$C" && test "$(git rev-parse HEAD)" = "$C"
sh RLT-RL-ACCEPT-003A/correction-005/verify005.sh full "$OUT/work/up" "$W/verify"        # about 25 minutes; last line VERIFY005_REPORT=SAME
python3 -I -B RLT-RL-ACCEPT-003A/correction-005/tools/gaps005.py . "$W/controls005.json"   # optional; last line CONTROLS005=PASS (47 of 47 without --drivers)
python3 -I -B RLT-RL-ACCEPT-003A/tools/scoped_receipt.py "$OUT" "$REP" "$W/verify/verify-report.json" "$W/scoped"
```

**Expected results while the acceptor has written neither file:**
- `SCOPED_ACCEPTANCE=NOT_ADOPTED`;
- C-5 FAILS, because `bookkeeping-verdict.txt` is absent;
- C-1, C-2, C-3, C-4 and C-7 report HOLDS or FAILS on the replay's own evidence.

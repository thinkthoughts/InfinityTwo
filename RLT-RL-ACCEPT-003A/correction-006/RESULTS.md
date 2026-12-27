# Correction 006 — Results

Registered at `2440bbd` ([../CORRECTION-006.md](../CORRECTION-006.md)). Implementation at `bf803c9`; fixture note I-6 at `b4cabab`.

## Reproduction

On a genuine fixture, revision 2 of `scoped_receipt.py` (from `fa6d629`) fails exactly C-2 and C-3, and holds C-1 and C-4. That is the pattern the acceptor reported from the VPS.

| Control | Result |
|---|---|
| R6-01 | C-2 fails: `category E-1: count 414 against 2 entries`. Every category reads as 2, the number of keys in `{"count", "items"}` |
| R6-02 | C-3 fails on `CERTIFIED\tcertified 15981\tagreement-only 1236\tfailures 0` |
| R6-01b | C-1 and C-4 hold, so the genuine schema raised no further compatibility finding |
| R6-03 | C-7 fails on the completed report from an earlier commit: "verification ran at fd9a923…, acceptance is at …" |

## Controls

**CONTROLS006 = PASS: 36 of 36**, from a fresh clone at `b4cabab`. The report is [evidence/controls006.json](evidence/controls006.json).

| Group | Controls | Result |
|---|---|---|
| Conformance | P6-04: the fixture's categories are `{count, items}` objects; its row is `CERTIFIED\tcertified 15981\tagreement-only 1236\tfailures 0`; both writer lines are present at HEAD; the reconciliation reads RECONCILED with E-1 414, E-2 4, UNEXPLAINED 0 | pass |
| Reproduction | R6-01, R6-01b, R6-02, R6-03 | 4 of 4 |
| Positive | P6-01: ACCEPTED_SCOPED, with the report reused under R6-3 (verification commit `fd9a923`, no verification path changed); P6-02: NOT_ADOPTED | 2 of 2 |
| Adversarial | A6-01 … A6-10. A6-09 fails C-7 alone, naming `RLT-RL-ACCEPT-003A/correction-004` | 10 of 10 |
| Correction 005's scoped cases on the genuine fixture | P6-03: P5-04, P5-06 for C-1, C-2, C-3, C-4, C-5, C-7, and A5-09 … A5-19 | 19 of 19, each with its Correction 005 verdict; every P5-06 case fails exactly its one condition |

**The fixture is built by the real writers:**
- the sealed evidence with errata E-1 and E-2 applied;
- `strict_verify.py`, `receipt.py` and `reconcile.sh`;
- `python.lock` from `accept.sh`'s own `pylock`;
- the verification report from Correction 005's developer full run, written by `verify005.sh`, with only its host fingerprint replaced.

Three things are written by hand: the acceptor's two files and the stage result tokens. The ACCEPTED_SCOPED of P6-01 shows the tool's logic only, and accepts nothing.

## Deviation I-6 (kept as found)

The first fresh-clone run, attempt 1 ([evidence/controls006.attempt1.json](evidence/controls006.attempt1.json)), failed C-1 on every fixture case. The step `python` read DIFFERENT because the synthetic replay lacked `python.lock`, which `accept.sh` preflight writes into every real replay. Revision 3 reported this correctly.

The fixture now writes the lock with `accept.sh`'s own `pylock` function. `scoped_receipt.py` itself was unchanged between the two attempts.

## Correction 005's suite at the new HEAD

`gaps005.py` without `--drivers`: **40 of 47 pass**. The registered seven fail: P5-04 and the six P5-06 cases. Revision 3 rejects the hand-written category lists and the bare `CERTIFIED` they use, giving C-2 and C-3 failures. The report is [evidence/controls005-at-correction-006.json](evidence/controls005-at-correction-006.json). `gaps005.py` and `controls005.json` stay as committed, and `gaps006.py` supersedes their scoped part.

## Reuse of the completed independent verification

The VPS report was made at `fa6d629`. Between `fa6d629` and the commit given for review, every verification path is byte-identical:
- `RLT-RL-003A/`
- `correction-004/`
- the rosters
- `verify005.sh` and `verify005.py`
- `developer-host.json`

R6-3 therefore applies, and the receipt records the verification commit with the rule `R6-3 reuse`. R6-3 is a change in how C-7 is bound, flagged for the acceptor's review in the registration.

## Receipt-only VPS command

Run at the commit given for review.
- OUT is the existing replay folder, REP its reconciliation report folder, and V the completed `verify005.sh full` report folder, holding `verify-report.json` and `controls004.json`.
- All three are only read. DEST must be new.

The command starts no measurement:

```sh
C=<commit given for review>; OUT=<replay folder>; REP=<reconciliation report folder>; V=<completed verify folder>; W=$HOME/rl3a-c006
git clone https://github.com/thinkthoughts/InfinityTwo.git "$W/repo" && cd "$W/repo" && git checkout -q --detach "$C" && test "$(git rev-parse HEAD)" = "$C"
python3 -I -B RLT-RL-ACCEPT-003A/tools/scoped_receipt.py "$OUT" "$REP" "$V/verify-report.json" "$W/scoped"
```

**Expected result until the acceptor writes the two files:**
- C-1, C-2, C-3, C-4 and C-7 HOLD;
- C-5 FAILS, because `bookkeeping-verdict.txt` is absent;
- the last line is `SCOPED_ACCEPTANCE=NOT_ADOPTED`;
- the verification commit is `fa6d629…`, under `R6-3 reuse`.

## Unchanged

- the candidate;
- the strict verdicts and every receipt;
- the errata and the reconciliation tools;
- the Correction 004 layer, `verify005.sh`, `verify005.py` and the rosters;
- the completed verification report.

The amendment is at revision 3, PREPARED, NOT ADOPTED; bookkeeping is BLOCKED. Sensitivity 001 is registered and unimplemented.

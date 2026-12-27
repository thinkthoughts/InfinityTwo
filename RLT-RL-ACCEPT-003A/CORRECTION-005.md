# RLT-RL-ACCEPT-003A — Correction 005 (registration)

**Base:** `093bfddb7fcd38ff460ae36ba18a49f9da6f3183` (Correction 004, note I-5)
**Candidate:** `8a02d03d1263282fca0ff7a45af7e63d76fcbbb6`, unchanged
**Scope:** the two acceptance tools that Correction 004 added, `correction-004/tools/verify004.py` (with its driver `verify004.sh`) and `tools/scoped_receipt.py`; and, separately, the registration of a BDD table-size sensitivity experiment ([sensitivity-001/REGISTRATION.md](sensitivity-001/REGISTRATION.md)).

This file is registered and committed before any change to either tool. Each gap below is reproduced on the tool as it stands at the base commit before the tool is corrected. The two strict verdicts stay as recorded:

| Verdict | Value |
|---|---|
| REPRODUCTION | DIFFERENT |
| ACCEPTANCE | NOT_SAME |

The Correction 004 evidence, its rerun tools, the reconciliation tools, the errata and every earlier receipt also stay as committed.

## 1. Gaps

### In `verify004.py` and `verify004.sh`

| Gap | Behaviour at the base commit | Consequence |
|---|---|---|
| G-01 | a file absent from the fresh folder is skipped | a recomputation that never produced `py004.jsonl` still verifies SAME |
| G-02 | only records present in the fresh folder are compared; no roster | a fresh run that drops records, in full or quick mode, verifies SAME |
| G-03 | records are loaded into a dictionary by key | a duplicated record, fresh or committed, collapses unseen |
| G-04 | a malformed line or a record without `measured` raises an exception | the run ends in a traceback and prints no verdict |
| G-05 | the fresh folder's other files are ignored | an unexpected evidence file passes unnoticed |
| G-06 | `verify004.sh` treats every second argument other than `--full` as quick, and prints its result to the terminal only | a mistyped `--ful` silently runs quick mode, and no machine-readable report records the mode, the roster or the commit |
| G-07 | `verify004.sh` writes temporary files into `WORK/tmp004` | given a replay's `work` folder as WORK, as on the VPS, it writes into the replay |
| G-08 | M-PY records are compared with `phases` removed | a fresh record that lost its CERTIFY phase still compares equal |

### In `scoped_receipt.py`

| Gap | Behaviour at the base commit | Consequence |
|---|---|---|
| G-09 | adoption is any file whose first line begins with `ADOPTED` | `ADOPTED WITH CHANGES: …` and `ADOPTEDX` both count as adoption; acceptor, date and the amendment text adopted are unchecked |
| G-10 | bookkeeping is read from the strict receipt's derived status, which itself matches by prefix | the acceptor's actual `bookkeeping-verdict.txt` is unread. A line such as `AGREED? to be decided` counts as AGREED, and no line binds the verdict to a reading of Correction 004 |
| G-11 | any `reconciliation.json` that says RECONCILED passes | candidate, acceptance commit, step results and the digests of the replay inputs are unchecked, so a report from another replay, or an edited one, passes |
| G-12 | any non-empty control list whose entries all pass satisfies C-4 | a one-line forged report passes; the eight named controls and the committed report's digest are unchecked |
| G-13 | no condition concerns verification of Correction 004 | scoped acceptance needs no independent full recomputation |
| G-14 | missing or malformed inputs are read as empty, or raise an exception | absence and corruption are indistinguishable from failure, or end in a traceback |

**Expected outcome of reproduction:** all 14 gaps reproduce on the base-commit tools. A gap that fails to reproduce is recorded as such, and its correction proceeds only as hardening.

## 2. Correction rules

### V-rules: the verifier

- **V-R1, rosters.** Two roster files are derived from the sealed evidence by fixed rules and committed with their SHA-256:
  - `correction-005/rosters/full.json` holds every finished M-C run, the O-CE1 no-ENUM set, every finished A-COMP and A-PROD plain M-PY run, and every `h14-read` run.
  - `correction-005/rosters/quick.json` holds the M-C runs whose sealed user time is below 1 s, the O-CE1 no-ENUM set, the M-PY runs whose sealed user time is below 0.5 s, and every `h14-read` run.

  Expected counts:

  | Roster | c004 | c004-ce1-noenum | py004 | pvnp_ast |
  |---|---:|---:|---:|---:|
  | full | 3,477 | 169 | 1,254 | 66 |
  | quick | 3,287 | 169 | 1,076 | 66 |

  The committed evidence must hold exactly the full roster. The fresh folder must hold exactly the roster of its mode: every key once, and nothing else.
- **V-R2, validation.** Every line must parse as a JSON object with the fields its file requires. Every key appears once, and every file named by the roster is present. The fresh folder holds the four evidence files and nothing more. Any breach gives **VERIFY005=INVALID**, with each breach listed. SAME requires valid inputs, exact rosters and equal records.
- **V-R3, comparison.** C and AST records compare as in Correction 004. M-PY records compare with phase *times* removed and phase *names* kept, so the set of phases must be equal.
- **V-R4, the driver.** `verify005.sh` accepts the mode as exactly `quick` or `full`, and refuses anything else. It takes the pinned upstream folder (read only) and a new report folder (which must not exist), and writes only into that report folder and a private temporary folder. It writes `verify-report.json` with:
  - the mode, the roster digest, the acceptance commit and the candidate;
  - the upstream pins as found;
  - a host fingerprint: SHA-256 of hostname, `/etc/machine-id` and CPU model;
  - the Python and gcc versions;
  - the verdicts VERIFY005 and CONTROLS004, and the controls004 digest;
  - a clean-checkout check before and after.

### S-rules: the scoped receipt

- **S-R1, adoption grammar.** `amendment-001-adopted.txt` has exactly four lines:
  ```
  ADOPTED
  acceptor: <name>
  date: YYYY-MM-DD
  amendment_sha256: <SHA-256 of ACCEPTANCE-AMENDMENT-001.md as adopted>
  ```
  The first line is exactly `ADOPTED` or `NOT ADOPTED`. The amendment digest must equal the digest of that file at the acceptance commit. `ADOPTED WITH CHANGES` is recorded as a request for a new amendment and gives NOT_ADOPTED. Any other content gives NOT_ADOPTED, with the reason recorded.
- **S-R2, bookkeeping.** The receipt reads the acceptor's `bookkeeping-verdict.txt` itself. Its first line is exactly `AGREED`, `AGREED WITH NOTES`, or begins with `OBJECTION`, and it carries these lines:
  ```
  acceptor: …
  date: …
  reviewed: CORRECTION-004.md <sha256>
  ```
  The digest must equal that file at the acceptance commit. If the strict receipt's BOOKKEEPING status disagrees with the file, the disagreement is reported. The strict receipt itself stays as it is.
- **S-R3, reconciliation binding.** `reconciliation-receipt.tsv` must name:
  - candidate `8a02d03…`;
  - an acceptance commit that is an ancestor of the commit under acceptance;
  - each of its eight steps as CLEAN, SAME, PASS or RECONCILED, as each step defines.

  Every digest in `reconciliation.json` `inputs_sha256` must equal the current replay file, so the replay is unchanged since reconciliation. The replay receipt digest it records must equal `receipt.tsv`. The counts must equal the lengths of their category lists, with UNEXPLAINED 0, E-1 414 and E-2 4. E-1 and E-2 are deterministic; MACHINE_DEPENDENT and H-derived are machine-dependent and only need to be consistent.
- **S-R4, control binding.** The Correction 004 control report must hold each of P4-1, P4-2, P4-3, P4-4, A4-1, A4-2, A4-3 and A4-4 exactly once, all passing, and no other control. Its SHA-256 must equal both:
  - `correction-004/evidence/controls004.json` at the acceptance commit;
  - the controls004 digest in the independent verification report.
- **S-R5, independent full verification.** A `verify-report.json` must show:
  - mode `full` and the full-roster digest;
  - VERIFY005=SAME and CONTROLS004=PASS;
  - candidate `8a02d03…` and the commit under acceptance;
  - the registered upstream pins;
  - clean checkouts.

  Its host fingerprint must differ from the developer's, committed as `correction-005/evidence/developer-host.json`. The fingerprint is self-reported. It separates machines, and it cannot prove who ran the command; the acceptor's own run is the evidence of independence.
- **S-R6, inputs.** Every input is checked for presence and well-formedness first. A missing or malformed input yields that condition FAILS with the reason, and the receipt is always written. The result values stay ACCEPTED_SCOPED, NOT_ACCEPTED_SCOPED and NOT_ADOPTED.

The conditions become C-1 … C-7: the five of Amendment 001 as bound by S-R2 … S-R4, plus C-6 (adoption per S-R1, recorded separately) and C-7 (S-R5). Amendment 001's text is revised to state this grammar and these conditions. The amendment is unadopted, and revision 1 stays at `093bfdd`.

## 3. Controls

**Reproduction controls.** R5-01 … R5-14 run each gap's adversarial input against the base-commit tool, extracted with `git show 093bfdd:…`. They record the wrong verdict, or the traceback, that shows the gap.

**Adversarial regression controls.** A5-01 … A5-14 run the same inputs against the corrected tool. Expected verdicts:

| Control | Expected |
|---|---|
| A5-01 … A5-05, A5-08 | VERIFY005 = INVALID or DIFFERENT, with the breach named |
| A5-06 | mode `--ful` refused, exit status nonzero, nothing run |
| A5-07 | WORK unchanged, checked by a recursive listing with digests before and after |
| A5-09 … A5-14 | the named condition FAILS with its reason, or NOT_ADOPTED for A5-09, and the receipt is written |

Added adversarial cases beyond the 14 gaps:
- **A5-15:** a verification report in quick mode.
- **A5-16:** a full report whose host fingerprint equals the developer's.
- **A5-17:** a reconciliation receipt naming another candidate.
- **A5-18:** an adoption bound to a different amendment digest.
- **A5-19:** a replay file changed after reconciliation.

Each must make its condition FAIL.

**Positive controls:**

| Control | Input | Expected |
|---|---|---|
| P5-01 | the committed evidence against itself, full roster | SAME |
| P5-02 | a fresh quick recomputation | SAME, exact quick roster |
| P5-03 | a fresh full recomputation on the developer machine | SAME. This is the developer's verification and carries no independence; under S-R5 it must make C-7 FAIL, and that is control A5-16 in practice |
| P5-04 | a synthetic, internally consistent fixture: adopted, bookkeeping AGREED, reconciled, independent full report | ACCEPTED_SCOPED. Fixture only, labelled as such, and evidence of nothing beyond the tool's logic |
| P5-05 | the same fixture with the adoption file absent | NOT_ADOPTED |
| P5-06 | the same fixture with each single condition broken in turn | NOT_ACCEPTED_SCOPED, with exactly that condition failing |

All controls are expected to pass. A failing control is reported and stops the correction for review.

## 4. Verification and pinned VPS command

After implementation:
- a fresh clone runs P5-01, P5-02 and all R5 and A5 controls, with the earlier acceptance stages and reconciliation tests unchanged;
- the developer full run P5-03 is reported as developer evidence.

The pinned VPS command is given at the new acceptance commit. It runs `verify005.sh full` in a new report folder, reading the upstream pins and leaving the replay and its reconciliation untouched, and then `scoped_receipt.py` over the existing replay. Its expected output, until the acceptor acts, is SCOPED_ACCEPTANCE=NOT_ADOPTED, with BOOKKEEPING BLOCKED.

## 5. Unchanged

- the candidate;
- the strict verdicts and both strict receipts;
- the errata and the reconciliation tools;
- the Correction 004 evidence and rerun tools;
- the sealed comparator and `mc004.c`.

The base-commit versions of `verify004.py`, `verify004.sh` and `scoped_receipt.py` remain at `093bfdd` and are used by the reproduction controls. The BDD sensitivity experiment is registered separately and implemented only after review.

## Addendum 1 (registered before its correction, after the registration commit `cbec71c`)

**G-07b, found while preparing the implementation.** The M-PY children run under `python3 -I`, which ignores `PYTHONDONTWRITEBYTECODE`. They therefore write `__pycache__` into the pinned upstream clones. On a later run they may read that cache, whose timestamp validation stands in for the pinned source. The developer clones hold such folders now; `git diff` reports them clean, since git ignores them.

**Rule V-R5.** `verify005.sh` checks each upstream clone's HEAD against its pin. It then runs from a private, pristine copy, extracted with `git archive <pin>`, and leaves the clone read only, so no bytecode cache is read or written there.

**Controls:**
- **R5-07b** reproduces the gap: a run of the base-commit rerun tool over a pristine clone leaves `__pycache__` in it.
- **A5-07b** checks the fix: after `verify005.sh`, the upstream clone's listing with ignored files, taken with digests, equals its listing before.

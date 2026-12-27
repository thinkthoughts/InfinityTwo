# RLT-RL-ACCEPT-003A — Correction 006 (registration)

**Base:** `fa6d629131a5d6728a72a2b3576a914c217731a1` (Correction 005 results)
**Candidate:** `8a02d03d1263282fca0ff7a45af7e63d76fcbbb6`, unchanged
**Scope:** `tools/scoped_receipt.py` (revision 2 → revision 3) and its regression controls, with the amendment text updated to match. This file is committed before the tool changes.

**As reported by the acceptor:** the independent full verification of Correction 005 at `fa6d629` returned VERIFY005_REPORT = SAME, with CONTROLS005 = PASS (47 of 47), and C-7 holds. On the genuine VPS replay, the receipt failed C-2 and C-3 for reasons of format, described below. The experiment is left as run; this correction changes the receipt only.

## 1. Defects

| Defect | Condition | Genuine schema | Revision 2 behaviour |
|---|---|---|---|
| D-1 | C-2 | `reconcile.py` (line 192) writes each category as `{"count": n, "items": [...]}` | `len(categories[k])` counts the object's two keys, so every category reads as 2 and C-2 fails |
| D-2 | C-3 | `receipt.py` (line 118) writes `ANSWER_CORRECTNESS\tCERTIFIED\tcertified N\tagreement-only M\tfailures F` | the whole remainder of the row is compared with `CERTIFIED`, so C-3 fails, and the `receipt.json` comparison fails with it |

**Root cause, F-1.** Correction 005's fixtures were written by hand in shapes that no real writer produces: categories as lists, and a bare `CERTIFIED`. P5-04 passed on those shapes, so its positive result covered only the hand-written schema. From this correction on, the receipt's fixtures are produced by the real writers.

## 2. Rules

- **R6-1, categories (C-2).** Each category value must be an object with exactly the keys `count` and `items`, where `count` is an integer and `items` a list. `count` must equal the length of `items` and `counts[k]`. Any other shape, a list included, fails with the reason `schema`. The registered values stay: E-1 414, E-2 4, UNEXPLAINED 0, and the unexplained list as long as its count.
- **R6-2, correctness row (C-3).** The `receipt.tsv` row is parsed with the exact grammar that `receipt.py` writes:
  ```
  ANSWER_CORRECTNESS<TAB>CERTIFIED<TAB>certified <int><TAB>agreement-only <int><TAB>failures <int>
  ```
  The tokens are validated against `receipt.json` `ANSWER_CORRECTNESS`:

  | Row token | Must equal, in `receipt.json` |
  |---|---|
  | status | `status` |
  | `certified` | `certified` |
  | `agreement-only` | `agreement_only_not_certified` |
  | `failures` | the sum of the values in `failures` |

  C-3 holds only for CERTIFIED with failures 0, and only when every token agrees. A bare `CERTIFIED`, FAILURES, NOT_RUN, or a malformed token makes C-3 fail with its reason.
- **R6-3, reuse of a completed verification (C-7).** *This changes how C-7 is bound, and is flagged for the acceptor's review.* Revision 2 requires `verify-report.json` `acceptance_commit` to equal the commit under acceptance, HEAD. Revision 3 also accepts a report made at an earlier commit X when both of these hold:
  - X is an ancestor of HEAD;
  - every path the verification depends on is byte-identical between X and HEAD, as `git diff --quiet X HEAD -- <paths>` shows.

  The paths are:
  - `RLT-RL-003A/`
  - `RLT-RL-ACCEPT-003A/correction-004/`
  - `RLT-RL-ACCEPT-003A/correction-005/rosters/`
  - `RLT-RL-ACCEPT-003A/correction-005/verify005.sh`
  - `RLT-RL-ACCEPT-003A/correction-005/tools/verify005.py`
  - `RLT-RL-ACCEPT-003A/correction-005/evidence/developer-host.json`

  Every other C-7 requirement stays: mode full, the full-roster digest, SAME / PASS, every check OK, candidate, pins, and a host fingerprint outside the developer list. The receipt records the verification commit, and whether the reuse rule or equality applied. The criterion itself is unchanged: an independent full verification of the same Correction 004 layer, byte for byte.
- **R6-4, genuine fixtures.** The receipt's regression controls build their inputs with the real writers:
  - a synthetic replay made from the sealed evidence with errata E-1 and E-2 applied, as `reconcile_tests.py` does;
  - `receipt.py` for `receipt.tsv` and `receipt.json`;
  - `strict_verify.py` for `compare-strict.json`;
  - `reconcile.sh` for the reconciliation report.

  Only the acceptor's two files and the verification report are written by the control, since no tool of ours writes the first two, and the third reuses `verify005.sh`'s schema. A conformance control checks that the fixture's shapes are the writers' shapes.

## 3. Expected outcomes, registered before testing

**Reproduction, using revision 2 from `fa6d629`:**

| Control | Input | Expected |
|---|---|---|
| R6-01 | the honest genuine fixture | C-2 fails, with category counts read as 2 |
| R6-02 | the honest genuine fixture | C-3 fails on the detailed row |
| R6-03 | a full report made at `fa6d629`, read at the Correction 006 HEAD | C-7 fails, with "verification ran at … acceptance is at …" |

On the same fixture, revision 2 is expected to give C-1 and C-4 HOLDS. If either fails, that failure is a further compatibility finding, recorded as such.

**Positive controls, revision 3:**

| Control | Input | Expected |
|---|---|---|
| P6-01 | the honest genuine fixture: adopted, bookkeeping AGREED, the verification report reused from `fa6d629` under R6-3 with a non-developer fingerprint | ACCEPTED_SCOPED. Fixture only, and evidence of nothing beyond the tool's logic |
| P6-02 | the same fixture, without adoption | NOT_ADOPTED |
| P6-03 | Correction 005's scoped cases (P5-04 … P5-06, A5-09 … A5-19) rebuilt on the genuine fixture | the verdicts registered in Correction 005 |
| P6-04 | conformance: the category objects and the correctness row of the fixture | match `reconcile.py` and `receipt.py`; checked by parsing the writers' own output, and by grepping the writer lines cited in Section 1 at HEAD |

**Adversarial controls, revision 3:**

| Control | Mutation | Expected |
|---|---|---|
| A6-01 | a category's `count` changed so it differs from its items | C-2 fails |
| A6-02 | categories as lists (the Correction 005 hand-written shape) | C-2 fails with `schema` |
| A6-03 | E-1 with 413 consistent items and counts | C-2 fails on the registered 414 |
| A6-04 | the row's `certified` number differs from `receipt.json` | C-3 fails |
| A6-05 | CERTIFIED with failures 1 | C-3 fails |
| A6-06 | a bare `CERTIFIED` (the Correction 005 hand-written shape) | C-3 fails |
| A6-07 | status FAILURES | C-3 fails |
| A6-08 | a malformed token (`certified twelve`) | C-3 fails |
| A6-09 | a commit changing a file under `correction-004/` after the report's commit | C-7 fails under R6-3, naming the differing paths |
| A6-10 | report commit that is no ancestor of HEAD (all zeros) | C-7 fails |

All of these are expected to pass. A failing control is reported and stops the correction for review.

**Correction 005's own control suite at the new HEAD.** `gaps005.py` builds its scoped fixtures in the hand-written shapes. At the new HEAD:
- its verifier cases and its R5 reproductions are expected to keep passing;
- P5-04 and the six P5-06 cases are expected to fail, since revision 3 rejects those shapes. That is seven expected failures out of 47 run without `--drivers`.

`gaps005.py` and `controls005.json` stay as committed. `gaps006.py` supersedes their scoped part.

## 4. Unchanged

- the candidate;
- the strict verdicts (REPRODUCTION DIFFERENT, ACCEPTANCE NOT_SAME) and every receipt;
- the errata and the reconciliation tools;
- the Correction 004 layer;
- `verify005.sh`, `verify005.py` and the rosters;
- the completed independent verification report.

Conditions C-1, C-4, C-5 and C-6 keep their revision 2 rules. The amendment stays PREPARED, NOT ADOPTED, and bookkeeping stays BLOCKED. The experiment is left as run. Sensitivity 001 stays registered and unimplemented.

## 5. Verification

- **Fresh clone.** Run `gaps006.py`: reproductions, positive and adversarial controls, with the genuine fixture built by the real writers. Run `gaps005.py` without `--drivers` and check the registered seven expected failures. The earlier acceptance stages and the reconciliation tests must stay unchanged.
- **VPS command.** A pinned, receipt-only command at the new commit: `scoped_receipt.py` over the existing replay, the existing reconciliation report and the completed verification report. It starts no measurement.

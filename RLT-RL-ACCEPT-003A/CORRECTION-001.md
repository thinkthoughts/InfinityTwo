# RLT-RL-ACCEPT-003A — Correction 001: registration

2026-12-24. Registered before implementation. The acceptance procedure at `24a7bf37653bb046597ef025bd3a5faacb2c9259` has three defects against the acceptor's requirements. `RLT-RL-003A/` (candidate `8a02d03`) stays unchanged; only this folder changes. No independent run has started on the earlier procedure.

## D-1. The receipt conflates five separate questions

**Defect.** `receipt.tsv` lists stages and gives one ACCEPTANCE line. It never says separately whether:
- the developer evidence was reproduced;
- the measured answers are correct;
- the controls are complete;
- the bookkeeping is approved;
- the author's specifications are outstanding.

**Correction.** `tools/receipt.py` writes `receipt.json` and `receipt.tsv` with five sections, each with its own status and the evidence it rests on:

| Section | Status values | Rests on |
|---|---|---|
| REPRODUCTION | SAME, REVIEW, DIFFERENT, NOT_RUN | the strict comparator's verdict, with per-file counts |
| ANSWER_CORRECTNESS | CERTIFIED, FAILURES, NOT_RUN | the replay's own certificates (`work/out/certs.jsonl`): oracle- and DRAT-certified counts, agreement-only counts, failures. Independent of reproduction: a replay can reproduce wrong answers, or certify answers it fails to reproduce |
| CONTROL_COMPLETENESS | COMPLETE, INCOMPLETE_AS_REGISTERED, FAILED, NOT_RUN | every registered control counted once, each half PASSED, WITHDRAWN or NOT_RUN as `CONTROLS.md` defines; FAILED if any executed control fails |
| BOOKKEEPING | AGREED, AGREED_WITH_NOTES, OBJECTION, BLOCKED | `bookkeeping-verdict.txt`, written by the acceptor |
| AUTHOR_SPECIFICATIONS | OPEN, with each item | S-1 … S-8 of the registration §7, and the manuscript items D-1, D-2, D-4 inherited from RLT-RL-002 |

**What ACCEPTANCE=SAME will mean.** All four of these hold:
- REPRODUCTION = SAME;
- ANSWER_CORRECTNESS = CERTIFIED;
- CONTROL_COMPLETENESS is INCOMPLETE_AS_REGISTERED or COMPLETE, with no executed control failing;
- BOOKKEEPING is AGREED or AGREED_WITH_NOTES.

The incompleteness of the controls (K-1 C half withdrawn; K-2 and K-5 halves not run) and the open author specifications are **reported beside the verdict, never hidden by it**. They do not block reproduction acceptance, because they are properties of the registered design, known before the run. The acceptor may reject this definition before the run.

## D-2. Resumed runs reuse records without validating them

**Defect.** The sealed `run_all.py` reuses every logged record by key. It does not check:
- that the record parses: a truncated last line makes the run stop with an exception;
- that the record belongs to an instance of this run;
- that a finished run carries a result;
- that duplicates are absent;
- that the records came from the same tools and interpreter.

**Correction.** The sealed `run_all.py` is not changed. Instead, `tools/resume_check.py` runs before every invocation of the run stage, and:

1. **Provenance.** On the first run it writes `work/out/PROVENANCE.json`: acceptance commit, candidate, SHA-256 of every tool and C source used, the instance file's SHA-256, and the Python path and version. On every resume the current values must equal it. Otherwise the resume is refused and the acceptor starts a fresh OUT.
2. **Parsing.** A final line that is truncated or does not parse is moved to `OUT/quarantine/` and its run is redone. Any other line that does not parse refuses the resume, since the corruption is not at the end of the file.
3. **Membership.** Every record's `id` must be an instance of `work/inst/instances.jsonl`.
4. **Shape.**
   - A record of class EXIT_0 must carry a result object, and that result's `n`, where present, must equal the instance's n.
   - A M-PY result's `id` must equal the record's.
   - A NOT_RUN_PREDICTED record must carry its predictor, and a BOUNDED record its reason.
5. **Duplicates.** Every copy of a duplicated key is quarantined, and the run redone.
6. Quarantined records are kept with the time and reason. The stage log reports their number.

Validation is structural and provenance-based. It cannot re-establish a reused record's values without recomputing them: the strict comparator and the replay's own certificates check those values at the end.

## D-3. The interpreter can change between stages

**Defect.** Every stage resolves `python3` through PATH, separately. Preflight only reports the version. A resumed session with a different PATH could mix interpreters within one acceptance.

**Correction.**
- Preflight writes `OUT/python.lock` with the resolved path, `sys.executable`, and the full version.
- Every later stage first compares the current values with the lock, and fails on any difference.
- Preflight requires CPython 3.13.x, unless the acceptor sets `RL3A_ALLOW_PYTHON=any`. In that case the receipt states the version, and line events and call counts are compared as interpreter-dependent.

## Tests registered with the correction

| ID | Test | Expected |
|---|---|---|
| CT-1 | resume_check on a copy whose last `c.jsonl` line is cut | that line quarantined; check passes |
| CT-2 | a middle line of `py.jsonl` cut | resume refused |
| CT-3 | a record whose id is invented | quarantined |
| CT-4 | an EXIT_0 record whose result is removed | quarantined |
| CT-5 | a duplicated record | both copies quarantined |
| CT-6 | PROVENANCE.json naming another tool digest | resume refused |
| CT-7 | python.lock naming another interpreter | stage fails |
| CT-8 | receipt.py on the developer evidence treated as a replay, with no verdict file | REPRODUCTION from the given comparator report; ANSWER_CORRECTNESS CERTIFIED; CONTROL_COMPLETENESS INCOMPLETE_AS_REGISTERED; BOOKKEEPING BLOCKED; AUTHOR_SPECIFICATIONS OPEN with eleven items; ACCEPTANCE NOT_SAME |

## Addendum, found during implementation, before any test ran

**D-2, item 7.** The sealed `run_all.py` loads only the C and Python run files into its resume index. Its oracle, certificate and closing stages run in full on every invocation and *append* their records. A resumed run would therefore duplicate those three files, and the strict comparator would report DIFFERENT for a procedural reason.

`resume_check.py` sets the previous copies aside in `OUT/quarantine/` before each run invocation, so they are recomputed once. These stages take a few minutes.

**Stage added.** `correction-tests` runs CT-0 to CT-8 inside every acceptance. CT-0 is an untouched copy: it resumes with nothing quarantined except the three recomputed files.

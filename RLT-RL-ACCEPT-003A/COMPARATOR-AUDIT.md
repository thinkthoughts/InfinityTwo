# RLT-RL-003A — Replay comparator audit

**Question.** Can a comparator report SAME when required records are missing, truncated or silently skipped?

**Method.** `tools/comparator_tests.py` copies the sealed evidence as a "replay", applies one defect, and runs two comparators on it:
- the sealed `RLT-RL-003A/tools/verify.py`, unchanged;
- this folder's `tools/strict_verify.py`.

The acceptance stage `comparator-tests` reruns this test.

| Test | Defect | Sealed `verify.py` | `strict_verify.py` |
|---|---|---|---|
| identical | none | SAME | **SAME** |
| delete_record | one C record removed | DIFFERENT | DIFFERENT |
| truncate_last | the last py record cut mid-line | exits with an exception, no verdict | DIFFERENT |
| truncate_middle | an oracle record cut mid-line | exits with an exception, no verdict | DIFFERENT |
| delete_file | `prim.jsonl` removed | DIFFERENT | DIFFERENT |
| empty_file | `pvnp.jsonl` emptied | DIFFERENT | DIFFERENT |
| duplicate_shadow | an altered copy of a record placed before the original | **SAME** | DIFFERENT |
| timeout_substitution | a finished O-BDD run replaced by a TIMEOUT with no result | **SAME** | REVIEW |
| series_stop_substitution | a finished A-PROD run replaced by "series stopped" | **SAME** | REVIEW |
| remove_summary | `summary.json` removed | **SAME** | DIFFERENT |
| alter_cert | one certificate set to CERT_FAIL | **SAME** | DIFFERENT |
| alter_value | one O-CNT count changed | DIFFERENT | DIFFERENT |
| extra_record | an invented instance added | DIFFERENT | DIFFERENT |
| empty_dir | empty replay directory | DIFFERENT | DIFFERENT |

## Findings about the sealed comparator

It stays in `RLT-RL-003A` as sealed, and is run at acceptance for the record only.

1. **Duplicate keys are invisible.** A last-wins dictionary hides any earlier record with the same key.
2. **Limit substitutions count as agreement.** Any class change involving TIMEOUT, OOM or a stopped series is counted MACHINE_DEPENDENT, and the verdict can still be SAME. A replay that silently timed out could therefore pass.
3. **`summary.json` is optional.** It is compared only when present on both sides.
4. **`certs.jsonl` is never compared.**
5. **A truncated file crashes it**, with no verdict line. The 003A acceptance script would then record FAILED rather than SAME, so this one is unsafe only in output form.

## What the strict comparator requires for SAME

- Every required file is present: `oracle`, `sat`, `closing`, `c`, `py`, `controls`, `pvnp`, `prim`, `certs`, and `summary.json`.
- Every line parses, and the file ends with a newline.
- Neither side has a duplicate key.
- The key sets are equal.
- Every record has the same class and equal machine-independent fields.

Outcomes short of SAME:
- **REVIEW**: any limit-related class change (MACHINE_DEPENDENT), or interpreter-dependent fields differing under a different Python. The acceptor reads the listed rows.
- **DIFFERENT**: anything else.

The machine-independent fields are the 003A comparator's, extended by `certs.jsonl` and by `summary.json` hypotheses.

**Interpreter-dependent fields** are line-event counts, raw call tables, and K-1's line events. They are relaxed only when the replay's Python differs from the developer's 3.13.18, and then only to REVIEW, never to SAME.

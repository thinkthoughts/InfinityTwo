# RLT-RV-REG-001 — Candidate regression suite from five false-SAME findings: registration

2026-12-24. **Registration only.** RLT-RV is unchanged; no test exists yet in it. Implementation in RLT-RV is a separate, later stage that needs approval.

**Source.** `RLT-RL-ACCEPT-003A/COMPARATOR-AUDIT.md` (acceptance branch `rlt-rl-accept-003a`). The sealed RLT-RL-003A comparator (`RLT-RL-003A/tools/verify.py`, candidate `8a02d03`) reports SAME on five defects, F-1 to F-5 below.

**Question.** For each finding: is it specific to the 003A comparator, or does it apply to the general RLT-RV reconciliation architecture?

RLT-RV was read at the accepted SDK pin `59a69fb58921a924491b4fefa4c448f4a4f4c8ed`.

## How RLT-RV decides

- `reconcile.py` and `semantics.py` decide verdicts from registered **requirements** and **checks**.
- A `command` check is PASS exactly when its exit code is the expected one (`engines/builtin.py`, lines 134–140), with an optional stdout pattern.
- A timeout gives `code is None`, which is BLOCKED (`builtin.py`, line 129).
- Aggregation: FAIL dominates, then BLOCKED or STALE; all PASS gives PASS; no runs gives NOT_CHECKED (`semantics.AGGREGATE`).
- Overall VERIFIED needs gates G3 (a check of the required kind per mandatory requirement), G4 (every mandatory requirement VERIFIED_PASS) and G8 (fresh execution).
- JSON is read strictly (`strictjson`): a duplicate object key is refused.
- Duplicate requirements are refused (`requirements.py` line 80; `bind_roster`). Duplicate claims become INVALID (`claim_views`, `validate.py` line 117).
- Cached run records carry a record digest that detects altered or truncated entries.

So RLT-RV owns the *verdict logic*, and it **delegates the comparison itself** to check commands whose exit code it trusts.

## Classification

| ID | Finding in the 003A comparator | RLT-RV reconciliation layer | RLT-RV check layer (commands it trusts) | Classification |
|---|---|---|---|---|
| F-1 | duplicate keys: a last-wins map hides an altered earlier record | protected for registries, claims and every JSON object. One residue: cached runs are indexed `{index: run}` (`reconcile.py` line 101), last-wins over duplicate list entries in `independent/results.json`. The kept entry is digest-checked; the shadowed one is never examined | any check script that keys records in a dictionary inherits it | **partly general**: the cached-run index; check scripts |
| F-2 | a finished run replaced by TIMEOUT counts as agreement | a check timeout is BLOCKED, never PASS; G4 then withholds VERIFIED | inherited by any check whose comparator treats limit classes as agreement and exits 0. RLT-RL-002's replay check exits 1 on TIMEOUT (`replay_one.py` line 15), so it is protected | **003A-specific** at the reconciliation layer; **general risk** at the check layer through exit-code trust |
| F-3 | a series-stop substitution counts as agreement | as F-2 | as F-2 | as F-2 |
| F-4 | an evidence file is never compared (`certs.jsonl`) | RLT-RV checks only what the roster registers. A submitted file that no requirement binds is silent: only unresolved, ambiguous, unsafe, mismatched or unlisted evidence is reported (`validate.evidence_problems`). Roster binding pins the roster's bytes, not its coverage | inherited by any check script with a fixed file list | **general, architectural**: coverage is only as complete as the roster |
| F-5 | a required file absent (`summary.json`) is skipped | an absent check gives NOT_CHECKED, and G3/G4 block VERIFIED; an absent cited evidence file is EVIDENCE_UNRESOLVED | inherited by any check script that compares only files present on both sides | **003A-specific** at the reconciliation layer; **general risk** at the check layer |

**Truncation.** The sealed comparator crashes on a truncated file; it reports no SAME, but no verdict either. RLT-RV refuses truncated JSON through `load_json` (RvError, a refusal rather than a verdict), and cached entries are digest-checked. This is registered as a pinned behaviour (R-6), not as a defect.

## Candidate regression cases (to be implemented later in RLT-RV, under approval)

| ID | Case | Expected behaviour | Layer | Today at `59a69fb`, predicted |
|---|---|---|---|---|
| R-1 | `independent/results.json` lists two runs with the same `index` for one requirement, the first altered | refused, or reported as a validation error; never silently shadowed | reconciliation, cached mode | silently shadowed: **predicted to fail** |
| R-2 | a `command` check whose script times out | BLOCKED; the requirement is not VERIFIED_PASS | reconciliation | BLOCKED: predicted to pass |
| R-3 | a `command` check wrapping a lenient comparator fixture that exits 0 on a limit substitution (the F-2 fixture) | registered as a **trust-boundary** demonstration: RLT-RV reports PASS, as it must, since the exit code is the contract. The regression records this, and its documentation names the comparator as part of the trusted base | check layer | PASS (by design) |
| R-4 | a submitted evidence file bound by no requirement | reported, at least as `info`, so the roster's coverage is visible | validation | silent: **predicted to fail** |
| R-5 | a requirement whose only check is removed | NOT_CHECKED; G3 open; overall not VERIFIED | reconciliation | predicted to pass |
| R-6 | `independent/results.json` truncated mid-record | refusal (RvError, CLI exit 2), not a verdict | loading | predicted to pass |
| R-7 | the five 003A fixtures (`comparator_tests.py` cases duplicate_shadow, timeout_substitution, series_stop_substitution, remove_summary, alter_cert) run as `command` checks over `strict_verify.py` | each FAIL (strict comparator exits non-SAME) | check layer | requires a wrapper exiting on the verdict; registered, not built |

**Acceptance criteria for a later implementation stage:**
1. R-1 … R-7 each implemented as an RLT-RV test, with its prediction recorded before it runs.
2. Every predicted failure (R-1, R-4) reported as a finding, before any change to RLT-RV.
3. Any RLT-RV change then registered separately, with these tests as its regression gate.

Nothing here changes the 003A candidate, its acceptance branch, or RLT-RV.

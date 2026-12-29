# RLT-RL-004B — Acceptance hardening 001: registration

2026-12-29. Registered before any corrected acceptance tool is written.

**Frozen candidate:** `5909125c80a85c9c082522ce3399cabeed8158fb`. Its folder `RLT-RL-004B/` stays byte-identical: every
measurement, prediction, refutation, incomplete run, control finding, tool and seal. This hardening adds the folder
`RLT-RL-004B-ACCEPT/` only. No experiment is measured again: every fixture derives from files the candidate's own tools
already wrote, namely the sealed developer evidence (`RLT-RL-004B/evidence/dev/`) and the developer's quick-mode dry run of
`accept4b.sh` at the candidate commit (`fixtures/dryrun-quick/`, copied unchanged from that run's work directory).

## 1. Findings to address

| ID | Finding | Where |
|---|---|---|
| W-1 | the strict comparator iterates the replay's records against a dictionary of the developer's, so a replay record that is missing, a record present twice on either side, and a developer record shadowed by a later duplicate all pass unnoticed | `RLT-RL-004B/tools/compare4b.py` |
| W-2 | a machine-dependent outcome (TIMEOUT, OOM, STOPPED) on either side is excluded from the mismatch count, so a replay containing one still reports STRICT PASS; ERROR facing a TIMEOUT is also classed as machine-dependent, and a STOPPED record is accepted without its preceding TIMEOUT or OOM | `compare4b.py` |
| W-3 | the receipt reads the hypotheses, controls, exhaustive and transfer files as they come and trusts the controls file's own summary flag, so a missing hypothesis, control, exhaustive cell or transfer slice, a verdict outside the registered vocabulary, or a summary contradicting its entries all pass | `RLT-RL-004B/tools/receipt4b.py` |
| W-4 | H-25 as written claims a strict saving from R* = ⌈ΔC/Δs⌉ readings on; that claim is false whenever Δs divides ΔC (equality at R*, strict saving only from R* + 1). The candidate reports H-25, H-25′ and H-25″ together as PROVED, so the original claim's error and its corrected identities share one verdict | `RLT-RL-004B/tools/analyze4b.py`, `evidence/dev/hypotheses.json` |
| W-5 | H-20 carries one verdict (REFUTED, by Amendment 002's B-16 rule of pairwise different node counts); its as-written falsification criteria (a DISAGREE, or graphs that coincide) appear only in a note and two evidence fields | same |

## 2. Reproduction of the weaknesses on the candidate's own tools

`tools/reproduce_gaps.py` runs the unchanged candidate tools (`compare4b.py`, `receipt4b.py`, byte-verified against the
candidate seal) on doctored copies of the fixtures and records each outcome in `evidence/gaps-reproduced.json`. Predicted
outcomes, registered here:

| Case | Doctored input | Tool | Predicted candidate outcome |
|---|---|---|---|
| W-1a | one replay record removed | compare4b | STRICT PASS |
| W-1b | one replay record written twice | compare4b | STRICT PASS |
| W-1c | one developer record written twice, the second copy with another output hash | compare4b | the later copy shadows the first; the outcome depends only on the later copy |
| W-2a | one replay record OK → TIMEOUT | compare4b | STRICT PASS, machine_dependent = 1 |
| W-2b | the developer's TIMEOUT record faced by a replay ERROR | compare4b | STRICT PASS, machine_dependent = 1 |
| W-2c | one replay record OK → STOPPED, nothing before it in its series stopped | compare4b | STRICT PASS, machine_dependent = 1 |
| W-3a | one hypothesis entry removed | receipt4b | rows written, no defect reported |
| W-3b | one control entry removed | receipt4b | CONTROL_COMPLETENESS unchanged |
| W-3c | `all_as_predicted` set true while two entries are false | receipt4b | CONTROL_COMPLETENESS = ALL |
| W-3d | one exhaustive cell removed | receipt4b | completeness gate PASS |
| W-3e | one transfer slice removed | receipt4b | transfer slices complete PASS |
| W-3f | one verdict replaced by an unregistered word | receipt4b | the word is printed as a verdict |
| W-4 | the sealed hypotheses | — | H-25 PROVED; the sealed records hold a pair with constant increments and equality at R* (B3:M6:T-5:R64, R-RED against R-INT, equal at R = 47) |
| W-5 | the sealed hypotheses | — | one H-20 entry, REFUTED |

## 3. Rules for the corrected layer

**R-1, record roster (W-1).** The expected key set is the candidate plan's roster for the mode (3,654 jobs in full mode,
2,175 in quick). On each side every expected key must occur exactly once. Each key falls in exactly one category:
EXACT, MACHINE_DEPENDENT, MISMATCH, MISSING, DUPLICATE, EXTRA (a key outside the roster).

**R-2, machine-dependent outcomes (W-2).** A key is MACHINE_DEPENDENT only when the two statuses differ, at least one of
them is TIMEOUT or OOM, or one is STOPPED and its side has a TIMEOUT or OOM earlier in the same series (series and order
from the candidate's plan), and neither status is ERROR, NONCANONICAL or REFUSED. Every other status difference is a
MISMATCH. Reproduction verdicts, kept apart:

| Verdict | Condition |
|---|---|
| EXACT_REPRODUCTION | every key EXACT and every experiment file the same |
| REPRODUCED_WITH_MACHINE_DEPENDENT_OUTCOMES | no MISMATCH, MISSING, DUPLICATE or EXTRA; at least one MACHINE_DEPENDENT key; every experiment file the same; the hypotheses and controls whose values differ listed by name for review |
| NOT_REPRODUCED | anything else |

Experiment files compared: `e0.json`, `exhaustive.json` (keyed by cell, the key sets equal, no duplicate keys),
`transfer.json`, `ranks.json`, `graphs.json` (cells keyed, key sets equal, no duplicates), `lean.json`; derived files:
the hardened hypotheses and the controls. Machine-dependent fields are the candidate comparator's list.

**R-3, receipt rosters (W-3).** The hardened receipt checks each roster against its registered source, never against the
file's own summary, and fails closed:

| Roster | Expected |
|---|---|
| runs | R-1 |
| experiments | E-0 (`e0.json` with H-17 and P-3), E-1 and E-9 (the 7 frozen slices, the 6 published boundaries, the instrument part, the 6 matched cells), E-2 to E-4 (the plan's exhaustive cells for the mode), E-5 and E-6 (runs), E-7 (`graphs.json`: the plan's T-1 cells for the mode, H-22, the packaging controls; `ranks.json`; `lean.json` with its 9 theorems), E-8 and E-10 (their hypotheses present) |
| hypotheses | the registration's H-1 to H-29, Amendment 001's primed and new hypotheses, Amendment 002's H-25″, and the split entries of R-4 and R-5; each with a verdict from the registered vocabulary and a non-empty evidence class |
| controls | P-1 to P-11 and N-1 to N-20, each with predicted, observed and a boolean as_predicted; the summary recomputed from the entries |

A section lists every missing, duplicate, extra or malformed item by name.

**R-4, H-25 (W-4).** The hardened hypotheses keep the candidate's entries and add:

| Entry | Verdict | Basis |
|---|---|---|
| H-25 (as written: strict saving from ⌈ΔC/Δs⌉) | REFUTED | counterexample ΔC = 2, Δs = 1: totals equal at R* = 2, strictly lower only from 3; observed: B3:M6:T-5:R64, R-RED against R-INT, constant increments, equal at R = 47, strictly lower from 48 |
| H-25 (accounting identity) | PROVED | T_a(R) − T_b(R) = ΔC − RΔs |

H-25′ and H-25″ keep their PROVED verdicts as the corrected statements.

**R-5, H-20 (W-5).** The hardened hypotheses add:

| Entry | Verdict | Criterion |
|---|---|---|
| H-20 (as-written criteria) | CONFIRMED when no graph output disagrees with O-3 and no two graphs coincide in any cell (equal node and edge counts taken as the coincidence test), REFUTED otherwise | registration §4.4 |
| H-20 (Amendment 002 B-16 rule) | the candidate's verdict, REFUTED | pairwise different node counts |

The receipt rejects a hypotheses file in which H-20 or H-25 appears with only one criterion.

## 4. Adversarial controls of the corrected layer

`tools/tests_h.py` runs each on doctored copies of the fixtures, with the prediction registered here:

| ID | Doctored input | Predicted corrected outcome |
|---|---|---|
| AH-1 | one replay record removed | NOT_REPRODUCED, the key MISSING |
| AH-2 | one replay record written twice | NOT_REPRODUCED, DUPLICATE |
| AH-3 | one developer record written twice (shadowing) | NOT_REPRODUCED, DUPLICATE |
| AH-4 | one replay record outside the roster | NOT_REPRODUCED, EXTRA |
| AH-5 | one replay record OK → TIMEOUT | REPRODUCED_WITH_MACHINE_DEPENDENT_OUTCOMES, never EXACT |
| AH-6 | the developer's TIMEOUT faced by a replay ERROR | NOT_REPRODUCED, MISMATCH |
| AH-7 | replay STOPPED with no TIMEOUT or OOM before it in its series | NOT_REPRODUCED, MISMATCH |
| AH-8 | replay STOPPED after its own TIMEOUT earlier in the series | MACHINE_DEPENDENT for both keys |
| AH-9 | one hypothesis removed | hypotheses roster FAIL, the id named |
| AH-10 | one control removed | controls roster FAIL, the id named |
| AH-11 | summary true while two entries are false | the recomputed summary lists both; CONTROL_COMPLETENESS = FINDINGS |
| AH-12 | an unregistered verdict word | hypotheses roster FAIL |
| AH-13 | one exhaustive cell removed | experiments roster FAIL |
| AH-14 | one transfer slice removed | experiments roster FAIL |
| AH-15 | the hardened H-20 split collapsed into one entry | hypotheses roster FAIL |
| AH-16 | the hardened H-25 as-written entry removed | hypotheses roster FAIL |
| AH-17 | an exhaustive cell listed twice | experiment comparison FAIL, DUPLICATE |
| AH-P1 | the dry-run replay against the sealed developer evidence, unchanged | EXACT_REPRODUCTION (quick) |
| AH-P2 | the sealed developer evidence against itself | EXACT_REPRODUCTION (full) |
| AH-P3 | the hardened receipt on the sealed developer evidence and on the dry-run replay | every roster complete; the two control findings N-2 and N-20 reported as FINDINGS |

## 5. Verification and stop

After the corrected tools are written, `tools/verify-h001.sh` runs from a fresh clone of the hardening commit: the candidate
seal and the hardening seal, `reproduce_gaps.py`, `tests_h.py`, and the hardened receipts AH-P3, all without running any
experiment. `tools/accept-h001.sh COMMIT quick|full WORKDIR` is the hardened acceptance procedure for the VPS: it runs the
candidate's pipeline unchanged and replaces only the comparison and the receipt. Then stop for review.

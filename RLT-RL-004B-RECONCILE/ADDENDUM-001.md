# RLT-RL-004B — Acceptance reconciliation addendum 001: registration

2026-12-29. Registered before any reconciliation tool is written.

## 1. What the VPS run reported

The independent VPS run of `RLT-RL-004B-ACCEPT/tools/accept-h001.sh` at the hardened acceptance commit `c9706bb`, in
full mode, reproduced all 3,654 axis records exactly. The hardened comparator returned **NOT_REPRODUCED**, with one
discrepancy: control **P-1** failed in the replay while it passed in the developer evidence. The acceptor reports that
every manifest and source pin verified and that the working tree was clean.

**Cause, as registered here.** P-1 (Amendment 002, B-15, implemented in `RLT-RL-004B/tools/controls4b.py`) passes only
when `git diff 154b036 -- . ':!RLT-RL-004B'` is empty. The developer evidence was produced at `831c1d3`, where nothing
outside `RLT-RL-004B/` had changed since the base. The VPS replay ran at `c9706bb`, which adds `RLT-RL-004B-ACCEPT/`,
the hardening folder registered in `RLT-RL-004B-ACCEPT/HARDENING-001.md`. P-1 at `c9706bb` therefore sees a change outside
`RLT-RL-004B/` and fails, as its rule requires.

## 2. Preserved unchanged

| Item | Status |
|---|---|
| the VPS verdict NOT_REPRODUCED and its comparison record `compare_h.json` | kept as recorded; the reconciliation reads it and reports it verbatim with its hash |
| the replay's failed P-1 record in `controls.json` | kept as recorded; reported verbatim |
| the hardened comparator `compare_h.py`, its rules R-1 and R-2, and its verdict vocabulary | unchanged; the reconciliation runs it as it is and adds no category and no exception |
| the frozen candidate `5909125` (`RLT-RL-004B/`), its sealed evidence and tools | unchanged; verified, never rewritten |
| `RLT-RL-004B-ACCEPT/` as sealed at `c9706bb` | unchanged; verified against its sealed manifest |
| every file outside these folders, as at the base `154b036` | unchanged; verified |
| every experiment | measured once; nothing runs again |

The reconciliation reports a second, separate verdict beside the preserved one; it replaces nothing.

## 3. Pins

| Pin | Value |
|---|---|
| base of the study (004A acceptance) | `154b03662948aa7af94952a0f4930b409d94a7a8` |
| upstream archive | `b79c4275c2fe1aa81ced189aba3a7786e02d363b` |
| frozen candidate | `5909125c80a85c9c082522ce3399cabeed8158fb`; `RLT-RL-004B/SHA256SUMS` SHA-256 `04e248ff5441b65d347b84a0a2d47ecb563bcfec37619031c90e70f364f7bdcb` |
| hardened acceptance commit (the VPS run) | `c9706bb05ccf7c7a79deaa88c5f00225bd0ee5b9`; `RLT-RL-004B-ACCEPT/SHA256SUMS` SHA-256 `191872fd2bb41613d5460128e29ea4a25adb6d2c4cbbe24fcc11a7223c052d96` |
| folders allowed to differ from the base | `RLT-RL-004B/` (the candidate), `RLT-RL-004B-ACCEPT/` (hardening 001), `RLT-RL-004B-RECONCILE/` (this addendum) |
| acceptance archive | `acceptance-h001.tar.gz` on the VPS; its SHA-256 is supplied by the operator from the VPS run's own output and recorded in the reconciliation record |

## 4. Reconciliation rules

All checks are read-only. The archive is opened from a temporary extraction; the repository is a fresh clone. A check
that cannot run counts as failed.

| ID | Check | Passes when |
|---|---|---|
| Q-0 | archive integrity | the archive's SHA-256 equals the operator-supplied value; it extracts without paths outside its root; it holds `accept-h.txt`, `run/stages.txt`, `run/runs.jsonl`, `run/compare_h.json`, `run/controls.json`, `run/hypotheses.json` and the experiment files, and `accept-h.txt` names the clone commit `c9706bb` |
| Q-1 | the preserved verdict, recomputed | `compare_h.py` (unchanged, from the pinned hardening folder) run on the sealed developer evidence against the extracted run reproduces the archive's `compare_h.json` exactly, verdict NOT_REPRODUCED included |
| Q-2 | the discrepancy, localized | in that comparison every one of the 3,654 keys is EXACT, every experiment file is the same, the hardened hypotheses are the same, and the controls differ in exactly one key, P-1 |
| Q-3 | the failed P-1 record, read | in the archive's P-1 entry every manifest has no failing entry, the source pin has no failing entry, the worktree outside `RLT-RL-004B/` is clean, and the single failing condition is `outside_004B_unchanged_since_base` |
| Q-4 | frozen candidate unchanged | in the clone, `RLT-RL-004B/` at the acceptance commit and at the reconciliation commit is identical to `5909125`; its manifest has the pinned hash; every entry verifies; the folder holds no file outside its manifest |
| Q-5 | earlier evidence unchanged | every path that differs between `154b036` and the commit under test lies in an allowed folder; every `SHA256SUMS` outside the three folders verifies (the two pre-existing conventions of Amendment 002 B-15 included); the source pin verifies against `b79c427`; implemented independently of `controls4b.py` |
| Q-6 | hardening folder separately | `RLT-RL-004B-ACCEPT/` at the commit under test is identical to `c9706bb`; its manifest has the pinned hash; every entry verifies; the folder holds no file outside its manifest |
| Q-7 | the cause, explained | the paths outside `RLT-RL-004B/` that differ between `154b036` and `c9706bb` are exactly the files of `RLT-RL-004B-ACCEPT/`, which is the change P-1 reported |

**Reconciliation verdict.** RECONCILED when Q-0 to Q-7 all pass; NOT_RECONCILED otherwise, with every failing check
named. RECONCILED means: every experiment record reproduced exactly, and the one discrepancy is P-1 reporting the
registered hardening folder. The preserved verdict stays NOT_REPRODUCED; the record carries both.

## 5. Adversarial controls

`tools/tests_r001.py` runs each on a doctored copy, with the predicted outcome registered here. The archive used by the
controls is a **SIMULATED** archive built without measuring: the sealed developer evidence, with `controls.json` taken
from the candidate's own `controls4b.py` evaluated at `c9706bb` (P-1 then fails, as on the VPS), `compare_h.json` from the
unchanged hardened comparator, and the layout of `accept-h001.sh`. It stands in for the VPS archive in the controls only;
the reconciliation of record runs on the VPS archive itself.

| ID | Doctored input | Predicted |
|---|---|---|
| RC-1 | a file outside the allowed folders changed in a commit (`Scripts/A_withdrawal.py`) | Q-5 fails; NOT_RECONCILED |
| RC-2 | an unauthorized new folder outside the allowed folders | Q-5 fails |
| RC-3 | one file of the frozen candidate changed | Q-4 fails |
| RC-4 | one hardening file changed and its manifest entry rewritten to match | Q-6 fails (pinned manifest hash) |
| RC-5 | an unlisted file added to the hardening folder | Q-6 fails |
| RC-6 | an earlier manifest's entry altered (`RLT-RL-004A/SHA256SUMS`) | Q-5 fails |
| RC-7 | the source pin altered (`RLT-RL-001A/baseline/SOURCE-SHA256SUMS`) | Q-5 fails |
| RC-8 | a wrong archive hash supplied | Q-0 fails |
| RC-9 | `accept-h.txt` naming another commit | Q-0 fails |
| RC-10 | one record of the archive's runs forged (output hash changed) | Q-1 and Q-2 fail |
| RC-11 | the archive's `compare_h.json` forged to EXACT_REPRODUCTION | Q-1 fails |
| RC-12 | a second control forged to differ (N-12 flipped) | Q-2 fails |
| RC-13 | a hypothesis verdict forged | Q-2 fails |
| RC-14 | the archive's P-1 entry forged to also show a failing manifest | Q-3 fails |
| RC-15 | the archive's P-1 entry forged to pass | Q-1 or Q-2 fails (the developer and replay P-1 then agree, so the recomputed comparison differs from the archive's record) |
| RC-16 | an archive member with a path outside its root | Q-0 fails |
| RC-P1 | the simulated archive, unchanged | RECONCILED; preserved verdict NOT_REPRODUCED reported verbatim |
| RC-P2 | the reconciliation run twice | identical records |

## 6. Procedure and stop

`tools/reconcile-r001.sh ARCHIVE SHA256 RECONCILE_COMMIT WORKDIR` (read-only): fresh clone at the reconciliation commit,
Q-4 to Q-6 for both the acceptance commit and the reconciliation commit, Q-7, then Q-0 to Q-3 on the archive; writes
`reconciliation.json` and `reconciliation.tsv` to WORKDIR. Commit, seal and push; then stop for independent VPS review.
No publication and no author outreach.

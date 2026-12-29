# RLT-RL-004B — Acceptance reconciliation 001: results

The addendum (`ADDENDUM-001.md`) was committed at `fe1c026`, before any reconciliation tool. The tooling was committed
at `4fc3bb6` and verified from a fresh clone of that commit (`evidence/fresh-clone-verify/`). No experiment ran; no sealed
evidence, no earlier folder and no comparator changed: `RLT-RL-004B/` is identical to `5909125` and
`RLT-RL-004B-ACCEPT/` is identical to `c9706bb`.

## 1. What the tooling does

`tools/reconcile_r001.py` runs checks Q-0 to Q-7 read-only, reading every repository fact from git objects of the
named commits (through one `git cat-file --batch` process) and the archive from a temporary extraction. It runs the
hardened comparator `compare_h.py` unchanged, from the hardening folder it has just verified. It writes two verdicts
side by side: the **preserved** verdict (the archive's own `compare_h.json`, reported verbatim with its SHA-256, and
its failed P-1 record) and the **reconciliation** verdict (RECONCILED or NOT_RECONCILED, each failing check named).

| Check | Reads |
|---|---|
| Q-W | the clone's worktree equals HEAD (the comparator reads it) |
| Q-4 at c9706bb and at the reconciliation commit | `RLT-RL-004B/` against `5909125`, its pinned manifest hash, every entry, no unlisted file |
| Q-5 at both commits | every path changed since `154b036` inside the three allowed folders; every earlier manifest (with the two conventions of Amendment 002 B-15); the source pin against `b79c427`; independent of `controls4b.py` |
| Q-6 at both commits | `RLT-RL-004B-ACCEPT/` against `c9706bb`, its pinned manifest hash, every entry, no unlisted file |
| Q-6r | the reconciliation folder's own seal |
| Q-7 | the paths outside `RLT-RL-004B/` changed between `154b036` and `c9706bb` are exactly the hardening folder's files |
| Q-0 | archive hash against the operator's value, safe members, required files, clone commit `c9706bb` in `accept-h.txt` |
| Q-1 | the unchanged comparator, re-run on the archive, reproduces the archive's `compare_h.json` exactly |
| Q-2 | 3,654 keys EXACT, every experiment file the same, hardened hypotheses the same, controls differing in exactly P-1 |
| Q-3 | the archive's P-1 record: manifests and source pin without failure, clean worktree, and the change outside `RLT-RL-004B/` as its only failing condition |

## 2. Adversarial controls (`evidence/fresh-clone-verify/tests.json`)

The archive used here is SIMULATED (SHA-256 `7b11337311b4c8fc94bbbe2e89e7984a9803525f52ea3c6e3d19c20dc8346c17`):
the sealed developer evidence, with `controls.json` from the candidate's own `controls4b.py` evaluated at `c9706bb` and
`compare_h.json` from the unchanged comparator. Built this way, it reproduces the VPS outcome independently:
NOT_REPRODUCED, every record EXACT, controls differing in P-1 only. That confirms the registered cause.

17 of 18 controls behaved as predicted:

| ID | Doctored input | Outcome |
|---|---|---|
| RC-1, RC-2 | a change to `Scripts/A_withdrawal.py`; a new folder outside the allowed ones | Q-5 fails |
| RC-3 | one candidate file changed | Q-4 fails |
| RC-4 | a hardening file changed with its manifest line rewritten | Q-6 fails on the pinned manifest hash; Q-1 to Q-3 are not run, since the comparator would come from an altered folder |
| RC-5 | an unlisted file in the hardening folder | Q-6 fails |
| RC-6, RC-7 | an earlier manifest entry; the source pin | Q-5 fails |
| RC-8, RC-9, RC-16 | wrong archive hash; another clone commit; a member path outside the archive | Q-0 fails |
| RC-10 | one forged run record | Q-1 and Q-2 fail |
| RC-11 | the archive's verdict forged to EXACT_REPRODUCTION | Q-1 fails |
| RC-12, RC-13 | a second control forged; a hypothesis verdict forged | Q-1 and Q-2 fail |
| RC-14 | P-1 forged to show a failing manifest | Q-3 fails |
| **RC-15** | P-1 forged to pass | **caught by Q-3, not by Q-1 or Q-2 as registered.** The replay's P-1 record also lists the hardening folder's manifest (36 entries, none failing), which the developer's P-1 record lacks; that field still differs after the forgery, so the recomputed comparison matches the archive's and Q-1 passes. Q-3 rejects the forged entry, and the verdict is NOT_RECONCILED. The registered prediction is kept, and this is a finding |
| RC-P1 | the simulated archive, unchanged | RECONCILED; preserved verdict NOT_REPRODUCED and the failed P-1 record reported verbatim |
| RC-P2 | run twice | identical records |

## 3. VPS procedure, read-only, on the existing archive

```
bash RLT-RL-004B-RECONCILE/tools/reconcile-r001.sh \
  /path/to/acceptance-h001.tar.gz <SHA-256 printed by the VPS run> <reconciliation commit> WORKDIR
```

It clones the reconciliation commit, runs Q-0 to Q-7, checks that the archive's hash is unchanged afterwards and that
the checkout is clean, and writes `WORKDIR/out/reconciliation.json` and `.tsv` with both verdicts. It runs no experiment
and writes nothing outside WORKDIR. The reconciliation of record is the one this procedure produces on the VPS archive;
the simulated archive serves the controls only.

# RLT-RL-004B — Independent acceptance

**Decision:** scoped acceptance, confirmed by Dan Hawkley on December 29, 2026: accepted within the registered finite boundary-optimization scope,
following the independent VPS replay at the hardened acceptance commit and the independent VPS reconciliation at
`b70b75c`. This is an experimental acceptance of the registered study. David Swanagon's own formulations remain author
items, recorded in §5 and in `PUBLICATION.md` §7.

| Item | Commit or value |
|---|---|
| Base (004A acceptance) | [`154b03662948aa7af94952a0f4930b409d94a7a8`](https://github.com/thinkthoughts/InfinityTwo/tree/154b03662948aa7af94952a0f4930b409d94a7a8) |
| Registration · Amendment 001 · Amendment 002 | `63c85ee` · `9da1da4` · `f3a13f7` |
| Frozen candidate | [`5909125c80a85c9c082522ce3399cabeed8158fb`](https://github.com/thinkthoughts/InfinityTwo/tree/5909125c80a85c9c082522ce3399cabeed8158fb/RLT-RL-004B); manifest SHA-256 `04e248ff5441b65d347b84a0a2d47ecb563bcfec37619031c90e70f364f7bdcb` |
| Acceptance hardening 001 | [`c9706bb05ccf7c7a79deaa88c5f00225bd0ee5b9`](https://github.com/thinkthoughts/InfinityTwo/tree/c9706bb05ccf7c7a79deaa88c5f00225bd0ee5b9/RLT-RL-004B-ACCEPT); manifest SHA-256 `191872fd2bb41613d5460128e29ea4a25adb6d2c4cbbe24fcc11a7223c052d96` |
| Reconciliation 001 | [`b70b75c674c8071251e70d15bd6c55ff4d44c571`](https://github.com/thinkthoughts/InfinityTwo/tree/b70b75c674c8071251e70d15bd6c55ff4d44c571/RLT-RL-004B-RECONCILE); manifest SHA-256 `24c10e9403d94a4f9b7849c3396339f925b76399280e2fe93d3a308159cb8153` |
| VPS acceptance archive `acceptance-h001.tar.gz` | SHA-256 `f17ac86feefdaab71e99a73ef1744ee207b91ed82a4c1525dcb6756d44fabe97` (independently obtained by the acceptor) |
| VPS reconciliation record `reconciliation.json` | SHA-256 `0d12d01cd7cedb687a8dd4ece928450b76dfd6f5df50d59a8f96efaf5341cb49` |
| VPS reconciliation record `reconciliation.tsv` | SHA-256 `93657c3de83679d39c670e9fb95448b934a4900d0b7620a304c793568a047470` |

## 1. Two verdicts, side by side

| Record | Verdict | Content |
|---|---|---|
| Hardened comparison (`compare_h.py`, rules R-1 and R-2), preserved | **NOT_REPRODUCED** | all 3,654 axis records EXACT; every experiment file and hardened hypothesis the same; the controls differ in one key, P-1 |
| Failed P-1 record, preserved | P-1 FAIL in the replay, PASS in the developer evidence | its single failing condition is the change outside `RLT-RL-004B/` since the base, which is the hardening folder `RLT-RL-004B-ACCEPT/` |
| Reconciliation 001 (Q-0 to Q-7), independent VPS run at `b70b75c` on the archive above | **RECONCILED** | the archive verified; the unchanged comparator reproduced the preserved verdict; the discrepancy localized to P-1; P-1's cause is exactly the hardening folder; the candidate, the hardening folder and all earlier evidence unchanged |

NOT_REPRODUCED stays the strict reproduction verdict of record. RECONCILED is a separate verdict: every experiment
record reproduced exactly, and the single discrepancy is P-1 correctly reporting the registered hardening layer. The
comparator, its categories and its verdict vocabulary are unchanged.

## 2. Receipt sections

| Section | Outcome |
|---|---|
| RUNS_ROSTER | COMPLETE · 3,654 of 3,654 |
| ANSWER_CORRECTNESS | COMPLETE · 3,345 agree with the GMP oracle O-3, 0 disagree |
| EXPERIMENTS_ROSTER | COMPLETE · E-0 to E-10 |
| HYPOTHESES_ROSTER | COMPLETE · 49 of 49 |
| CONTROLS_ROSTER | COMPLETE · 31 of 31 |
| CONTROL_COMPLETENESS | FINDINGS · N-2 and N-20, both caught by the sample as well as by exhaustive decoding |
| REPRODUCTION | NOT_REPRODUCED (preserved) · RECONCILED (reconciliation 001) |
| AUTHOR_SPECIFICATIONS | OPEN · C-1 to C-7 NOT_REGISTERED |

The developer records behind these sections: 3,471 OK, 182 NOT_APPLICABLE and 1 TIMEOUT (CD-MD on `B3:M64:T-2:R64`,
which leaves that RR cell INCOMPLETE); 196,781 exhaustive instances in 42 complete cells; 34,404 transfer cases, each
equal to its independent exact oracle; core Lean 4.37.0-rc1 checks passing. The VPS run reproduced every record exactly,
the TIMEOUT included.

## 3. Findings recorded by the acceptance layers

| Layer | Finding |
|---|---|
| Hardening 001 | 14 comparator and receipt weaknesses reproduced on the candidate's tools, then corrected; 20 of 20 adversarial controls as predicted. H-25 and H-20 each carry split entries beside the preserved candidate entries |
| Reconciliation 001 | 17 of 18 adversarial controls as predicted. RC-15 (a P-1 record forged to pass) was caught by Q-3, where Q-1 or Q-2 had been registered; kept as a finding |
| VPS replay | P-1 failed because the acceptance layer itself lies outside `RLT-RL-004B/`; the reconciliation explains this exactly |

## 4. Integrity at this commit

`tools/verify-addendum.sh` checks, read-only: the candidate, hardening and reconciliation folders equal their frozen
trees at `b70b75c` and at this commit; each manifest has its pinned hash and every entry verifies; the only paths
changed since the base lie in the four 004B folders. Its record is `evidence/integrity.txt` (RESULT INTACT).

This folder is a fourth folder outside `RLT-RL-004B/`. Reconciliation 001 lists three allowed folders, so its procedure
reproduces with the commit argument `b70b75c`, the reconciliation of record; at this commit its Q-5 reports the
addendum folder, by the same rule that made P-1 report the hardening folder.

## 5. Scope

Every result is finite and holds on the registered domains: the exchange ring T = (S + S⁻¹)/2, the published heat
boundary and its representation family, the exhaustive domains X-A to X-P4, the six transfer domains, and the cost tiers
MODEL-UNIT, MODEL-LOG, MODEL-WORD and MEASURED. The study establishes no asymptotic, general complexity, continuum or
Navier–Stokes result; Paper III was not a prerequisite. The study's minimality, acyclicity, single-distinction and
upstream–downstream readings are its own operational definitions. David's definitions of the initial act of
distinction (C-1), admitted derivation rules (C-2), the sense of minimal (C-3), the construction–evaluation inequality
(C-4), the transfer domains (C-5), the object of uniqueness (C-6) and worked examples (C-7) remain NOT_REGISTERED, with
004A's B-1 to B-10 and 003A's S-1 to S-8. The candidate's [RESULTS.md](https://github.com/thinkthoughts/InfinityTwo/blob/5909125c80a85c9c082522ce3399cabeed8158fb/RLT-RL-004B/RESULTS.md),
[RESULTS-H001.md](https://github.com/thinkthoughts/InfinityTwo/blob/c9706bb05ccf7c7a79deaa88c5f00225bd0ee5b9/RLT-RL-004B-ACCEPT/RESULTS-H001.md) and
[RESULTS-R001.md](https://github.com/thinkthoughts/InfinityTwo/blob/b70b75c674c8071251e70d15bd6c55ff4d44c571/RLT-RL-004B-RECONCILE/RESULTS-R001.md)
remain as sealed.

The three digests above were supplied by the acceptor from the VPS run's own output; the archive and records stay with the acceptor, and anyone holding them can check them with `sha256sum`. This completion (December 29, 2026) adds the confirmation to the decision line, the three digests to the pin table, a reference to the archive in the reconciliation row of §1, and this paragraph; both verdicts of §1 stand as first recorded. Author outreach follows separate approval.

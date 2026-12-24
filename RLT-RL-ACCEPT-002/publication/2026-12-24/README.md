# RLT-RL-ACCEPT-002 — Independent VPS reproduction, 2026-12-24

**Standing: 12/12 registered stages reproduced across three independent VPS executions on the same unchanged candidate.** There was no single uninterrupted all-SAME VPS run. This is a reproduction of the registered results, including negative findings and blocked requirements, not proof of all claims in the author's framework.

- Candidate: [`28ae1cab79b85cf06380d478fa10c29268ea09d8`](https://github.com/thinkthoughts/InfinityTwo/tree/28ae1cab79b85cf06380d478fa10c29268ea09d8)
- Procedure: [registered acceptance README](../../README.md)
- SDK pin: `59a69fb58921a924491b4fefa4c448f4a4f4c8ed`
- [Combined stage record](combined-stage-results.tsv) — derived from the original receipt, stage logs and resource-bound records; NOT_RUN denotes stages not selected for a retry.
- [Compact VPS evidence archive](rlt-rl-002-public-review-20261224.tar.gz) — 54 files, including the first receipt, all 17 executed stage records (logs and bounds), three candidate commit readings and all three reconciliation reports.
- [Archive SHA-256](SHA256SUMS)

## Independent execution history

| Run | Shell interpreter | SDK interpreter | Result |
|---|---|---|---|
| Initial | Python 3.10.12 | Python 3.10.12 | 8 SAME, 3 DIFFERENT, 1 BLOCKED (pip) |
| Targeted retry | Python 3.13.18 | Python 3.10.12 | r-diff, r-reproduce, r-mutants2 SAME; r-ws DIFFERENT |
| Workspace retry | Python 3.13.18 | Python 3.13.18 | r-ws SAME |

The latter two executions used isolated environments, without modifying the registered source candidate. The first retry installed NumPy 2.5.5; the workspace retry installed the pinned SDK source with NumPy 2.5.5, SymPy 1.14.0 and mpmath 1.3.0. The acceptance procedure independently provisions the primitive replay environment (NumPy 2.4.4, SymPy 1.14.0, mpmath 1.3.0). The SDK's `{python}` placeholder resolves to its own interpreter. The initial and retry discrepancies are retained, not converted into PASS. All selected SAME stage records ended with resource-bound EXIT_0.

## Final RLT-RV reconciliation

| Status | Count |
|---|---:|
| VERIFIED_PASS | 35 |
| CONTRADICTORY | 2 |
| CLAIMED_PASS | 1 |
| BLOCKED | 1 |

**Overall: INCOMPLETE** (G3 and G4 open); requirements and checks rosters BOUND. Appendix K and N remain contradictory under the registered log comparison; Appendix O is claimed only and its manuscript input BLOCKED. The final reconciliation matches the developer comparator. Numerical discrepancies, manuscript access and statement correspondence remain separate from proof-kernel acceptance. No claim about P versus NP or unrestricted continuum independence is made.

## Evidence scope and privacy

The compact archive preserves stage reports, not every raw output or executable. Its bytes were inspected, all three candidate identifiers and all 12 SAME/EXIT_0 combinations checked, and the final reconciliation and digest binding inspected. No matches were found against the 74 registered quotation fingerprints or common credential patterns. Automated scans are not a guarantee against every form of private material. The full 285 MB VPS archive is retained privately; its reported SHA-256 is `0bf159567f4c06465088a97ff680422be58882f59f9a502451cbfef6e3eea89a`. The raw archive was not uploaded or independently reviewed here; the compact archive contains the VPS checksum record. The source candidate, developer evidence and upstream repositories are unchanged. This record concerns the prior registered stages, not a replacement for their formal or empirical limitations.

# RLT-RL-002 — Amendment 002

2026-12-23. Recorded before any of the measurements, proofs or runs it governs, on Dan Hawkley's review of the developer evidence `6de2d8f`. The registration (`b2b4fe2`), Amendment 001 (`50fdcba`), the mutant registry and every committed result stay unchanged. Where this amendment and earlier documents differ, this amendment governs the new work. Manuscript-dependent items stay **BLOCKED**.

## 1. Mutation acceptance: six distinct outcomes

### Outcome classes

Every protocol run under a mutant is classified into exactly one class, by the first matching rule.

| Order | Class | Rule |
|---|---|---|
| 1 | **TIMEOUT** | the run reached its wall limit and was stopped |
| 2 | **OOM** | the process raised `MemoryError`, or ended by SIGKILL, or its peak resident memory reached 90% of the cap |
| 3 | **CRASH** | an uncaught exception other than `MemoryError` ended the run: a traceback on stderr. A failing `assert` statement in protocol code counts here, because a check that fails by assertion cannot be told apart from an incidental failure of the same kind |
| 4 | **DETECTED** | the run ended normally and the protocol's own checks report a failure: a `FAIL` line absent from the unmutated baseline, or a changed pass count, or a non-zero exit with at least one such line |
| 5 | **OTHER** | non-zero exit with neither a traceback nor a new check failure |
| 6 | **PASS** | otherwise |

A mutant counts as **caught** only when at least one of its runs is DETECTED. TIMEOUT, OOM, CRASH and OTHER are reported separately and are never counted as detections.

### Resources, fixed before running

- One run at a time, on 2 cores.
- Address-space cap of 4 GiB per protocol process (`RLIMIT_AS`). Peak resident memory is read from the kernel's per-child accounting (`wait4`).
- Wall limits as registered: 1,200 s for 002A mutants. For 3SAT Appendix H's matrix, H's own limits: 60 s per cell and 900 s for S.

### H.2 and H.2b re-scored

3SAT Appendix H scores any non-zero exit as "caught". Its matrix is re-run cell by cell: 21 faults × 8 protocols, plus 4 composition faults against S. The runs use H's own mutation functions, compiled from its unmodified source, and record class, exit, signal, wall time and peak memory for each cell. The cell with the largest peak memory identifies the protocol behind the earlier memory kills.

**Predictions.**
- **M-1:** every cell that H marks `.` is PASS.
- **M-2:** at least one cell that H marks `X` is not DETECTED.
- **M-3:** the memory kills of the 002A runs came from a single protocol, identified by peak memory.

These are hypotheses. A failure is reported as such.

### 002A mutants re-scored

All registered mutants are re-run under the classes above: the 33 base entries plus P10b, T02a2 and T02b2. The 33 include P10, T02a and T02b, whose anchors are not unique, so they stay ANCHOR.

**Prediction M-4:** T01, recorded as "caught (by timeout)", is TIMEOUT and so is not caught. Every other recorded outcome keeps its caught or not-caught status.

## 2. Appendix O in the requirement roster

The consolidated RLT-RV workspace gains two requirement rows. All 37 existing rows and their checks are kept.

| ID | Verification | Check | Claim | Predicted verdict |
|---|---|---|---|---|
| RP-PRIMITIVE-Appendix_O-input | integrity, artifact `inputs/D-2/draft.pdf` | sha256 of that path; the digest field is a placeholder of zeros, to be replaced when D-2 is attached | BLOCKED, notes: D-2 is not attached | **BLOCKED** |
| RP-PRIMITIVE-Appendix_O | semantic | none can be registered without D-2 | PASS, basis REPORTED: the published log reports 10/10 | **CLAIMED_PASS**, independent NOT_CHECKED |

**Predicted overall:** INCOMPLETE, with gates G3 and G4 open. The requirements digest changes and is published with the run.

## 3. L-1 and L-3, and the Tseitin sizes

| ID | Statement | Tool |
|---|---|---|
| L-1 | A Lean model of `compose` in natural order, executable: regions are prefixes of assignments, clauses lists of literals. **Theorem:** on m ≥ 1 disjoint positive clauses it returns exactly 3·7^(m−1) regions | Lean proof, exported and replayed by OxiLean and Nanoda (pinned and patched candidate) |
| L-1d | The Lean model and the Python `compose` with `order_given` return the same region family, as sets, on: the disjoint, signed, chain and random families for m ≤ 6, and 50 random instances with n ≤ 12 | differential test, `#eval` against Python |
| L-3 | An explicit ordered decision diagram D_m with 3m + 2 nodes. **Theorems:** it computes the formula for every m and every assignment; it is ordered; and it is reduced, with no node whose children are equal and no two nodes with the same variable and children | Lean, replayed |
| L-3b | **Lower bound:** every ordered decision diagram in natural order that computes the formula has at least 3m + 2 nodes | Lean if completed. Otherwise reported as **not proved**, with minimality resting on Bryant's canonicity theorem, which is cited and not proved |

**Tseitin (amends the A-8 report).** The refutation sizes, 40V − 161 resolution steps, are **measured** for even V from 6 to 40. They are extended here to V ≤ 200 and each is checked step by step. They remain measurements: an upper bound for each V measured, with no proved bound for all V. The phrase "linear for these graphs" is replaced by "40V − 161 at every measured size".

## 4. The 3^m construction as a separate candidate, C-E1

C-E1 was exploratory (E-1). It is registered here as its own candidate.

**Specification.** A cube descent:
- if some clause is falsified in the region, drop the region;
- if every clause is satisfied, emit the region;
- otherwise take the first clause, in clause order, that is not satisfied. Split on its first free variable, in literal order, entering the true sector first.

**Predictions.**

| ID | Prediction |
|---|---|
| CE-1 | for m disjoint three-literal clauses, with any signs and any relabelling of the variables: exactly 3^m regions, forming an exact disjoint cover of the models; checked for m ≤ 8 and 20 random signings and labellings per m |
| CE-2 | the chain family (x₁∨x₂∨x₃), (x₃∨x₄∨x₅), …: 3, 7, 17, 41, 99, 239, 577, 1393, 3363, 8119, 19601, 47321 regions for m = 1…12, following a(m) = 2a(m−1) + a(m−2) |
| CE-3 | Lean proof of 3^m for the disjoint positive family, every m |

**Independent reproduction.**
- A second implementation, written from the specification above in C. It shares no code with `explore.py`.
- A separate exact-cover checker that enumerates all assignments.
- A Lean model, executable, used for CE-3.

CE-1 and CE-2 count as reproduced when all three agree.

## 5. Consolidated acceptance procedure

A third candidate branch, `rlt-rl-acceptance-002`, merges `rlt-rl-001e` and `rlt-rl-002` without changing either. It adds `RLT-RL-ACCEPT-002/accept.sh`, which:

1. verifies every SHA256SUMS of 001E and 002;
2. runs each stage under a declared resource bound;
3. compares each stage with sealed evidence on machine-independent fields;
4. writes a receipt: one line per stage, giving SAME, DIFFERENT, NOT_RUN or BLOCKED, with wall time and peak memory.

**Budget.** At most 6 hours of wall time on 2 cores, 4 GiB per process and 12 GB of disk. A stage that exceeds its bound is stopped and recorded as TIMEOUT or OOM.

**Developer acceptance run.** It is completed first, on the exact sealed commit, from a fresh clone of the bundle. It reuses only the pinned toolchains and backends, supplied by path. Its receipt is committed beside the procedure. The VPS run uses the same script.

## Boundaries

No change to RLT, RLT-RV, the archives or upstream; no outreach. No claim about P versus NP or any Clay problem. Manuscript-dependent obligations stay BLOCKED: D-1, D-2 and D-4.

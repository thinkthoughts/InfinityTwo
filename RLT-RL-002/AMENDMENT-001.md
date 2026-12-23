# RLT-RL-002A and 002B — Amendment 001

2026-12-22. Recorded before any 002 measurement, on review of the [registration](REGISTRATION.md) (`b2b4fe2`), which stays unchanged. Where this amendment and the registration differ, this amendment governs.

## 1. RLT-RV pins: two roles, kept apart

| Pin | Role, and only this role |
|---|---|
| `59a69fb` (SDK 0.4.0+sdk004c) | workspaces: registration of requirements, submissions as published logs, independent results, reconciliation, frozen evidence |
| `5b8a95e` | Lean export reading and the OxiLean and Nanoda adapters, exactly as accepted for 001A–D2 |

Neither pin is used in the other's role, and each run records which pin served which step.

## 2. Backend identity: the registered OxiLean digest is not the VPS-accepted binary

The registration named OxiLean executable `f6b54318…`. Checked against the independently accepted VPS evidence (InfinityTwo `rlt-rl-001-publication`, archive SHA-256 `2ee3949d…`, manifest `4080e2b8…`, seal verified here):

| Backend | Registered (cloud workspace build) | VPS-accepted replay | Common |
|---|---|---|---|
| OxiLean | `f6b543187edb…` | `47b474c3382e…` | source `906967a9…`, version 0.1.7, Rust 1.97.0 |
| Nanoda, pinned | `49091e5c4886…` | `ddd38910c829…` | nanoda `7aa17cf6…`, harness `9f24b29f…` |
| Nanoda, patched | `76eee3f44cbf…` | `73161a30ff61…` | same, patch `33ab0aa5…` |

The same sources give different executables on the two machines. The accepted RLT-SDK-004C identity records already state that cross-machine binary identity is unestablished.

**Amended rule.**

- A backend is identified by source commit, toolchain, lockfile and harness.
- The executable digest is recorded per host.
- The VPS acceptance run compares against the VPS digests above, or records a new build.
- No acceptance claim depends on two machines producing the same binary.

## 3. Arithmetic-operation cost and bit cost (amends "What is measured")

Every cost is reported in two models, never merged:

| Model | Charge |
|---|---|
| **unit cost** | one per elementary operation, whatever the size of its operands: the archive's Cook–Reckhow convention |
| **bit cost** | proportional to operand length in bits. Each operation on integers of a and b bits is charged max(a, b); multiplication is charged a·b (schoolbook) |

Consequences registered now:

- **Regions.** Each region is two n-bit masks, so a mask operation costs 1 under unit cost and n under bit cost.
- **B-5, counting.** 7^m needs m − 1 multiplications under unit cost. Under bit cost it needs Θ(m²) bit operations, because the product grows to about 2.8m bits.
- **B-6, a decision diagram.** Counts carried on its nodes have the same growth.

The archive's structural acts are a third measure, reported in its own column.

## 4. Storage of the returned family (amends B-8)

Three memory figures, reported separately:

| Figure | Meaning |
|---|---|
| **returned family, information** | R regions × 2n bits |
| **returned family, measured** | bytes allocated by the returned `frozenset`, by `tracemalloc` |
| **descent** | the greatest recursion depth: the archive's `held`, at most n + 1 |

`held` measures the current path only and is never reported as the method's memory. For enumeration, output symbols are counted apart from both.

## 5. Tseitin lower bounds: only where their hypotheses are shown (amends B-9)

The descent on an unsatisfiable formula is a decision tree whose every leaf falsifies a clause, so it yields a tree-like resolution refutation of at most twice its leaf count. A lower bound on tree-like refutations then bounds the descent. The bound used is Ben-Sasson and Wigderson's:

- tree-like size ≥ 2^(w − w₀), where w is the refutation width needed and w₀ the formula's clause width;
- for a Tseitin formula on graph G, w ≥ e(G), the least number of edges leaving a vertex set of size between |V|/3 and 2|V|/3.

**Restricted claim.** A lower bound is stated for an instance only when e(G) has been computed exactly for that graph (all vertex subsets, feasible to about 24 vertices) and the formula is checked unsatisfiable. The predicted floor is then 2^(e(G) − 3)/2 leaves. No bound is claimed for 3-regular graphs in general.

| Family | Status |
|---|---|
| random 3-regular graphs, fixed seeds | e(G) computed per graph; floor stated per graph |
| **the archive's own family**: the cycle plus antipodal chords, i.e. the Möbius ladder | hypothesis A-8 below; no exponential floor predicted |
| prism graphs (a second 3-regular family of low expansion) | measured; no floor predicted |

**A-8 (new, 002A).** The 3SAT README describes its Tseitin formulas as the family on which resolution is provably exponential. Its generator builds Möbius ladders. Predicted: e(G) ≤ 4 for every size, and the formulas have resolution refutations of size polynomial in n. Tests:

1. Compute e(G) exactly.
2. Produce a refutation by a fixed variable elimination and check every step independently.
3. Record its size against n.

The archive's statement that the assertion stays linear on this family is a separate claim. It is replayed, not disputed.

## 6. Blocked until the manuscripts are attached

Mapping archive claims to the papers' theorem numbers needs D-4 and is marked **BLOCKED**. Replay, audit and cost measurement need only the code and the logs, so they proceed. Appendix O of the primitive archive is NOT_RUN for want of D-2, as registered.

## 7. Unchanged

All other registered predictions, stop rules and boundaries. No upstream change and no outreach.

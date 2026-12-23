# RLT-RL-002A and 002B

Independent reproduction of three Relational Lysis archives (primitive architecture, pvnp, 3SAT), and a matched-cost study of the 3SAT composition function.

| File | Content |
|---|---|
| [REGISTRATION.md](REGISTRATION.md) | scope, predictions, criteria, estimates: committed first |
| [AMENDMENT-001.md](AMENDMENT-001.md) | corrections recorded before any measurement |
| [RESULTS.md](RESULTS.md) | results under Amendment 001, held for independent VPS acceptance |
| [AMENDMENT-002.md](AMENDMENT-002.md) | outcome classes, Appendix O rows, L-1 and L-3, C-E1, acceptance procedure: registered before the work |
| [RESULTS-002.md](RESULTS-002.md) | results under Amendment 002 |
| [mutants/](mutants/) | registered mutants, with predictions |
| [tools/](tools/) | replay, mutation, cost, comparison, exploration and Lean replay tools; `outcome.py`, `mutate2.py`, `h_matrix.py`, `diff_lean.py`, `a8_extend.py`, `ws002b.py` (Amendment 002) |
| [ce1/ce1.c](ce1/ce1.c) | the independent C implementation of C-E1 |
| [lean/](lean/) | `CoverBound.lean` (L-2); `Compose.lean` (L-1, L-3, CE-3) and `AxiomsCompose.lean` |
| [workspace-src/](workspace-src/) | inputs of the 37-row RLT-RV workspace (SDK `59a69fb`); `tools/ws002b.py` derives the 39-row roster from it |
| [evidence/](evidence/) | everything measured; sealed in SHA256SUMS |
| [reproduce.sh](reproduce.sh) | rerun and compare the Amendment 001 items on machine-independent fields; the Amendment 002 items are replayed by `RLT-RL-ACCEPT-002/accept.sh` |

The upstream archives are read only. Nothing here bears on P versus NP.

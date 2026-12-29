# RLT-RL-004B — implementation fixes after the pre-measurement commit

The registration, both amendments and the plan were committed and pushed at `f3a13f7` before any registered
measurement. The first developer execution from a fresh clone of `f3a13f7` completed every measurement stage
(E-0, axis cells, verification, exhaustive domains, transfer, ranks, graphs, Lean) and stopped in the analysis stage.
The fixes below change only the analysis script; no method, oracle, counter, input or rule changed. The developer
evidence was then regenerated from a fresh clone of the fix commit, and the strict comparator was run between the two
executions' measurement records.

| ID | File | Defect | Fix | Effect on measurement |
|---|---|---|---|---|
| F-1 | `tools/analyze4b.py` | the runner's part status (`'status': 'OK'`, a string) sits beside the six published-boundary records, and H-2's loop called `.get` on it | the published-boundary records are filtered to dictionaries | none: the analysis read nothing else from that key |
| F-2 | `tools/analyze4b.py` | H-20's evidence reported node counts only | the evidence also reports whether the four graphs' outputs agree everywhere and whether any two graphs share both node and edge counts, the two refutation clauses H-20 states as written; the verdict stays the registered B-16 rule | none |

`analyze4b.py` SHA-256 at `f3a13f7`: `8bc969e91aa4d2070d0cbfe3adff64407b601cd674cb96bb643b47eac314a91e`; after the fixes: `6e53916437ef5adfa56360f7274f84d5a800d6dac5320713e0753c368f801a4d`.

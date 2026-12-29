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

| F-3 | `tools/verify4b.py` | in quick mode the verifier compared the full runs file with the quick roster, so the developer's quick-mode verification (run on a copy of the full runs file) reported every non-quick record as outside the roster; an acceptance quick replay writes quick records only and was unaffected | in quick mode the records are restricted to the quick cells before the check | none: found in the quick-mode step after the full pipeline of `34a0224` had passed verification with no defect |

| F-4 | `tools/analyze4b.py` | in quick mode the analysis restricted its cells but still looked up records of non-quick cells named by a rule (H-16 at M = 64, H-21 at k = 1,024 and 10⁴), so the developer's quick-mode analysis, run on the full runs file, found records a quick replay never writes; found by the developer dry run of `accept4b.sh` in quick mode at `6a3a245` (hypotheses and controls differed, every record and every other JSON the same) | records of cells outside the analysis scope are ignored | none in full mode (every cell is in scope) |
| F-5 | `tools/devrun4b.sh` | the developer's quick-mode analysis and controls read the full runs file | they read the records of the quick cells only, exactly what a quick replay writes | the quick-mode evidence (`evidence/dev/quick/`) was regenerated |

The full developer pipeline ran twice, from fresh clones of `f3a13f7` (analysis completed with the F-1/F-2 script) and of
`34a0224`; the strict comparator found the two executions identical: 3,654 axis records the same (no mismatch, no
machine-dependent status difference) and every experiment JSON the same. The full evidence sealed at `6a3a245` came from a third fresh clone, of the F-3 commit; the sealed evidence of the
candidate comes from a fourth, of the F-5 commit, and was compared strictly with the third.

`analyze4b.py` SHA-256 at `f3a13f7`: `8bc969e91aa4d2070d0cbfe3adff64407b601cd674cb96bb643b47eac314a91e`; after F-1 and F-2: `6e53916437ef5adfa56360f7274f84d5a800d6dac5320713e0753c368f801a4d`; after F-4: `13e8d4f2834fe3a9e79a7851d73c4e4318aadbec53404c5c0f972f6d5aab46f3`.

**Record correction.** The message of commit `831c1d3` says the evidence was withdrawn from the index for regeneration.
It was not: `831c1d3` still carries the evidence sealed at `6a3a245` unchanged. The candidate commit replaces it with the
evidence regenerated from a fresh clone of `831c1d3`.

# RLT-RL-ACCEPT-003A — Sensitivity 001: O-BDD table sizes (registration only)

**Status: REGISTERED, NOT IMPLEMENTED.** Implementation waits for the acceptor's review of this registration.

**Question.** Correction 004 rule R-04(a) charges every element the O-BDD comparator initializes. The comparator's tables are fixed by its design:
- a unique table of 2^20 entries;
- a computed table of 2^18 entries, cleared before every clause.

Under that charge, A-COMP and O-BDD swap their construction order on 434 of 732 matched pairs. How much of that reversal belongs to the table sizes we chose, and how much to the method?

**Status of the sealed comparator.** The sealed `mc.c` and Correction 004's `mc004.c` stay as committed. This experiment adds separate comparator variants in `sensitivity-001/c/`, and its results are reported as a sensitivity range beside the Correction 004 figures, never in their place.

## Variants

| Variant | Unique table | Computed table | Between clauses |
|---|---|---|---|
| S0 | 2^20, as sealed | 2^18, as sealed | cleared, as sealed; figures read from Correction 004 |
| S1 | 2^20 | 2^18 | invalidated by a generation stamp, at 1 unit per clause |
| S2 | 2^k, k = max(6, ⌈log₂(4(n + 2))⌉), doubling on load factor 1 | 2^k, doubling with the unique table | generation stamp |
| S3 | 2^6, doubling | 2^6, doubling | generation stamp |

All variants charge by R-04(a): every initialized element, and every element moved or rehashed on growth, at UNIT 1, LOG 1 and WORD ⌈bytes/8⌉. Each variant is a derived copy of `mc004.c`, and its diff is committed.

**Runs.** Every finished O-BDD run of the sealed evidence (768 runs), with the same instance, order and limits (300 s, 4 GiB).

## Predictions, registered before implementation

- **H-S1, answers.** Every variant gives the same count, final nodes and peak nodes as the sealed record on every run. Canonicity fixes the node set; tables change only cache behaviour.
- **H-S2, S1 exact.** For S1, construct = Correction 004 construct − m·2^18 + m on every run: the clears are removed, and a stamp is charged per clause. Count and search are unchanged.
- **H-S3, S2 ordering.** For S2, O-BDD construct falls below A-COMP construct on at least 90 % of the 434 pairs that Correction 004 reversed (at least 391 pairs). On F1 the crossover moves to m ≤ 2.
- **H-S4, S3 cost.** For S3, the growth charge stays within 4 × the final table size per table, summed over doublings. Construct exceeds S2's on at least half the runs whose peak exceeds 2^k.
- **H-S5, MEASURED.** Wall and CPU time are reported per variant as observations only, with no prediction attached.

## Controls

- **PS-1.** S0 recomputed through the variant harness equals Correction 004's O-BDD records field for field.
- **PS-2.** On F1 m = 3, the hand-computed S1 construct equals the measured value.
- **AS-1.** A variant with its growth charge removed must break H-S4's bound check on at least one run.
- **AS-2.** A variant whose cache keeps stale entries across clauses must fail H-S1 on at least one run, or the harness must detect and report the stale hit.

## Reporting

For each instance and order, the report gives the A-COMP construct against the O-BDD construct as a range over S0 … S3. A comparison is called robust when its direction holds for all four variants. It is called table-dependent otherwise, and is reported with the variant at which it turns.

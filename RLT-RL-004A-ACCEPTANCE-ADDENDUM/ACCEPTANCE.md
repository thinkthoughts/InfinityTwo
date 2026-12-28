# RLT-RL-004A — Independent acceptance

**Decision:** accepted within the registered finite-exchange experimental scope, by Dan Hawkley on December 28, 2026, following independent full VPS replay and archive review. This is an experimental acceptance, not endorsement of the author's entire framework. The candidate and hardened acceptance folders remain sealed.

- Frozen candidate: [6bb6878dcc60962349ab2d1ff564fb0a0687b9b4](https://github.com/thinkthoughts/InfinityTwo/tree/6bb6878dcc60962349ab2d1ff564fb0a0687b9b4/RLT-RL-004A)
- Acceptance hardening: [65094abe00a4295dbe2618b9420c870300585a32](https://github.com/thinkthoughts/InfinityTwo/tree/65094abe00a4295dbe2618b9420c870300585a32/RLT-RL-004A-ACCEPT)
- Full VPS replay: Python 3.13.18, GCC 11.4.0, GMP preflight passed; candidate identity, both seals and roster verified.
- Archive SHA-256: `f5f7ec5f6817bbe7280edf249afc21a327211ea72f654820cac47a844d96a3a8`
- Receipt TSV SHA-256: `0ff46dd39c4afd7beae02fb9b1a988ed01ac62e24f8ab300ee8f85e1ddb4139c`

## Five-section receipt (unchanged)

| Section | Outcome |
|---|---|
| REPRODUCTION | SAME |
| ANSWER_CORRECTNESS | CERTIFIED |
| CONTROL_COMPLETENESS | COMPLETE |
| COST_FINDINGS | SAME_VERDICTS |
| AUTHOR_SPECIFICATIONS | OPEN |

All 199 planned cells certified; no missing or extra cells, no disagreement. All 3,887 run records accounted for: 3,885 exact, two machine-dependent, zero differing, zero execution errors. Run statuses: 3,856 OK, 17 TIMEOUT, 4 OOM, 10 STOPPED. Both extra timeouts (A1:k=3:M1024, CD-MD measured; A2:M64:k10000, IT-N retaining model) leave their cells certified by independent oracles. Seven measured timing ratios exceeded the registered band; 1,978 were within it. All 25 registered controls accounted for (12 PASS, 12 AS_PREDICTED including predicted misses, one REPORTED); 29/29 hardening tests passed, of which 27 matched initial predictions and two have a recorded post-run addendum. All 17 hypothesis verdicts reproduced, including four refutations (H-5, H-9, H-10, H-11). SAME is the registered comparison verdict, not a claim of byte identity across all measurements.

The supplied archive and receipt hashes matched the operator's reported digests. The review checked the included receipts, per-cell tally, control and hardening records, and hashes of the four receipt-bound replay artifacts included in the archive. The VPS execution was performed by the independent acceptor; the subsequent archive review did not rerun the experiments.

## Findings within the registered ranges

The published heat reading is a grouped binomial path-count evaluation; savings come from folding weights around the ring and pairing mirrored sites. The boundary in the registered implementation re-encodes the input at 2M MODEL-UNIT operations and adds derivable positions and Fraction encoding overhead. This is not a lower bound for all boundary encodings.

- RL or RL-R has the lowest registered MODEL-UNIT total in 43 of 191 axis cells, and the lowest MODEL-LOG total in 8 of 191.
- Integer-numerator streaming iteration wins the MODEL-UNIT comparison for one reading at k ≤ M on the registered A-1 cells. RL wins at k = 2M for M ≥ 8.
- At M = 6, circulant exponentiation charges fewer MODEL-UNIT operations than RL for every measured k ≥ 233; at k = 100,000 the counts are 3,617 versus 800,398.
- When all stages are requested, retaining iterations cost less than RL at every measured R; reuse of cached classical direct weights also matters for many vectors.
- The comparison charges construction, persistent representation, evaluation, and peak intermediate storage separately and certifies output agreement before cost comparison.

The registered cost models are not wall time or universal bit-complexity claims; gcd is charged as one primitive operation, storage snapshots are statement-granular, and incomplete methods are excluded from a cell's ranking. Results are bounded to M ≤ 1024, k ≤ 100,000, R ≤ 256 and b ≤ 4096. No general asymptotic, P versus NP, continuum-independence, or Navier–Stokes conclusion is established. The proposed future boundary construction (B-1 through B-10) and earlier author-dependent specifications remain open. Paper III is not a prerequisite for this result.

The developer [results](https://github.com/thinkthoughts/InfinityTwo/blob/6bb6878dcc60962349ab2d1ff564fb0a0687b9b4/RLT-RL-004A/RESULTS.md) remain unmodified.

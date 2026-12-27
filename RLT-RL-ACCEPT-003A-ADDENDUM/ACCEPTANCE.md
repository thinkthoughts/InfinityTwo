# RLT-RL-003A — Independent scoped acceptance addendum

**Decision: ACCEPTED_SCOPED, 2026-12-27 (Dan Hawkley).**

This addendum supplements the historical [findings draft](https://github.com/thinkthoughts/InfinityTwo/blob/1ba4ca7ba746150ab390417fb77a0183fee1f4e0/RLT-RL-ACCEPT-003A/FINDINGS.md) and does not alter any sealed source, evidence, manifest, receipt, or earlier acceptance definition. The draft's pending status is superseded only by the scoped decision recorded here.

## Identity and evidence

| Record | Identity |
|---|---|
| Frozen candidate | `8a02d03d1263282fca0ff7a45af7e63d76fcbbb6` |
| Acceptance procedure (Correction 006) | `1ba4ca7ba746150ab390417fb77a0183fee1f4e0` |
| Independent full Correction 005 verification | `fa6d629131a5d6728a72a2b3576a914c217731a1` |
| Amendment | Acceptance Amendment 001, revision 3 |
| Amendment SHA-256 | `5b858778c762d1186394396ad06c958867c58036d9cdfb393caa269da9b6f659` |
| Reviewed Correction 004 SHA-256 | `007e98e8d3121ae40492fd70bc9cf143fb0b6d61f064f0e3ebf7ab6f96b1885c` |
| Original strict receipt TSV SHA-256 | `c643ac3826959b316a46913bf2d6a256bab38a3b7d60273a3dab5067c8d387e7` |
| Reconciliation archive SHA-256 | `0ea14bdbb04ee373d0ee2a4adc775cb5dfd5997804a52a1ed1ee773ff657d89b` |
| Final scoped acceptance archive SHA-256 | `46cfceaa1b6af033fb62b7a3b938e84c3d149b005fb6e94bb81c79e3f2a192a0` |

Both archives were retained by the acceptor and their uploaded copies were checked against the VPS checksums. The final archive contains the JSON and TSV scoped receipts, the adoption and bookkeeping records, the full verification report, and the strict receipt checksum record. This addendum is a publication summary, not a replacement for those archives or a claim that their bytes are hosted in this repository.

## Outcome

| Dimension | Verdict |
|---|---|
| Strict reproduction | DIFFERENT (unchanged) |
| Strict acceptance | NOT_SAME (unchanged) |
| Reconciliation | RECONCILED |
| Answer correctness | CERTIFIED: 15,981 records; 1,236 agreement-only; 0 failures |
| Full Correction 004 verification | SAME: 4,966 registered records |
| Correction 004 controls | 8/8 PASS |
| Bookkeeping | AGREED WITH NOTES |
| Scoped acceptance | ACCEPTED_SCOPED |

All seven scoped gates hold: C-1 replay binding, C-2 category consistency, C-3 certified answers, C-4 executed controls, C-5 bookkeeping, C-6 amendment adoption, and C-7 independent full verification. The verification report is reused under registered R6-3 with no changes to its verification paths. The old bookkeeping status in the strict receipt is preserved; the separate acceptor verdict supplies C-5.

The independently reproduced reconciliation accounts for 414 stale C peak counters, 4 duplicated Python stop reasons, 140 machine-dependent tracing differences and 3 derived hypothesis differences, with 0 unexplained. Eight seal controls and twelve reconciliation controls passed. These results do not convert the original strict DIFFERENT verdict to SAME.

## Findings within scope

- The boundary assertion in the measured archive is an invertible re-encoding of the normalized clause list, not a precomputed answer.
- On the registered 20-vertex unsatisfiable Möbius Tseitin instance, compose makes 3,143,679 calls and returns no cube.
- F1 at m = 8 has a flat cover of 2,470,629 cubes; the reduced ordered decision diagram has 26 nodes. The representation-size comparison is distinct from computational cost.
- Under corrected MODEL-UNIT accounting at F1 m = 8, A-COMP construction costs 403,147,155 units and O-BDD 3,408,666 units (about 118-fold). Across 732 matched instance-and-order pairs, charging BDD initialization reverses the previous ordering on 434 pairs.
- The archive's pvnp operation count stays 46 at registered scales; charging ordinary integer operations gives constant MODEL-UNIT 233/234 and MODEL-LOG slopes 151/154 per bit.
- Correction 004 recorded 20 confirmed predictions and one refuted arithmetic prediction. The original prediction and negative outcomes are preserved.

See the [Corrected conclusions](https://github.com/thinkthoughts/InfinityTwo/blob/1ba4ca7ba746150ab390417fb77a0183fee1f4e0/RLT-RL-ACCEPT-003A/correction-004/CONCLUSIONS.md) and [registered amendment](https://github.com/thinkthoughts/InfinityTwo/blob/1ba4ca7ba746150ab390417fb77a0183fee1f4e0/RLT-RL-ACCEPT-003A/ACCEPTANCE-AMENDMENT-001.md).

## Acceptor's limitations

BDD construction costs depend on comparator table design; runtime measurements are machine-specific. Incomplete controls and author specifications remain open. Counts and enumerations beyond the exhaustive oracle are agreement-only, not certified. No P versus NP or asymptotic conclusion is established. Strict reproduction DIFFERENT and acceptance NOT_SAME remain unchanged. The separately registered BDD sensitivity experiment is outside this acceptance.

Author specifications S-1–S-8 and D-1, D-2, D-4 remain open. This acceptance does not imply author agreement or settle the underlying foundational questions.

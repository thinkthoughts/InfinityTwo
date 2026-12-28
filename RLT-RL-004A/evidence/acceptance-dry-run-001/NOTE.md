# Acceptance dry run 001 (developer machine; checks the procedure, not independence)

| Check | Setup | Outcome |
|---|---|---|
| Quick-mode acceptance | `tools/accept.sh 9cd3c902f7c12ae03a661a79803d25f5156535b4 quick`, fresh clone from GitHub, Python 3.13.18, about 11 minutes | every stage passed. REPRODUCTION SAME, with 2,132 records EXACT, 0 MACHINE_DEPENDENT and 0 DIFFERENT; MEASURED band 1,081 WITHIN, 0 OUT. ANSWER_CORRECTNESS CERTIFIED (108 cells). CONTROL_COMPLETENESS COMPLETE. COST_FINDINGS SAME_VERDICTS. AUTHOR_SPECIFICATIONS OPEN. `acceptance.tar.gz` SHA-256 `b769aefb…6d39a10` |
| Comparator self-test, c1 | one MODEL-LOG charge raised by 1 | DIFFERENT |
| Comparator self-test, c2 | one OK status replaced by TIMEOUT | MACHINE_DEPENDENT; the verdict stays SAME, as registered |
| Comparator self-test, c3 | one output hash replaced | DIFFERENT |
| Python 3.10.20 cross-section | 523 roster entries: fixtures, A1:k=3, A2:M6:k13, A2:M64:k89, A3:M6:a:R16, A4:M6:k64:uniform:b256 | REPRODUCTION SAME, with 520 EXACT and 3 MACHINE_DEPENDENT (CD-MD near the 120 s CPU limit timed out on the slower interpreter). Agreement, controls and analysis all ran under 3.10 |

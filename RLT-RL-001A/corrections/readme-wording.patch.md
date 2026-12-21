# Proposed README wording (not applied)

The README is the author's prose, so these are suggestions with their reasons. Each keeps the measured result and states its scope.

| Section | Now | Suggested |
|---|---|---|
| 1, "Exact, bounded and easier to compute" | "It costs less than every classical method at every tabled row" | "In the operation count used here it costs less than each listed grid scheme and solver at every tabled row. Exact repeated squaring and d'Alembert's formula on the prepared families are not in the tables; for small rings and many stages, squaring costs less" |
| 1, heat row / "forced, not modelled" | "The assertion forces the operator of its contents, unique and uniform at radius one" | add: "For the heat reading the coefficient 1/2 follows from linearity, one uniform radius-one rule, reflection, conservation, **and that no count stays where it is**. Without the last premise every r in [0, 1/2] qualifies" |
| 1, "Every classical resolution needs the continuum" | "each boundary is sufficient and minimal" | "Each boundary holds what the wrapper consumes. The heat reading itself takes V and k; M is the length of V, Q rescales, and the position values are not read" |
| 1, wave, Poisson, viscous rows | "the split replaces the integral", "one pass replaces the integral" | add: "The integral (and, for viscous Burgers, the exponential) is evaluated once, when V1, G or phi is prepared" |
| 1, "Tricks do not protect the continuum" | "There is no fourth outcome" | "Each of these 23 moves meets one of the three outcomes" |
| 5, heat | — | add: "The reading is not a sample of the classical solution: on an even ring the alternating configuration keeps its size for ever, while the classical mode decays. For a fixed mode the difference is at most (2/3) n^4 t h^2" |
| 7 | "Should a classical method be shown to beat the boundary reading on some assertion, the conclusion is that the asserted boundary was incomplete" | a criterion fixed in advance, for example: "The efficiency claim fails if, for a boundary listed in Appendix A, a method returning the same exact answer is charged fewer operations by the convention of `classical.py`." By that criterion it fails: at M = 64, k = 1 stepping costs 128 and the reading 133 |

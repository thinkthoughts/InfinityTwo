# Draft for theorem46/InfinityTwo (not submitted)

**Title:** Refuse inputs the readings cannot answer; tighten three audit guards

## Summary and usage
Your archive reproduces exactly: 259 of 259 checks, 65 of 65 faults, every log byte-identical, on CPython 3.8 to 3.14 for A–G and J and 3.13 for H. While reproducing it we found six places where a wrong input or a weakened guard passes silently. This patch closes them. **All published logs stay byte-identical**, and no reading changes for valid input.

- `heat_read(V, k)` with k < 0 returned zeros; it now raises `ValueError`.
- `wave_split` and `advect_read` accepted more counts than contents; they now raise `ValueError`.
- `certify_classical` read only the first name in `import a, b`; it now reads all of them.
- E.9 now recounts the path-weight charge too. Your published charge is correct.
- H counted ten faults as caught because a protocol stopped at its own missing source anchor. It now asks for a real failed check, and all 65 are still caught.

## Verification
`python3 -m unittest tests/test_contracts.py` has eight tests. On the current revision six of them fail; with the patch all pass. Then run A–G, J and H as in your README.

## Scope and limitations
The patch touches `Scripts/` and adds `tests/test_contracts.py`. It leaves the README, the paper's claims and the logs alone. Questions about the coefficient 1/2, the relation to the classical heat equation and the cost claim are in a separate report, which includes Lean proofs of your exchange identity.

AI disclosure: Claude (Anthropic) wrote the patch, tests and proofs under Dan Hawkley's direction; review by the submitter is required before submission.

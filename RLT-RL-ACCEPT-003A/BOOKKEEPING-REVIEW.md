# RLT-RL-003A — Bookkeeping rules for independent review

**For the acceptor.** Amendment 002 §1 requires an independent reading of the bookkeeping rule before any result is accepted. This file sets out that rule:
- what is charged, what is uncharged, and where in the code each is decided;
- points where the developer sees a possible inconsistency, listed for your judgment.

The acceptance script leaves this gate BLOCKED until you write your verdict. Nothing here pre-judges it.

Sources at candidate `8a02d03d1263282fca0ff7a45af7e63d76fcbbb6`:
- `RLT-RL-003A/AMENDMENT-001.md` §3 (cost tiers), `AMENDMENT-002.md` §1 (the rule) and §5 (MODEL-UNIT kinds);
- `RLT-RL-003A/c/mc.c`, `RLT-RL-003A/tools/mpy_child.py`, `RLT-RL-003A/tools/pvnp_prim.py`.

## 1. The rule as registered

| Charged | Bookkeeping, uncharged in MODEL tiers |
|---|---|
| M-C: every operation inside the construction and reading functions, by the kinds below | parsing the instance file; writing JSON; the model-set hash used for certification; writing cube lists |
| M-PY: phase CPU of the upstream call | loading the instance; JSON; the `CountingList` wrapper's own iteration bookkeeping |
| M-PY ENUM phase | includes the consumer's hash of each model; stated in every ENUM row |

MEASURED process figures (runner: CPU, wall, peak RSS) cover the whole process, bookkeeping included.

## 2. MODEL-UNIT kinds (M-C)

One unit each for:
- a mask operation: and, or, not, equality, zero test (`CH2`, `mnot`, `meq`, `mzero`);
- an integer comparison or arithmetic on indices and counts (`CHI`);
- each container element inserted, copied or examined (`CHE`);
- each function call, charged at the head of `go`, `barred`, `at_residual`, `classify`, `ce1go`, `band_`, `cntgo`.

The other tiers:
- **MODEL-LOG**: ℓ(x) + ℓ(y), with ℓ = max(1, bit length).
- **MODEL-WORD**: ⌈n/64⌉ per mask operation; for counts, ⌈bits/64⌉ of the larger operand.

## 3. Where the code applies it

| Item | Location | Treatment |
|---|---|---|
| instance parsing | `mc.c: load()` | uncharged: the charge counter is zero until a mode function starts |
| bands (support index of `compose`) | `run_compose`, before `go` | charged, reported apart as `charge_bands` |
| construction | `go`, `run_dpll` loop, `ce1go`, BDD `band_`/`mk` | charged |
| each reading phase | DECIDE, COUNT, NTH, ENUM blocks | charged, each in its own block (`ch_take()` between phases) |
| writing a witness or model | `word_of` followed by `CHE(n)` | charged n per model: the output itself |
| model-set hash | `hadd` | uncharged |
| JSON output, cube list file | `printf`, `MC_CUBES` | uncharged |
| BDD unique-table and cache initialization | `run_bdd` (`memset`) | uncharged in MODEL tiers; counted in peak and cumulative bytes |
| M-PY phases | `mpy_child.py: phase()` | `time.process_time` around the call only |
| M-PY readings of A-COMP | `mpy_child.py`, comp branch | 003A code over the archive's `read_region`, `free_count`, `region_str`; measured, uncharged in MODEL tiers |
| pvnp MODEL tiers | `pvnp_prim.py: CInt` | operations dispatched to `CInt` only; plain integers the function creates itself (`len`, indices) are uncharged and listed as such in Amendment 001 §3.1 |

## 4. Points the developer flags for your judgment

1. **Output writing is inside every ENUM and DECIDE charge** (`CHE(n)` per model). Methods are compared with output included; the output floor is reported separately as `enum_symbols`.
2. **O-CE1's construct charge depends on whether ENUM is on.** After correction C-2, each cube is stored at one unit (`CHE(1)`) when ENUM is enabled. So construct differs by the cube count between ENUM and non-ENUM runs: 283 against 274 units on F1 m = 2.
3. **The meters read DECIDE differently.** M-PY's A-COMP DECIDE takes `min` over the frozenset, which examines every cube. M-C reads the first cube. Python phase CPU and M-C units for DECIDE are therefore not like for like.
4. **Masks are charged at fixed width.** M-C charges MODEL-WORD at ⌈n/64⌉ words, while the Python integers the archive holds are as long as their highest set bit (Amendment 001 §3).
5. **The bands are charged apart.** `compose`'s band construction is reported as `charge_bands`, outside `charge_construct`.
6. **ENUM phases differ in their consumer hashing.** The M-PY ENUM phases of A-COMP and A-PROD include consumer hashing. The A-CL ENUM phase covers the archive method alone; its hash runs after the phase.
7. **The CInt coverage gap** (plain integers created inside a function are uncharged) applies to pvnp's MODEL tiers only.

## 5. Verdict

Write one file, `OUT/bookkeeping-verdict.txt`. Its first line must be one of:

```
AGREED
AGREED WITH NOTES
OBJECTION: <which rule or point, and why>
```

Further lines may hold notes. Only a first line beginning `AGREED` passes the gate. An objection is recorded, and the acceptance receipt reads NOT_SAME until it is resolved by a registered amendment.

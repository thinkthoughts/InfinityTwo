# RLT-RL-ACCEPT-002 — consolidated acceptance of RLT-RL-001E and RLT-RL-002

Registered in RLT-RL-002 Amendment 002 §5.

This branch merges `rlt-rl-001e` and `rlt-rl-002` without changing either. It adds only this folder. One script replays every result of both stages. Each stage runs under a declared resource bound and is compared with the sealed evidence on fields that do not depend on the machine.

## Run

```sh
sh RLT-RL-ACCEPT-002/accept.sh OUT                    # every stage, in order, then the receipt
sh RLT-RL-ACCEPT-002/accept.sh OUT e-lean r-lean      # some stages
sh RLT-RL-ACCEPT-002/accept.sh OUT receipt            # rebuild OUT/receipt.tsv from stages already run
```

**Receipt.** `OUT/receipt.tsv` has one line per stage: SAME, DIFFERENT, NOT_RUN, BLOCKED, TIMEOUT or OOM, with wall time and peak memory. The last line printed is `ACCEPTANCE=SAME` only when every stage is SAME.

## Inputs (environment)

| Variable | What it is | Stages |
|---|---|---|
| `RL_RLT_SRC`, `RL_RLT_EXE` | an RLT checkout containing commit `6514e29`, and the `rlt` binary built from it; each stage clones RLT into OUT, so the checkout is not touched | e-reproduce, e-reporter, e-et7 |
| `RL_LEAN_BIN`, `RL_HEAT_LAKE` | Lean 4.37.0-rc1 and the `.lake` of the 001A heat project (Mathlib `31ce06e`) | e-lean, r-lean, r-diff, r-reproduce (L-2) |
| `RLT_SDK_OXILEAN_VERIFY`, `RLT_SDK_NANODA_PINNED`, `RLT_SDK_NANODA_PATCHED`, `RL_RLT_RV` | the three engines, and an RLT-RV checkout at `5b8a95e` for their adapters | e-lean, r-lean, r-reproduce |
| `RL_RV_SDK` | the `rlt-rv` command at `59a69fb` | r-ws |
| network, git, python3 with numpy, gcc, zip | archive clones and pip for the pinned primitive packages | r-* |

A stage whose input is missing reports BLOCKED. It never reports a false result.

## Stages

| Stage | Replays | Compared on | Expected time, 2 cores |
|---|---|---|---|
| seal | SHA256SUMS of both folders; 001A–D2 unchanged since `e6cea62`; quotation scan | exact | 1 min |
| e-reproduce | 001E `reproduce.sh`: exhaustive checks, RLT proofs, 001C report | its own comparison | 2 min |
| e-lean | FinSat build, axioms, statement control, export digest, three-engine replay and proof-swap control | exact; digest | 15 min |
| e-reporter | reporter v2 on the 001E proofs and controls, and on the 159 library entries | exact | 8 min |
| e-et7 | ET-7 over 118 goals | t_g, class, overflow, the PROVED set; other outcomes listed | 35 min |
| r-reproduce | 002 `reproduce.sh` with `RL_SKIP_H=1`: 3SAT Appendix H is replayed in r-ws | its own comparison | 90 min |
| r-mutants2 | the 36 registered mutants under six outcome classes | class and exception of every run; caught | 50 min |
| r-hmatrix | 3SAT H.2 and H.2b cell by cell | class of every cell | 35 min |
| r-lean | Compose build, axioms, export digest, replay and control (L-1, L-3, CE-3) | exact; digest | 10 min |
| r-diff | L-1d and C-E1: Lean, Python and C implementations; exact cover | exact | 6 min |
| r-a8 | Tseitin refutations V = 6…200 | sizes and checks | 1 min |
| r-ws | the consolidated RLT-RV workspace with Appendix O on the roster: fresh reconcile with both registry digests expected | verdict and independent result of each row; overall status and gates | 50 min |

**Resource bound.**
- Total: at most 6 hours of wall time on 2 cores, and 12 GB of disk.
- Each stage also has a wall ceiling, in `accept.sh`.
- No single process may exceed **4 GiB of anonymous resident memory** (`RssAnon`). A stage that breaches either limit is stopped and recorded TIMEOUT or OOM.
- In r-ws every process also gets a 4 GiB address-space cap (`RLIMIT_AS`). 3SAT Appendix H runs one fault, `comp-barred-inverted`, whose protocol grows without bound: about 6 GiB here before the kernel stopped it. Under the cap it fails to allocate instead, which H scores the same way, so H's log is unchanged and the stage is not stopped. Stages with Lean get no address-space cap, because Lean reserves far more address space than it uses.
- Anonymous memory is counted, not total resident memory, because Lean maps Mathlib's files into memory. The mapped pages are page cache: total RSS reaches about 4.7 GiB, while anonymous memory stays near 400 MiB. Counting total RSS would stop every Lean stage for memory it does not own.

**Machine-dependent outcomes.**
- ET-7's NOT_FOUND and TIMEOUT split, and the TIMEOUT cells of the mutation runs, depend on speed.
- The comparison of ET-7 fixes only what does not depend on speed.
- The mutation comparisons fix every class. A TIMEOUT that flips on another machine is reported as DIFFERENT and examined, never silently accepted.

## Developer acceptance run

`receipt-developer.tsv` is the receipt of the developer run. Every stage ran on `dd067b1`. r-reproduce came out DIFFERENT for a reason in the procedure itself: with `RL_SKIP_H=1`, `reproduce.sh` lists the skipped Appendix H as a replay difference. `b751227` changes only that stage's decision, so it accepts exactly that one difference when H is absent from the fresh replay; seal and r-reproduce were rerun on it and are SAME. The raw receipts and logs are in [developer-run/](developer-run/). The run started from a fresh clone of its git bundle and supplied only the toolchains and engines by path. It was run in four groups, two at a time, because each background job here is limited to two hours. The VPS run may use one shell.

# RLT-RL-ACCEPT-003A — Correction 003: reconciliation of the independent replay

2026-12-26. Registered before implementation.

## The replay

Independent VPS replay of acceptance commit `2ce0149bdb33bfaf114b6af547456094d839d062`: 12 of 14 stages SAME. The acceptor reported:
- 414 C records differ, all `O-DPLL:first`, only in `peak_frame_elements`;
- 4 Python records differ in `reason`, with a doubled `series stopped at` prefix;
- 140 Python records are MACHINE_DEPENDENT;
- summary hypotheses H-3, H-11 and H-14 differ;
- the replay's own answers: 15,981 certified, 1,236 agreement-only, 0 failures.

The replay's receipt, its OUT directory and both earlier failed attempts stay as the acceptor holds them. This correction reads them and never writes into them.

## Findings from the sealed candidate (developer investigation)

### E-1. The sealed `O-DPLL:first` peaks predate correction C-1

- Correction C-1 fixed the peak-frame counter in `run_dpll`, and repeated the 414 `O-DPLL:all` runs.
- The 414 `O-DPLL:first` runs (MC_STOP=first, the DECIDE task) call the same function, and were not repeated. This was a scope error of C-1: its record in RESULTS.md says "all 414 O-DPLL full runs repeated", which is true of the full runs only.
- So the sealed `O-DPLL:first` records carry the pre-correction counter, while the sealed source computes the corrected one.

**Developer reproduction.** The candidate's own `c/mc.c` (SHA-256 `198b9241…`), built fresh and run on all 414 instances:
- all 414 differ from the sealed records;
- the difference is in `peak_frame_elements` only;
- the sealed value is larger in 414 of 414, the direction of the drift that C-1 describes.

This matches the replay exactly as reported.

**Effect on results.** No reported figure uses `O-DPLL:first` peaks. H-7 and table T7 use `O-DPLL:all`, and DECIDE certification uses the witness only. Implementation stage 1 checks this by search.

**Where the defect lies.** In the sealed evidence. The sealed implementation is correct.

### E-2. The resume path writes a doubled series-stop reason

- The sealed `RLT-RL-003A/tools/run_all.py` (lines 201 and 269) rebuilds a series stop from a logged record by storing the record's whole `reason` text.
- The next stopped record then writes `series stopped at ` followed by that text.
- The developer's tracing stage resumed after the environment stopped, and wrote 4 such records, all in shim mode:

| Record | Sealed reason |
|---|---|
| F1-m7, A-COMP@natural, shim | `series stopped at series stopped at F1-m7` |
| F1-m7, A-COMP@clause-interleaved, shim | the same |
| F1-m7, A-COMP@closing, shim | the same |
| F2-m7-seed1, A-CL:enumerate_all, shim | `series stopped at series stopped at F2-m7-seed1` |

Class (BOUNDED) and stopping instance are correct in all four; only the text is doubled. An uninterrupted run writes the single prefix.

**Where the defect lies.** In the sealed implementation (resume path), carried into four text fields of the sealed evidence. Any resumed replay can reproduce it, in either direction.

### M. The 140 machine-dependent records

- The sealed evidence has 26 limit-related Python records (TIMEOUT, or BOUNDED after a stopped series), all in tracing modes.
- The replay reports 140 MACHINE_DEPENDENT records.
- Tracing runs are never certified, so these records cannot change any certificate.

The list and the direction of each are read from the replay's comparator report in implementation stage 3. No correction is presumed.

### H. The three summary hypotheses (predicted, to be checked on the replay)

| Hypothesis | Predicted cause of the difference |
|---|---|
| H-3 | `compared` counts the M-C/M-PY comparisons whose runs finished on that machine, so it moves with MACHINE_DEPENDENT runs |
| H-11 | `runs` counts finished ENUM runs, in tracing modes too, so it moves the same way |
| H-14 | the `h14-unary:stopped` entry copies MEASURED fields (`wall_s`, `maxrss_kib`) into the summary. The strict comparator strips measured blocks from records but these fields inside the summary, so they differ on any machine. The stopping `b` and class may also move with memory |

## What stays unchanged

- the frozen candidate `8a02d03` and every file of `RLT-RL-003A/`, its evidence and manifest included;
- `strict_verify.py`: no field is added to its drop lists, and its verdict on the replay stands as reported;
- the acceptance criteria of Correction 001 D-1. ACCEPTANCE=SAME still requires REPRODUCTION = SAME;
- the bookkeeping gate, which stays the acceptor's alone;
- the replay's receipt and OUT directory, and both failed attempts.

## Correction

**1. Errata, beside the evidence and never replacing it** (`RLT-RL-ACCEPT-003A/errata/`):
- **E-1:** the 414 `O-DPLL:first` results recomputed from the candidate's sealed `mc.c`, with the source's SHA-256 and the file's SHA-256.
- **E-2:** the 4 records with the reason an uninterrupted run writes.

**2. `tools/reconcile.py`** reads the sealed evidence, the errata, the replay's `work/out/` and its `compare-strict.json`. It assigns every difference the strict comparator reported to exactly one registered category:

| Category | Rule (all conditions required) |
|---|---|
| E-1 | an `O-DPLL:first` record; the replay differs from the sealed record only in `peak_frame_elements`; the replay's value equals the E-1 erratum exactly |
| E-2 | one of the four registered records; the records differ only in `reason`; one reason equals `series stopped at ` + the other |
| MACHINE_DEPENDENT | the strict comparator classified it so (a class change involving TIMEOUT, OOM or a stopped series); listed with sealed and replay class, mode and direction |
| H-derived | H-3 and H-11: recomputed on the records that finished on both sides, they are equal. H-14: equal once the MEASURED fields `wall_s` and `maxrss_kib` inside its `stopped` entries are set aside, with class and `b` of every stopped entry equal |
| UNEXPLAINED | anything else, including any missing, extra, duplicated or truncated record, and any certificate difference |

**Outputs.** RECONCILIATION = RECONCILED only when UNEXPLAINED is empty; otherwise UNRECONCILED. The report states the strict verdict beside it, unchanged. RECONCILIATION is an additional receipt section. It does not alter REPRODUCTION or ACCEPTANCE: whether a reconciled REVIEW may be accepted is the acceptor's decision, by registered amendment.

**3. VPS re-derivation of E-1.** The reconciliation command rebuilds `mc` from the sealed source on the VPS and recomputes the 414 `O-DPLL:first` runs, which takes minutes. It requires equality with both the replay's records and the erratum, so the erratum is confirmed by an independent build, not taken on the developer's word.

**4. Reuse of VPS evidence.** Reconciliation reads the existing replay. It runs no measurement stage, and needs no new nine-hour replay. Before and after, it hashes the replay's receipt, `compare-strict.json` and every `work/out/*.jsonl`, and refuses to report if any changed.

**5. The resume defect for future replays.** The sealed `run_all.py` is unchanged. Any later resumed replay is reconciled by rule E-2, which applies in either direction.

## Controls registered with the correction (`tools/reconcile_tests.py`)

Built from the sealed evidence with the errata applied, as a synthetic replay:

| ID | Case | Expected |
|---|---|---|
| RC-0 | errata applied exactly | RECONCILED: 414 E-1, 4 E-2, nothing unexplained |
| RC-1 | one `O-DPLL:first` peak off by one from the erratum | UNRECONCILED |
| RC-2 | an `O-DPLL:first` record also differing in a ledger field | UNRECONCILED |
| RC-3 | a reason difference outside the doubled-prefix rule | UNRECONCILED |
| RC-4 | a peak difference on an `O-DPLL:all` record | UNRECONCILED: E-1 covers `O-DPLL:first` only |
| RC-5 | a tracing run turned into a TIMEOUT in the replay, with H-3 and H-11 moved by it | RECONCILED; the run listed MACHINE_DEPENDENT; H-3 and H-11 equal on the intersection |
| RC-6 | an H-11 difference not explained by the intersection (a symbol count changed in a run finished on both sides) | UNRECONCILED |
| RC-7 | an H-14 `model_log` value changed | UNRECONCILED |
| RC-8 | H-14 `wall_s` and `maxrss_kib` changed in its stopped entry | RECONCILED as H-derived |
| RC-9 | a record deleted from the replay | UNRECONCILED |
| RC-10 | a certificate status changed | UNRECONCILED |
| RC-11 | the replay's OUT modified during reconciliation | refusal |

Verification: from a fresh clone of the new acceptance commit, the seal stages, `seal-tests`, the correction tests and `reconcile_tests.py` all pass before the push.

## Implementation notes, found by the controls before any push

| ID | Found by | Defect | Fix |
|---|---|---|---|
| I-1 | RC-5 (the reconciler crashed) | `reconcile.py` mapped machine-dependent Python runs to their certificate rows with the key indexed off by one | py keys `(id, method, mode)` map to `(id, method, mode)`; C keys to `(id, method, "c")` |
| I-2 | RC-1 (a false pass) | for its first `O-DPLL:first` instance the sealed peak is exactly the erratum plus one, so the test's "erratum + 1" equalled the sealed value and left nothing to detect; the test also shared, and mutated, the erratum objects between cases | the perturbation is chosen to differ from both the erratum and the sealed value; every case deep-copies the erratum |

| I-3 | the fresh-clone end-to-end run (the checkout was no longer clean afterwards) | loading `strict_verify.py` through `importlib` made CPython write `tools/__pycache__/` into the checkout, the same mechanism as Correction 002's cause | `reconcile.py` sets `sys.dont_write_bytecode` before the import; `reconcile.sh` checks the checkout is clean before and after (`git status --porcelain --ignored`) and reports CHECKOUT=DIRTY otherwise |

**Tool added: `tools/rederive_e1.py`.** It is the VPS re-derivation of E-1 (Correction §3). `reconcile.sh` runs, in order:
1. the interpreter check against the replay's `python.lock`;
2. the seal;
3. `seal-tests`;
4. `reconcile_tests.py`;
5. the E-1 re-derivation;
6. `reconcile.py`;
7. the reconciliation receipt, and an archive with its SHA-256.

**Test-only hook.** `reconcile.py` holds one: the variable `RECONCILE_TEST_MUTATE`, used only by RC-11, and inert unless set.

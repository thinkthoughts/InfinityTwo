# RLT-RL-ACCEPT-003A — Correction 002: portable seal verification

2026-12-26. Registered before implementation.

## What happened

| Attempt | Where | Outcome |
|---|---|---|
| independent VPS attempt 1 | the acceptor's VPS, acceptance commit `a4a748a5cf11922a9ffc61dab8b56cb1ff1b1bc2` | failed before measurement; its record is held by the acceptor on the VPS |
| independent VPS attempt 2 | the same | preflight SAME; seal FAILED: `RLT-RL-003A/SHA256SUMS` lists `./tools/__pycache__/pvnp_prim.cpython-313.pyc`, absent from the clone. Measurement never started |

Both attempts stay as they are. They are referred to here and never rewritten.

## Cause

1. In the developer run, `RLT-RL-003A/tools/controls.py` loaded `pvnp_prim.py` from the repository folder with `importlib`. CPython wrote `tools/__pycache__/pvnp_prim.cpython-313.pyc` beside it.
2. `RLT-RL-003A/tools/collect.sh` built `SHA256SUMS` from every file on disk (`find`), not from the files git tracks.
3. `.gitignore` excludes `__pycache__/`, so the cache never entered the commit, while its checksum did.
4. Every developer seal check ran in the developer's working tree, where the cache existed. No seal check had been run from a fresh clone.

## Inventory, from a fresh clone of `a4a748a`

| Folder | Manifest entries | Tracked files (excluding the manifest) | In manifest, untracked | Tracked, not in manifest |
|---|---:|---:|---|---|
| RLT-RL-001E | 41 | 41 | none | none |
| RLT-RL-002 | 187 | 187 | none | none |
| RLT-RL-ACCEPT-002 | 11 | 11 | none | none |
| RLT-RL-003A | 39 | 38 | `tools/__pycache__/pvnp_prim.cpython-313.pyc` | none |
| RLT-RL-ACCEPT-003A | 11 | 11 | none | none |

The cache is the only untracked generated artifact in any sealed manifest.

## What stays unchanged

- The candidate `8a02d03d1263282fca0ff7a45af7e63d76fcbbb6`, `RLT-RL-003A/` in full, and its original `SHA256SUMS`, byte for byte.
- The cache entry is **excluded** from verification and listed by name. It is never deleted from the manifest.

## Correction

**`tools/seal_check.py`** replaces `sha256sum -c` in the seal stage. For each sealed folder D, with its sealing commit REF:
- `RLT-RL-001E`, `RLT-RL-002` and `RLT-RL-ACCEPT-002` use the accepted base `28ae1ca`;
- `RLT-RL-003A` uses the candidate;
- `RLT-RL-ACCEPT-003A` uses the commit under acceptance.

It checks:

1. **Manifest identity.** D/SHA256SUMS in the checkout is byte-identical to D/SHA256SUMS at REF.
2. **Classification.** Each manifest entry is TRACKED, meaning a file in REF's tree, or GENERATED. GENERATED is only an untracked entry matching a registered pattern: a path inside `__pycache__/` ending in `.pyc`. Any other untracked entry fails the seal.
3. **Tracked entries.** Every TRACKED entry must exist in the checkout, and its SHA-256 must equal the manifest's and the SHA-256 of the blob at REF.
4. **Coverage.** Every file tracked under D at REF, other than the manifest, must have a manifest entry.
5. **Strays.** A file present under D, neither tracked at REF nor GENERATED, fails the seal. A GENERATED file present is reported and never read.
6. **Output.** For each folder: counts of verified, excluded-generated, missing, altered and stray entries, and every excluded name.

Hashing uses Python's `hashlib` and git's object store, so the check runs identically on any POSIX machine with git and Python.

**`tools/seal_tests.py`** runs as a new acceptance stage, `seal-tests`, right after `seal`. It works on a fresh local clone of the checkout, never on the checkout itself:

| ID | Case | Expected |
|---|---|---|
| ST-0 | untouched fresh clone | PASS; RLT-RL-003A lists one excluded generated entry |
| ST-1 | a required tracked file deleted (`RLT-RL-003A/evidence/c.jsonl`) | FAIL: missing |
| ST-2 | one byte of a tracked file altered (`RLT-RL-003A/RESULTS.md`) | FAIL: altered |
| ST-3 | one hash in `RLT-RL-003A/SHA256SUMS` altered | FAIL: manifest differs from REF |
| ST-4 | an unknown untracked file added under `RLT-RL-003A/evidence/` | FAIL: stray |
| ST-5 | the generated cache present with arbitrary content | PASS; listed as present and excluded |
| ST-6 | a tracked file deleted in an earlier sealed folder (`RLT-RL-002/RESULTS.md`) | FAIL: missing |
| ST-7 | a manifest entry for an untracked path outside the generated pattern, added to a copy of the manifest (with the manifest identity check disabled for this case only) | FAIL: untracked entry outside the registered pattern |

**Developer procedure.** Before any push, the seal stage, `seal-tests` and the other preparation stages run from a fresh clone of the commit to be pushed, never from the working tree. The new acceptance folder's own manifest is built from `git ls-files`.

## Acceptor's retry

- Each failed attempt's OUT directory is archived with its SHA-256, before the retry.
- The retry uses a new OUT directory.
- Measurement begins only after `preflight`, `seal`, `seal-tests`, `build` and `gen` are SAME, as before.

# RLT-RV observations from this project (registered separately; RLT-RV unchanged)

RLT-RV was used at `5b8a95e3541be478cee18e3a52305681daa41641` without modification. No integration defect was found.

| ID | Observation | Effect here |
|---|---|---|
| RV-OBS-1 | `lean_export.read` held about 4 GB of memory for the 161 MB RLHeat export. The 4096 MiB limit covers the checkers, not the reader | a host with less than about 6 GB free may fail in the reader; `RL_CORE_ONLY=1` avoids it and gives INCOMPLETE |
| RV-OBS-2 | `compare_engines` reads the export and computes closures again on each call, which took far longer than the checkers themselves (about 34 s and 26 s) | time only |

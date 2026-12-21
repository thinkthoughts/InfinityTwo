"""Writes hardening/controls.json and HARDENING-REGISTRATION.md from one table, so that both say the same."""
import json
from pathlib import Path
B = "e7f8b4775a1629c5f471dae4498bc2e36752f047"
GAPS = [
 ("AH-1", "Rosters", "`check.py replay` walks the modules and engines the run happens to contain, and looks at the 33 theorems only. A missing module, engine, or any of the other 32,071 records goes unnoticed"),
 ("AH-2", "Outcomes", "a missing outcome or NOT_RUN is skipped, and the outcomes of records other than the 33 theorems are never judged. Nothing separates FAIL, ERROR, UNSUPPORTED and TIMEOUT"),
 ("AH-3", "Control N-7", "`replay.py` accepts any outcome except PASS, so ERROR, TIMEOUT or an engine that never ran counts as a detected fault. `check.py` does not read N-7"),
 ("AH-4", "Seal and archive", "the exit codes of the manifest and of `tar` are not used, nothing is verified, `result.txt` says PASS before sealing, and a missing stage is not noticed"),
 ("AH-5", "Control N-8", "added here as the same kind of gap as AH-3: `tests_reject_upstream` accepts exit 1 for any reason, an import error included"),
]
# id, gap, mutation, verdict required of the corrected candidate, prediction for the baseline
C = [
 ("P01", "AH-1", "untouched replay evidence", "VERIFIED", "accepts"),
 ("R01", "AH-1", "module RLHeat absent", "EVIDENCE", "accepts"),
 ("R02", "AH-1", "an unregistered module added", "EVIDENCE", "refuses"),
 ("R03", "AH-1", "engine nanoda absent from the RLCore comparison and summary", "EVIDENCE", "accepts"),
 ("R04", "AH-1", "one record that is not a theorem target absent", "EVIDENCE", "accepts"),
 ("R05", "AH-1", "one record renamed", "EVIDENCE", "accepts"),
 ("R06", "AH-1", "one record duplicated", "EVIDENCE", "accepts"),
 ("R07", "AH-1", "one registered theorem absent from the summary", "EVIDENCE", "refuses"),
 ("R08", "AH-1", "an unregistered theorem added to the summary", "EVIDENCE", "accepts"),
 ("R09", "AH-1", "raw comparison file absent", "EVIDENCE", "accepts"),
 ("R10", "AH-1", "raw comparison bound to another export digest", "EVIDENCE", "accepts"),
 ("R11", "AH-1", "the patched Nanoda recorded as the pinned one", "EVIDENCE", "accepts"),
 ("O01", "AH-2", "one theorem without an outcome for one engine", "EVIDENCE", "accepts"),
 ("O02", "AH-2", "one other record rejected by OxiLean", "FAIL", "accepts"),
 ("O03", "AH-2", "one other record ERROR in the pinned Nanoda", "ERROR", "accepts"),
 ("O04", "AH-2", "one other record unsupported in OxiLean", "UNSUPPORTED", "accepts"),
 ("O05", "AH-2", "OxiLean run on RLCore ended by the time limit", "TIMEOUT", "refuses"),
 ("O06", "AH-2", "patched Nanoda declared NOT_RUN", "NOT_RUN", "accepts"),
 ("O07", "AH-2", "closure FAIL on one record while every local outcome is PASS", "EVIDENCE", "accepts"),
 ("O08", "AH-2", "an outcome outside the vocabulary", "EVIDENCE", "accepts"),
 ("O09", "AH-2", "PASS recorded where the engine's own report says rejected", "EVIDENCE", "accepts"),
 ("O10", "AH-2", "summary all PASS, raw comparison holding a FAIL", "EVIDENCE", "accepts"),
 ("O11", "AH-2", "engine report altered after its digest was recorded", "EVIDENCE", "accepts"),
 ("O12", "AH-2", "one record without its closure outcome", "EVIDENCE", "accepts"),
 ("N01", "AH-3", "N-7 outcome ERROR in one engine", "CONTROL", "accepts"),
 ("N02", "AH-3", "N-7 outcome TIMEOUT in one engine", "CONTROL", "accepts"),
 ("N03", "AH-3", "N-7 outcome UNSUPPORTED in one engine", "CONTROL", "accepts"),
 ("N04", "AH-3", "N-7 NOT_RUN in an engine that ran elsewhere", "CONTROL", "accepts"),
 ("N05", "AH-3", "one engine absent from N-7", "CONTROL", "accepts"),
 ("N06", "AH-3", "N-7 rejected for an unrelated reason", "CONTROL", "accepts"),
 ("N07", "AH-3", "N-7 absent", "CONTROL", "accepts"),
 ("N08", "AH-3", "N-7 run on an export other than the registered altered one", "CONTROL", "accepts"),
 ("N09", "AH-3", "N-7 with a second record rejected", "CONTROL", "accepts"),
 ("L01", "AH-3", "live: replay with OxiLean only; does N-7 count as detected by the engines that never ran?", "NOT_RUN", "accepts"),
 ("P02", "AH-4", "every stage PASS, seal and archive good", "PASS", "accepts"),
 ("F01", "AH-4", "tar exits 1", "FAIL", "accepts"),
 ("F02", "AH-4", "tar exits 0 and writes a truncated archive", "FAIL", "accepts"),
 ("F03", "AH-4", "the manifest cannot be written", "FAIL", "accepts"),
 ("F04", "AH-4", "one stage absent from the stage record", "FAIL", "accepts"),
 ("F05", "AH-4", "one stage recorded twice", "FAIL", "accepts"),
 ("F06", "AH-4", "a stage with an unknown status word", "FAIL", "accepts"),
 ("F07", "AH-4", "a symbolic link in the evidence", "FAIL", "accepts"),
 ("F08", "AH-4", "the archive lacks one sealed file", "FAIL", "accepts"),
 ("F09", "AH-4", "one stage NOT_RUN and tar exits 1", "FAIL", "INCOMPLETE"),
 ("F10", "AH-4", "the archive path is occupied by a directory", "FAIL", "accepts"),
 ("P03", "AH-5", "tests against the upstream Scripts", "PASS", "accepts"),
 ("T01", "AH-5", "tests that cannot import the Scripts at all", "FAIL", "accepts"),
]
H = Path(__file__).resolve().parent
json.dump({"format": "rlt-rl-001a/hardening-controls/1", "baseline": B, "gaps": [dict(zip(("id", "title", "gap"), g)) for g in GAPS],
           "controls": [dict(zip(("id", "gap", "mutation", "required", "baseline_prediction"), c)) for c in C]}, open(H / "controls.json", "w"), indent=1)
t = lambda rows: "\n".join("| " + " | ".join(r) + " |" for r in rows)
(H.parent / "HARDENING-REGISTRATION.md").write_text(f"""# RLT-RL-001A — Acceptance hardening: registration

2026-12-20. Written after reading the acceptance code of `{B}` and before running any control below or changing that code. Machine-readable: [controls.json](hardening/controls.json).

**Scope.** The acceptance procedure only. `Scripts/`, `tests/`, both Lean modules, the upstream patch, and RLT-RV at `5b8a95e3541be478cee18e3a52305681daa41641` stay as they are unless a control demonstrates a defect in them.

## Gaps

{t([("ID", "Where", "Gap on the candidate"), ("---",) * 3, *GAPS])}

## Registered replay result

- **Modules:** RLCore, 4,463 records and 18 theorems, export `505c3dddd9f03847d6a4a434b01c0a9fa9e53c15a309a91fd07de2f770317c67`. RLHeat, 27,641 records and 15 theorems, export `1b39a315998105102b65e19f13531b5667e73da0b3b764e60d8f22426fabc871`.
- **Engines:** OxiLean, pinned Nanoda, patched Nanoda candidate (sensitivity).
- **Outcomes:** PASS, local and closure, for every record in every engine. The names and order of the records are fixed in a roster made from the exports with those digests.
- **N-7:** in all three engines `RL.alternating_persists` is FAIL with a type-mismatch rejection (OxiLean `TypeMismatch`, Nanoda `def_eq` assertion). Every other record is PASS.

## Verdicts

| Verdict | Meaning | Stage | Final |
|---|---|---|---|
| VERIFIED | exactly the registered result | PASS | PASS possible |
| EVIDENCE | something missing, extra, unknown or inconsistent | FAIL | FAIL |
| CONTROL | N-7 other than registered | FAIL | FAIL |
| FAIL | a proof was rejected | FAIL | FAIL |
| ERROR | an engine gave no usable verdict | ERROR | FAIL |
| TIMEOUT, UNSUPPORTED | no verdict, for that reason | same word | INCOMPLETE |
| NOT_RUN | declared as not run | NOT_RUN | INCOMPLETE |

Absence is refused; only a declared NOT_RUN counts as not run. When several apply, the first in the table after VERIFIED decides. The final PASS is printed only after the evidence is sealed, the seal checked, and the archive read back and compared with it.

## Controls

"Required" is the verdict of the corrected candidate. "Baseline" predicts what `{B[:7]}` does with the same mutation. Missed predictions stay on record.

{t([("ID", "Gap", "Mutation", "Required", "Baseline"), ("---",) * 5, *C])}
""")
print(len(C))

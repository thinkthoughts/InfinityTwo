# RLT-RL-001B to 001D — Consolidated acceptance: registration

2026-12-21. Written before the procedure or any replay of these modules. Scope: 001B, 001C, 001D and 001D2.

## Stages

| Stage | PASS means |
|---|---|
| S01-SOURCE | clean checkout at the given commit; 001A files equal to `74376ec`; sealed evidence matches |
| S02-QUOTATION | no commit after `74376ec` holds the author's comment verbatim: public files keep the paraphrase |
| S03-LEAN | official Lean 4.37.0-rc1; every module builds |
| S04-EXPORTS | exports have the registered digests |
| S05-INVENTORY | 001B inventories and cross-check as recorded |
| S06-REPORTS | 001C reports as recorded |
| S07-FINITE | 001D and 001D2 checks as recorded, faults included |
| S08-RLT-SOURCE | RLT at its pin, certificates regenerated in a scratch copy, binary built from the pin |
| S09-CONTROLS | 21 of 21 reporting controls |
| S10-RLT-LIBRARY | all 159 library proofs: 001B models and 001C reports as recorded |
| S11-REPLAY | every record of the new export accepted by OxiLean and the pinned Nanoda, through unmodified RLT-RV; patched Nanoda as sensitivity |
| S12-REPLAY-CONTROL | a proof exchanged for another is rejected by every engine, and by record |

PASS needs all twelve. A missing backend gives NOT_RUN and the result INCOMPLETE. The evidence is then sealed, archived and read back.

## Predictions

- S11: every record PASS in all three runs. `C.admitted` rests on `sorryAx`; it is a control and is left out of the replayed export.
- S12: FAIL for the altered theorem in every engine, PASS for the others.

A developer run comes first, and is labelled as such. **Acceptance is Dan Hawkley's independent run.**

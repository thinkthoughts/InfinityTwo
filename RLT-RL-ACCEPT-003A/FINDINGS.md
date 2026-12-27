# RLT-RL-003A — Findings after independent replay, reconciliation and Correction 004

**Status: draft for independent review.** This report describes the state of the evidence. The acceptance verdicts belong to the acceptor: bookkeeping is BLOCKED until they write it, and Acceptance Amendment 001 is prepared and unadopted.

| | |
|---|---|
| Subject | David Swanagon's Relational Lysis archives: `3SAT`, `pvnp` and `relational-lysis-primitive`, at the pinned commits |
| Question | Does asserting a formula's boundaries avoid enumeration by building a compact representation, and what does the construction that produces answers cost? |
| Candidate | `8a02d03d1263282fca0ff7a45af7e63d76fcbbb6` (RLT-RL-003A, sealed) |
| Acceptance procedure | branch `rlt-rl-accept-003a`, Corrections 001–004 |

The report has six sections, kept apart because each rests on different evidence:
1. Certified answer correctness.
2. Reconciled reproduction.
3. Validated computational-cost comparisons.
4. Incomplete controls.
5. Unresolved author specifications.
6. Foundational commitments.

## 1. Certified answer correctness

The certificates share no code with the methods. The replay's own certificate records reconcile with the developer's: none of their records falls outside the four registered categories of Section 2.

| Task | Certified by the exhaustive oracle (n ≤ 24) | Above the oracle: agreement of ≥ 2 methods | Failures |
|---|---:|---:|---:|
| DECIDE | 5,958, by witness or DRAT proof | — | 0 |
| COUNT | 4,539 | 603 | 0 |
| ENUM | 4,537 | 549 | 0 |
| NTH-CANON | 947 | 66 (18 more rest on one method) | 0 |
| NTH-NATIVE | 531 runs whose every returned model passes `check_model` | | 0 |

**How each answer is certified:**
- **Satisfiable.** Each witness is accepted by `check_model`.
- **Unsatisfiable.** Each answer rests on a DRAT proof checked by drat-trim: 102 instances, 102 proofs.
- **Correction 004 reruns.** The 1,254 M-PY reruns under R-01/R-02 return identical counts and model-set hashes. All 996 of their witnesses are accepted, including 678 that differ from the sealed witness.

**The limit on "certified":** counts and enumerations above n = 24 rest on agreement among methods, not on certificates.

## 2. Reconciled reproduction

**Strict verdict: DIFFERENT.** It stays as recorded. The receipt line ACCEPTANCE = NOT_SAME stands under the definition of Correction 001.

**Reconciliation, verified on the VPS:** RECONCILED, with no unexplained difference and all 12 reconciliation controls and 8 seal controls passing. Every difference falls in one registered category:

| Category | Differences | Cause |
|---|---:|---|
| E-1 | 414 | The sealed O-DPLL:first records keep `peak_frame_elements` from before instrument correction C-1. The replay, with the corrected meter, writes the corrected value. The difference is in that field only, and the sealed value is larger on every record |
| E-2 | 4 | `run_all.py` stores the full reason text on resume, so four shim records carry a doubled prefix |
| Machine-dependent | 140 | measured time, RSS and allocation figures |
| Derived hypotheses | 3 | H-3, H-11 and H-14 summaries that quote the figures above |

Both errata are stored beside the sealed evidence, in `errata/`, with a manifest and with rederivation from the sealed tools.

**Scoped acceptance.** Acceptance Amendment 001 (revision 2, Correction 005) defines a separate line, SCOPED_ACCEPTANCE. It would accept this reconciled reproduction together with Sections 1 and 3 of this report, and it requires three things:
- the acceptor's own bookkeeping verdict;
- a reconciliation bound to this replay;
- an independent full verification of Correction 004.

It is prepared and unadopted, and it leaves the strict verdict as recorded.

## 3. Validated computational-cost comparisons

The cost tiers are reported separately and never summed:
- **MODEL-UNIT:** one per operation.
- **MODEL-LOG:** Cook–Reckhow, operand bit length.
- **MODEL-WORD:** 64-bit words.
- **MEASURED:** CPU, wall time, RSS, tracemalloc and the allocation shim.

Correction 004 resolved five bookkeeping objections with registered rules R-01 … R-05 and recomputed every affected measurement:
- B-01: DECIDE witness selection;
- B-02: ENUM hashing;
- B-03: uncharged integer operations in `pvnp`;
- B-04: uncharged initialization;
- B-05: O-CE1's optional storage.

Of the 21 registered predictions, 20 were confirmed and 1 refuted, the latter an arithmetic slip in the registration itself. All 8 controls pass. The full table is in [correction-004/CONCLUSIONS.md](correction-004/CONCLUSIONS.md).

**Comparisons that hold under the corrected accounting:**
- **Construction tracks the search.** On the archive's Möbius Tseitin formula at V = 20, `compose` makes 3,143,679 calls, at MODEL-UNIT 223,249,390 (published as 216,962,032), and returns no cube. CaDiCaL decides it in 1,123 decisions with a verified DRAT proof.
- **The cube family is large where models are many.** F1 at m = 8 has 2,470,629 cubes. A reduced ordered decision diagram of the same function has 26 nodes, with a peak of 110.
- **Counting through `produce` emits every model** (H-9), and `produce_nth(i)` emits at least i + 1 (H-10).
- **F1 at m = 8, construction (MODEL-UNIT).** A-COMP 403,147,155; O-CE1 641,317; O-BDD 3,408,666. A-COMP is highest, at about 118 × O-BDD.
- **`pvnp`'s structural reading.** The archive's count stays 46 at every scale, b = 0 … 256. With every integer operation charged, MODEL-UNIT is constant at 233 (WORKED) and 234 (SECOND). MODEL-LOG grows by exactly 151 and 154 per bit of scale, with zero residual.
- **Production keeps only its frames.** Its ENUM phase holds about 0.14 MB at peak at every size run.

**Comparisons that changed:**
- **A-COMP versus O-BDD construction.** The order reverses on 434 of 732 matched instance-and-order pairs once O-BDD's table initialization is charged. On F1, O-BDD costs more for m ≤ 5 and less from m = 6. RESULTS stated this comparison only at F1 m = 8, where it holds.
- **The constant MODEL-UNIT 97 in H-14** undercounted integer bookkeeping. The constancy holds; the constant is 233 / 234.
- **MEASURED ENUM figures in T3** included certification hashing for A-COMP and A-PROD. Without it, both are faster still. A-COMP at m = 7 falls from 1.70 s to 0.61 s, and the ordering against the A-CL methods holds.

## 4. Incomplete controls

These are properties of the registered design, reported beside every verdict:
- **K-1, C half: withdrawn as ill-posed.** M-C transcribes the published functions, so a source mutant never reaches it. The M-PY half ran and caught all three hidden-enumeration mutants.
- **K-2 and K-5:** one half of each was run, as registered.
- **H-14 ceiling arm:** the registered set is empty at the pin. None of the 400 assertions reaches the ceiling, and no substitute was chosen afterwards.
- **F10b (selector with auxiliaries):** every instance exceeds the registered size limits, which is a design error of Amendment 001. Its projected counts remain unmeasured.
- **Transcription basis:** O-DPLL and the M-C `compose` are transcriptions. H-3 and H-7 rest on their exact agreement with the upstream code over 711 comparisons.
- **The comparator's table size (new, Correction 004):** O-BDD's charged initialization is set by the table sizes we chose. A comparator with instance-sized tables would cost less. Whether to register one is the acceptor's decision.
- **Instructions retired:** NOT_AVAILABLE on the developer machine, whose kernel refused `perf_event_open`. Each replay records its own value.

## 5. Unresolved author specifications

The archives leave these open. They are recorded as questions and paraphrased without private correspondence:

| Item | Specification asked for |
|---|---|
| S-1 | the cost model of the descent |
| S-2 | the rule for asserting the order of mediation |
| S-3 | further relations ("better boundaries") and how they are computed |
| S-4 | whether the flat lighthouse family is intended, or a shared structure |
| S-5 | the intended readings of the count and of the i-th model |
| S-6 | the binary composition of two boundaries |
| S-7 | the representation and cost of magnitudes in `pvnp` |
| S-8 | the manuscripts and theorem numbers behind each claim |
| D-1, D-4 | the mapping from manuscript to code (inherited from RLT-RL-002) |
| D-2 | the primitive draft for Appendix O (inherited from RLT-RL-002) |

## 6. Foundational commitments

Every finding above rests on these choices, made at registration:
- **Finite scope.** Every claim is about the registered instances at the registered sizes. The work makes no asymptotic or complexity-class claim, and no claim about P versus NP.
- **Cost models.** MODEL-UNIT, MODEL-LOG and MODEL-WORD are explicit RAM cost models, applied to code transcribed from the archive. Each charge rule is published and tested, and a different charge rule gives different numbers. Correction 004 shows how far, rule by rule.
- **Equal treatment.** The archive's methods and ours run under the same limits (300 s, 4 GiB) and the same charge rules. Our comparators reach their limits too, and those limits are reported.
- **Certification over agreement.** Correctness is claimed only where a certificate exists: an oracle up to n = 24, `check_model` and DRAT. Agreement is reported as agreement.
- **Cited proofs.** The Lean theorems `cover_bound` and `ce3` are cited from RLT-RL-002, not reproved here.
- **Preservation.** Every candidate, manifest, receipt, failed attempt and negative finding stays in the repository. Errata and corrections are added beside the sealed evidence.

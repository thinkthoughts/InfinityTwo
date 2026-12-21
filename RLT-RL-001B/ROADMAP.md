# RLT-RL-001 — Roadmap after the dependency audit

2026-12-21. **Proposed.** Every stage below starts only on approval, with its own registration. RLT, RLT-RV and candidate `74376ec` stay unchanged throughout.

## Aim

For each accepted 001A result, state the weakest foundation *shown* to suffice, and mark the rest open.

## Three positions to keep apart

| Position | Accepts | Consequence for the audit |
|---|---|---|
| Actual infinity | completed infinite sets | Lean as it stands |
| Potential infinity | rules that hold at every stage, with no completed totality | universal statements stay meaningful; often identified with primitive recursive arithmetic (PRA), an identification that is itself debated |
| Strict finitism | bounded objects only | "for every k" needs its own reading; only instances and bounded statements carry over directly |

The author's position decides which stages answer his question.

## Stages

| Stage | Question | Deliverable | Accept when | Stop when |
|---|---|---|---|---|
| **G0** | What does the author mean by infinity, and by its necessity? | his wording, on record | he confirms it | no reply: continue with all three positions |
| **001C** Reporting | Can a verdict state its foundational commitments? | a specification: vocabulary, detection rule, known blind spots | it separates K-1 to K-4 and flags `no_small_index` | the universe source resists a decidable rule: report it as always present in Lean |
| **001D** Requirement, in Lean | Which commitments can be removed? | alternative proofs and restatements, each with a proved link to the accepted theorem | each removal has a proof; each failure is recorded as open | the link costs more than the original theorem |
| **001E** Finite-model arithmetic | Can bounded results hold in a theory with finite models? | a design for one axiom set, with its models | the six-site example is derivable, and a finite model is exhibited | the design needs a new symbol or rule: hand it to a separate RLT kernel review |
| **001F** Universal results | Which "for every k" results hold in PRA? | a hand derivation for one theorem, then a checked one | `stages_eq_pathSum` for coded finite configurations | the coding hides the original claim |
| **G1** Verifier | Is a new verifier warranted? | a decision record | see below | — |

**Order:** 001C and 001D first; both use existing tools. 001E and 001F depend on G0.

## Work list for 001D

Classes are my reading of the statements. Each is a hypothesis until proved.

| Class | Theorems | Hypothesis to test |
|---|---:|---|
| Closed and bounded | 1 | `six_site_example`: restated over enumerated types (`six_enumerated`); link to be proved |
| Finite data, every stage or ring size | 11 | `stages_eq_pathSum`, `stages_add`, `stages_periodic`, `total_stages`, `stages_bounds`, `stages_reflect`, `fixed_iff_const`, `stages_alt`, `alternating_persists`, `loop_eq_folded`, `heat_read_correct`: each value depends on finitely many sites, so finite lists can replace `Int → Rat` |
| Quantifies over what a rule does to all configurations | 8 | `rule_injective`, `family_iff`, `exchange_unique`, `constants_of_total`, `family_admissible`, `four_premises_insufficient`, `premises_needed`, `reversal_iff_half`: testing finitely many configurations may suffice, by linearity |
| Algebra stated over ℝ | 3 | `wave_relation_exact`, `laplace_exact`, `stepR_cast`: a rational or general algebraic version may hold |
| Analysis | 10 | the continuum is the subject; kept as they are |

A second item applies to all of RLCore: rational arithmetic whose stored proofs avoid the three axioms.

## The obstacle in 001E

A total successor that is injective and misses 0 forces an infinite domain. A theory with finite models must give up one of the three:

| Option | Gives up | Cost |
|---|---|---|
| saturating: the top element is its own successor | injectivity at the top | equations near the top change meaning |
| cyclic | 0 having no predecessor | order is lost; natural for ring positions, unsuitable for counts |
| partial successor, as a relation | totality | a relation symbol, hence an RLT kernel change |

A new axiom set is reviewed like kernel code in RLT. 001E therefore ends at a design.

## G1: when a new verifier would be warranted

All three must hold:

1. 001D or 001E yields a result that existing checkers can state only by adding a commitment the result avoids.
2. The author, or another stated position, needs that commitment removed from the checker's theory, beyond having it reported.
3. The new theory's soundness argument is written, and its own assumptions are declared.

Otherwise the outcome is the 001C report attached to existing checkers. A new verifier brings its own trusted code, and its soundness argument may use infinite structures, as RLT's does today.

## Claims to hold back until shown

- "Infinity-free verification", for any current tool.
- "001A supports the author's thesis" or "001A refutes it".
- "Dependency found" as a synonym for "dependency required".

## Questions for David Swanagon

1. Is the objection to infinite objects in the *theory*, to unbounded *statements* ("for every k"), or to infinity as a *necessity* for these equations?
2. Would a proof in PRA, unbounded in k yet free of completed infinite sets, meet the standard?
3. Is a rational number a finite pair of counts, or is ℚ as a whole part of what is withdrawn?
4. Are the finite results over enumerated sites and values (`six_enumerated`) the kind of statement intended?

## Sources

- Carneiro, *The Type Theory of Lean* (2019): consistency relative to ZFC with n inaccessible cardinals for every n
- Bresolin and Mamino, [*Reflections on Trusting Lean*](https://arxiv.org/pdf/2610.30433): Lean and that set theory prove the same second-order arithmetic
- Schirn and Niebergall, [*Finitism = PRA? On a thesis of W. W. Tait*](https://rml.tcs.uj.edu.pl/rml-39/schirn.pdf): the debate over that identification

Read as abstracts and excerpts; full texts are to be read before 001F.

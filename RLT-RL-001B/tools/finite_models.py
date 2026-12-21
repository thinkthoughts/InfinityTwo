"""E-9: smallest models (up to 3 elements) of RLT's registered axioms and of the subsets its library proofs use.

    python3 -I finite_models.py RLT_ROOT RLT_BINARY > out.json

A model of at most 3 elements is exhibited by exhaustive search. That Q1 and Q2 exclude every finite model is a theorem
(Witness.q1_q2_force, then the pigeonhole principle), not a conclusion from this search."""
import itertools, json, re, subprocess, sys
from collections import Counter, defaultdict
from pathlib import Path
Q = ["q1_succ_inj", "q2_zero_ne_succ", "q3_zero_or_succ", "add_zero", "add_succ", "mul_zero", "mul_succ"]


def smallest(ax, top=3):
    for n in range(1, top + 1):
        D = range(n)
        for z in D:
            for S in itertools.product(D, repeat=n):
                if "q1_succ_inj" in ax and len(set(S)) < n: continue
                if "q2_zero_ne_succ" in ax and z in S: continue
                if "q3_zero_or_succ" in ax and any(x != z and x not in S for x in D): continue
                for A in itertools.product(D, repeat=n * n):
                    if "add_zero" in ax and any(A[x * n + z] != x for x in D): continue
                    if "add_succ" in ax and any(A[x * n + S[y]] != S[A[x * n + y]] for x in D for y in D): continue
                    if not {"mul_zero", "mul_succ"} & set(ax): return dict(size=n, zero=z, S=S, add=A)
                    for M in itertools.product(D, repeat=n * n):
                        if "mul_zero" in ax and any(M[x * n + z] != z for x in D): continue
                        if "mul_succ" in ax and any(M[x * n + S[y]] != A[M[x * n + y] * n + x] for x in D for y in D): continue
                        return dict(size=n, zero=z, S=S, add=A, mul=M)
    return None


def main():
    root, exe = Path(sys.argv[1]), sys.argv[2]; used = defaultdict(list); skipped = []
    for y in sorted((root / "lib").rglob("*.yaml")):
        t = y.read_text(); p = re.search(r"proof: \{path: ([^,]+),", t).group(1); i = re.search(r"^id: (\S+)", t, re.M).group(1)
        r = subprocess.run([exe, "check", p], cwd=root, capture_output=True, text=True)
        if r.returncode: skipped.append(i); continue
        got = {a for a in Q if re.search(rf"\b{a}\b", r.stdout[r.stdout.lower().index("axioms used"):])}; used[tuple(a for a in Q if a in got)].append(i)
    sets = {"PEANO-ADD": Q[3:5], "PEANO-ARITH": Q[3:], "ROBINSON-Q": Q, "ROBINSON-Q less Q1": Q[1:], "ROBINSON-Q less Q2": Q[:1] + Q[2:]}
    out = dict(format="rlt-rl-001b/finite-models/1", axiom_sets={k: dict(axioms=v, smallest_model_up_to_3=smallest(v)) for k, v in sets.items()},
               library=dict(accepted=sum(map(len, used.values())), not_accepted_here=skipped, by_axioms_used=[dict(axioms=k, theorems=len(v), forces_infinite_domain=set(Q[:2]) <= set(k), smallest_model_up_to_3=smallest(k), ids=v) for k, v in sorted(used.items(), key=lambda x: -len(x[1]))]))
    json.dump(out, sys.stdout, indent=1); print()


if __name__ == "__main__": main()

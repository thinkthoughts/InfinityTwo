"""Write the 001E RLT conditional proofs: Γ = FIN-SAT(t) (Amendment 001) as declared assumptions, under PEANO-ARITH."""
import sys
from pathlib import Path
OUT = Path(sys.argv[1])


def gamma(t, q1=False):
    g = [(f"n{i}_{j}", f"¬({i} = {j})") for i in range(t + 1) for j in range(i + 1, t + 1)]
    g.append(("f1", "∀x. " + "(" * (t - 1) + "x = 0" + "".join(f" ∨ x = {k})" if k < t else f" ∨ x = {k}" for k in range(1, t + 1)).rstrip(")") + ")" * (t - 1)))
    g.append(("f2", f"{t + 1} = {t}"))
    g.append(("f3", f"∀x. ∀y. (x + 1 = y + 1 → (x = y ∨ x + 1 = {t}))"))
    g.append(("q2", "∀x. ¬(0 = x + 1)"))
    if q1: g.append(("q1", "∀x. ∀y. (x + 1 = y + 1 → x = y)"))
    return g


def f1(t):
    s = f"x = {t}"
    for k in range(t - 1, -1, -1): s = f"(x = {k} ∨ {s})" if k else f"x = 0 ∨ {s}"
    return "∀x. (" + s + ")"


def add_steps(a, b, tag):
    """a + b = a+b in N, by add_zero and add_succ; returns steps and the label of (= (+ a b) a+b)."""
    st = [f"({tag}z (= (+ {a} 0) {a}) (inst add_zero (x {a})))"]; last = f"{tag}z"
    for k in range(1, b + 1):
        st += [f"({tag}s{k} (= (+ {a} {k}) (S (+ {a} {k - 1}))) (inst add_succ (x {a}) (y {k - 1})))",
               f"({tag}c{k} (= (S (+ {a} {k - 1})) {a + k}) (cong S {last}))",
               f"({tag}e{k} (= (+ {a} {k}) {a + k}) (trans {tag}s{k} {tag}c{k}))"]; last = f"{tag}e{k}"
    return st, last


def proof(pid, goal, t, steps, q1=False):
    g = [x for x in gamma(t, q1) if x[0] != "f1"] + [("f1", f1(t))]
    assume = "\n".join(f'  (assume {n} "{s}")' for n, s in g)
    return f'; RLT-RL-001E: {pid}, under Γ = FIN-SAT({t}){" plus Q1" if q1 else ""}.\n(rlt-proof\n  (id RL001E.{pid})\n  (convention NAT-DEF)\n  (goal "{goal}")\n{assume}\n  (mode conditional)\n  (axioms PEANO-ARITH)\n  (steps\n    ' + "\n    ".join(steps) + "))\n"


OUT.mkdir(parents=True, exist_ok=True); files = {}
s, l = add_steps(4, 1, "a"); files["ET5_top_plus_one"] = proof("ET5", "4 + 1 = 4", 4, s + ["(h (= 5 4) (hyp f2))", f"(g (= (+ 4 1) 4) (trans {l} h))"])
files["ET4_fixed_point"] = proof("ET4", "∃x. x + 1 = x", 4, s + ["(h (= 5 4) (hyp f2))", f"(g (= (+ 4 1) 4) (trans {l} h))", "(w (exists x (= (+ x 1) x)) (exists-intro 4 g))"])
s, l = add_steps(2, 3, "a"); files["EC1_within_bound"] = proof("EC1", "2 + 3 = 5", 8, s)
files["EC2_overflow"] = proof("EC2", "2 + 3 = 4", 4, s + ["(h (= 5 4) (hyp f2))", f"(g (= (+ 2 3) 4) (trans {l} h))"])
s, l = add_steps(4, 1, "a"); files["EC7_with_Q1"] = proof("EC7", "4 + 1 = 4", 4, s + ["(h (= 5 4) (hyp f2))", f"(g (= (+ 4 1) 4) (trans {l} h))"], q1=True)
for k, v in files.items(): (OUT / f"{k}.rlt").write_text(v)
print(len(files))

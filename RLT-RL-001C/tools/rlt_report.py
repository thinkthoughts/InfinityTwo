"""Foundational commitment report for RLT proofs (RLT-RL-001C). It judges no proof and changes nothing in RLT.

    python3 rlt_report.py RLT_ROOT RLT_BINARY [FILE.rlt ...] > out.json      (no FILE: every library entry)

Necessity is relative to ROBINSON-Q less one axiom, by finite countermodel; every such structure satisfies the remaining axioms."""
import itertools, json, re, subprocess, sys
from collections import Counter
from pathlib import Path
import numpy as np
Q1, Q2 = "q1_succ_inj", "q2_zero_ne_succ"; LIMIT = 6 * 10**7


def parse(s):
    t = re.findall(r"[()]|[^\s()]+", s)
    def go(i):
        if t[i] != "(": return t[i], i + 1
        out = []; i += 1
        while t[i] != ")": e, i = go(i); out.append(e)
        return out, i + 1
    e, i = go(0); assert i == len(t), t[i:]; return e


class Structure:
    """n elements with 0, S and tables for + and ×."""
    def __init__(self, name, n, S, add, mul): self.name, self.n, self.S, self.add, self.mul = name, n, np.array(S), np.array(add).reshape(n, n), np.array(mul).reshape(n, n)
    def obeys(self):
        D = range(self.n); S, A, M = self.S, self.add, self.mul
        return {Q1: len(set(S.tolist())) == self.n, Q2: 0 not in S, "q3_zero_or_succ": all(x == 0 or x in S for x in D), "add_zero": all(A[x, 0] == x for x in D),
                "add_succ": all(A[x, S[y]] == S[A[x, y]] for x in D for y in D), "mul_zero": all(M[x, 0] == 0 for x in D), "mul_succ": all(M[x, S[y]] == A[M[x, y], x] for x in D for y in D)}
    def term(self, e, depth):
        if isinstance(e, str): return self.var(int(e[1:]), depth)
        f, a = e[0].split("/")[0], [self.term(x, depth) for x in e[1:]]
        return np.zeros((1,) * depth, dtype=int) if f == "0" else self.S[a[0]] if f == "S" else (self.add if f == "+" else self.mul)[a[0], a[1]]
    def var(self, i, depth): s = [1] * depth; s[depth - 1 - i] = self.n; return np.arange(self.n).reshape(s)
    def holds(self, e, depth=0):
        if e == "false": return np.zeros((1,) * depth, dtype=bool)
        k = e[0]
        if k == "=": return self.term(e[1], depth) == self.term(e[2], depth)
        if k in ("forall", "exists"):
            b = self.holds(e[1], depth + 1); return b.all(axis=-1) if k == "forall" else b.any(axis=-1)
        a, b = self.holds(e[1], depth), self.holds(e[2], depth)
        return a & b if k == "and" else a | b if k == "or" else ~a | b
    def true(self, e): return bool(self.holds(e).reshape(-1)[0])


def saturating(t): n = t + 1; return Structure(f"saturating 0..{t}", n, [min(x + 1, t) for x in range(n)], [min(x + y, t) for x in range(n) for y in range(n)], [min(x * y, t) for x in range(n) for y in range(n)])
def modulo(n): return Structure(f"integers modulo {n}", n, [(x + 1) % n for x in range(n)], [(x + y) % n for x in range(n) for y in range(n)], [x * y % n for x in range(n) for y in range(n)])


def depth(e): return 0 if isinstance(e, str) else (e[0] in ("forall", "exists")) + max((depth(x) for x in e[1:]), default=0)
def numeral(e):
    """Largest numeral S^n(0) in an expression."""
    if isinstance(e, str): return 0
    n, x = 0, e
    while isinstance(x, list) and x[0] == "S/1": n += 1; x = x[1]
    return n if x == ["0/0"] else max((numeral(y) for y in e[1:]), default=0)
def norm(e):
    """t + S^n(0) read as S^n(t): valid under the addition axioms, which every registered set has."""
    if isinstance(e, str): return e
    e = [e[0]] + [norm(x) for x in e[1:]]
    if e[0] == "+/2":
        a, b = e[1:]; n = 0
        while isinstance(b, list) and b[0] == "S/1": n += 1; b = b[1]
        if b == ["0/0"]:
            for _ in range(n): a = ["S/1", a]
            return a
    return e
Z = ["0/0"]; s = lambda x: ["S/1", x]
INJ = [["forall", ["forall", ["imp", ["=", s(a), s(b)], ["=", a, b]]]] for a, b in (("#1", "#0"), ("#0", "#1"))]
MISS = [["forall", ["imp", ["=", *p], "false"]] for p in ((Z, s("#0")), (s("#0"), Z))]


def entry(root, exe, path, ident=None):
    r = subprocess.run([exe, "deps", path, "--format", "json"], cwd=root, capture_output=True, text=True)
    try: d = json.loads(r.stdout)["root"]
    except (json.JSONDecodeError, KeyError): return dict(id=ident, path=path, status="INCOMPLETE", reason=(r.stdout + r.stderr)[-200:])
    if d["verdict"] != "ACCEPT": return dict(id=ident, path=path, status="INCOMPLETE", reason=f"verdict {d['verdict']}")
    fp = d["fingerprint_text"]; goal = parse(re.search(r"^goal (.*)$", fp, re.M).group(1))
    gamma = [parse(x) for x in re.findall(r"^assumption (.*)$", fp, re.M)]
    if len(gamma) != len(d["assumption_pairs"]): return dict(id=ident, path=path, status="INCOMPLETE", reason="assumptions unread")
    used = [a.strip() for a in d["axioms_used"].split(",") if a.strip() and "none" not in a]
    inj = Q1 in used or any(norm(g) in INJ for g in gamma); miss = Q2 in used or any(norm(g) in MISS for g in gamma)
    m, k = numeral(goal), depth(goal); out = dict(id=ident or d["proof_id"], path=path, status="REPORTED", granted=d["axiom_set"], used=used, assumptions=len(gamma), commitment="infinite models only" if inj and miss else None)
    ok = lambda M: all(M.true(g) for g in gamma)
    if not (inj and miss):
        one = modulo(1); cand = [one] + [saturating(t) for t in range(1, 4)] + [modulo(n) for n in range(2, 4)]
        mod = next((M for M in cand if all(M.obeys()[a] for a in used) and ok(M)), None)
        out["commitment"] = f"finite model: {mod.name}" if mod else "no small model found"
        if mod and mod.n == 1: out["note"] = "every equation holds in the one-element model, so acceptance here separates no two numbers"
    size = lambda n: n ** max(k, 1) <= LIMIT
    if d["axiom_set"] == "ROBINSON-Q":
        need = {}; skipped = False
        for a, fam, rng in ((Q1, saturating, range(1, m + 3)), (Q2, modulo, range(1, m + 3))):
            hit = None
            for n in rng:
                if not size(n + 1): skipped = True; break
                M = fam(n)
                if ok(M) and not M.true(goal): hit = M.name; break
            need[a] = dict(status="NECESSARY", relative_to=f"ROBINSON-Q less {a}", countermodel=hit) if hit else dict(status="UNDETERMINED", tried_up_to=n)
        out["demonstrated"] = need; fin = None
        for t in sorted({m + 1, m + 2, 2 * m + 2, 1, 2, 3}, key=lambda t: (t < m + 1, t)):
            if size(t + 1) and saturating(t).true(goal): fin = f"saturating 0..{t}"; break
        out["goal_holds_in"] = fin or "UNDETERMINED"
    return out


def main():
    root, exe, files = Path(sys.argv[1]), sys.argv[2], sys.argv[3:]
    for t in range(1, 9): assert [a for a, v in saturating(t).obeys().items() if not v] == [Q1]
    for n in range(2, 9): assert [a for a, v in modulo(n).obeys().items() if not v] == [Q2]
    if files: rows = [entry(root, exe, f) for f in files]
    else:
        rows = []
        for y in sorted((root / "lib").rglob("*.yaml")):
            t = y.read_text(); rows.append(entry(root, exe, re.search(r"proof: \{path: ([^,]+),", t).group(1), re.search(r"^id: (\S+)", t, re.M).group(1)))
    json.dump(dict(format="rlt-rl-001c/rlt-report/1", entries=rows), sys.stdout, indent=1); print()


if __name__ == "__main__": main()

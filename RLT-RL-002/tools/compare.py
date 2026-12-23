"""002B comparison methods, charged in unit cost and bit cost.
  product rule (disjoint clauses only), reduced ordered BDD (any CNF), and enumeration output."""
import sys


class BDD:
    """Reduced ordered BDD with a unique table and a memoised conjunction. Unit cost: one per apply call and one per unique-table
    lookup. Counting: one addition and one doubling per node; bit cost is the bit length of the operands."""
    def __init__(s, order):
        s.pos = {v: i for i, v in enumerate(order)}; s.n = len(order); s.T = {}; s.node = [None, None]; s.ops = 0
    def mk(s, i, lo, hi):
        s.ops += 1
        if lo == hi: return lo
        k = (i, lo, hi)
        if k not in s.T: s.T[k] = len(s.node); s.node.append(k)
        return s.T[k]
    def var(s, u): return s.n if u < 2 else s.node[u][0]
    def AND(s, a, b, memo):
        s.ops += 1
        if a == 0 or b == 0: return 0
        if a == 1: return b
        if b == 1: return a
        k = (a, b) if a < b else (b, a)
        if k in memo: return memo[k]
        ia, ib = s.var(a), s.var(b); i = min(ia, ib)
        al, ah = (s.node[a][1], s.node[a][2]) if ia == i else (a, a)
        bl, bh = (s.node[b][1], s.node[b][2]) if ib == i else (b, b)
        r = s.mk(i, s.AND(al, bl, memo), s.AND(ah, bh, memo)); memo[k] = r; return r
    def clause(s, cl):
        lits = sorted(cl, key=lambda x: s.pos[x[0] - 1], reverse=True); u = 0
        for v, p in lits:
            i = s.pos[v - 1]; u = s.mk(i, u, 1) if p > 0 else s.mk(i, 1, u)
        return u
    def build(s, cls):
        f = 1
        for cl in cls: f = s.AND(f, s.clause(cl), {})
        return f
    def size(s, f):
        seen, st = set(), [f]
        while st:
            u = st.pop()
            if u > 1 and u not in seen: seen.add(u); st += [s.node[u][1], s.node[u][2]]
        return len(seen) + 2
    def count(s, f):
        """Models over all n variables. Returns (count, unit_ops, bit_ops)."""
        memo = {0: 0, 1: 1}; ops = [0, 0]
        def go(u):
            if u in memo: return memo[u]
            i, lo, hi = s.node[u]; c = 0
            for ch in (lo, hi):
                x = go(ch) << (s.var(ch) - i - 1); ops[0] += 2; ops[1] += 2 * max(1, x.bit_length()); c += x
            memo[u] = c; return c
        c = go(f) << s.var(f) if f > 1 else (1 << s.n if f == 1 else 0); ops[0] += 1; ops[1] += max(1, c.bit_length())
        return c, ops[0], ops[1]


def product_rule(cls):
    """Disjoint clauses only: count = product of (2^k - 1) times 2^(free variables). m - 1 multiplications."""
    c, unit, bits = 1, 0, 0
    for cl in cls:
        f = (1 << len(cl)) - 1; bits += max(1, c.bit_length()) * max(1, f.bit_length()); c *= f; unit += 1
    return c, unit, bits


def decide_by_witness(n, cls):
    """All-true assignment for positive clauses: n writes and one read per literal."""
    a = (1 << n) - 1; unit = n; ok = True
    for cl in cls:
        unit += len(cl); ok &= any(((a >> (v - 1)) & 1) == (p > 0) for v, p in cl)
    return ok, unit

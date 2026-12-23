"""Post-registration exploration, labelled as such in the report. Two constructions written here, independent of the archive:
E-1  a cube descent that splits only on variables of a clause not yet satisfied in the region;
A-8  a resolution refutation of the archive's Tseitin family by variable elimination, checked step by step."""
import itertools, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent)); import cost


def sat_cl(cl, f, v): return any((f >> (x - 1)) & 1 and ((v >> (x - 1)) & 1) == (p > 0) for x, p in cl)
def falsified(cl, f, v): return all((f >> (x - 1)) & 1 and ((v >> (x - 1)) & 1) != (p > 0) for x, p in cl)


def relevant_descent(n, cls):
    """Regions: cubes on which every clause holds, from splitting only on a free variable of the first unsatisfied clause."""
    out, nodes = [], [0]
    def go(f, v):
        nodes[0] += 1
        if any(falsified(cl, f, v) for cl in cls): return
        open_ = [cl for cl in cls if not sat_cl(cl, f, v)]
        if not open_: out.append((f, v)); return
        x = next(x for x, _ in open_[0] if not (f >> (x - 1)) & 1); b = 1 << (x - 1)
        go(f | b, v | b); go(f | b, v)
    go(0, 0); return out, nodes[0]


def check_cover(n, cls, regions):
    pts = sorted(a for f, v in regions for a in range(1 << n) if (a & f) == v)
    return pts == [a for a in range(1 << n) if all(any(((a >> (x - 1)) & 1) == (p > 0) for x, p in cl) for cl in cls)]


def resolve(c1, c2, x):
    if (x in c1 and -x in c2): r = (c1 - {x}) | (c2 - {-x})
    elif (-x in c1 and x in c2): r = (c1 - {-x}) | (c2 - {x})
    else: return None
    return None if any(-l in r for l in r) else frozenset(r)


def dp_refute(n, cls, order):
    """Davis-Putnam elimination; returns the derivation as (clause, parent1, parent2, pivot) and the empty-clause flag."""
    S = {frozenset(x * p for x, p in cl) for cl in cls}; proof = []; peak = len(S)
    for x in order:
        pos = [c for c in S if x in c]; neg = [c for c in S if -x in c]; S = {c for c in S if x not in c and -x not in c}
        for a in pos:
            for b in neg:
                r = resolve(a, b, x)
                if r is not None:
                    proof.append((r, a, b, x)); S.add(r)
                    if not r: return proof, True, peak
        peak = max(peak, len(S))
    return proof, False, peak


def check_refutation(cls, proof):
    """Independent check: every derived clause is the resolvent of two earlier clauses (input or derived) on its pivot."""
    known = {frozenset(x * p for x, p in cl) for cl in cls}
    for r, a, b, x in proof:
        if a not in known or b not in known or resolve(a, b, x) != r: return False
        known.add(r)
    return frozenset() in known


def ladder_order(V, E, kind):
    """Eliminate edges rung by rung along the cycle, so each step touches a bounded set of edges."""
    def key(e):
        a, b = e
        if kind == "mobius": return min(a % (V // 2), b % (V // 2)), max(a, b)
        return min(a % (V // 2), b % (V // 2)), max(a, b)
    return [E.index(e) + 1 for e in sorted(E, key=key)]


def main():
    out = dict(E1=[], A8=[])
    for fam in ("disjoint", "signed:0", "chain"):
        for m in range(1, 7):
            n, cls = cost.family(fam, m); reg, nodes = relevant_descent(n, cls)
            out["E1"].append(dict(family=fam, m=m, regions=len(reg), nodes=nodes, exact_cover=check_cover(n, cls, reg) if n <= 18 else None, three_pow_m=3 ** m))
    for kind in ("mobius", "prism"):
        for V in range(6, 41, 2):
            E = cost.graph(kind, V, 0); n, cls = cost.tseitin(E, V); pf, ok, peak = dp_refute(n, cls, ladder_order(V, E, kind))
            out["A8"].append(dict(graph=kind, V=V, n=n, clauses=len(cls), refuted=ok, resolution_steps=len(pf), peak_clauses=peak, checked=check_refutation(cls, pf) if ok else None,
                                  expansion=cost.edge_expansion(V, E) if V <= 20 else None))
    json.dump(out, sys.stdout, indent=1); print()


if __name__ == "__main__": main()

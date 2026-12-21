"""Supplement, Appendix C - the wave equation from the boundary.
The boundary asserts M contents at fixed positions on a ring, their counts at stage 0 and at stage 1, at resolution Q,
with transfer across one adjacency per stage. The answer at any stage is read from the boundary in one pass (wave_core):
the part of the data on which the two directions of transfer coincide is read directly (corr. the band edges of P1 Thm 47.1),
and the rest is carried by unique counts in each direction of transfer. Ground truth is the finite answer; the continuum
and the grid schemes are measured against it. Standard library only; every verdict is decided in exact arithmetic
except the comparisons with the floating-point schemes, which are reported with their precision."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import ast, math, os, random, sys
from fractions import Fraction as F
import wave_core as W
import classical as Cl

MAP = [('C.1', 'stages 0 and 1', 'the reading returns the asserted configurations exactly, odd and even M, arbitrary counts'),
       ('C.2', 'independent route', 'leapfrog at Courant 1, stepped in exact arithmetic in this file, equals the one-pass reading at every stage'),
       ('C.3', 'the relation', 'u(k+1) + u(k-1) = u_{i+1}(k) + u_{i-1}(k) at every content and stage: a consequence of the reading'),
       ('C.4', "d'Alembert", 'counts built from two families: the reading returns f_{i-k} + g_{i+k} exactly'),
       ('C.5', 'no free constant', 'stages 0 and 1 fix the counts in each direction up to exactly the configurations with chi_{i-1} = chi_{i+1}; '
                                  'with those read directly, R and L are unique and reproduce the data'),
       ('C.6', 'band edges', 'the chain means follow m0 + k(m1 - m0) and (-1)^k (c0 - k(c0 + c1)) (corr. P1 Thm 47.1, a = 1 and a = -1); '
                             'the rest repeats with period M in the stage'),
       ('C.7', 'capacity', 'every count at every stage lies within the bound fixed by the asserted counts; with no rate at an edge, '
                           'within the bound at stage 0'),
       ('C.8', 'substrate speed', 'transfer of one adjacency per stage stands within sqrt(2s) (corr. P1 Thm 47.2), decided exactly with the brackets of P1 Thm 25.3'),
       ('C.9', 'cost', 'the split costs 17M + 4 operations (odd M: + 1 + floor(M/2)); each reading 7M + 7; less than every scheme at every row'),
       ('C.10', 'the continuum', "d'Alembert's continuum departs from the finite answer by at most one count, at every stage"),
       ('C.11', 'grid schemes', 'leapfrog and central+RK4 at Courant 0.5 depart from the finite answer and the departure grows with t'),
       ('C.12', 'independence', 'classical.py imports no Relational Lysis module'),
       ('C.13', 'faults', 'each injected fault fails its check')]

out = []
def chk(name, ok, detail=''): out.append((name, bool(ok), detail))

def leapfrog_exact(V, V1, K):
    """Independent route: the configuration stepped stage by stage, u(k+1) = u_{i+1}(k) + u_{i-1}(k) - u(k-1)."""
    M = len(V); up, u = list(V), list(V1); seq = [list(V), list(V1)]
    for _ in range(2, K + 1):
        up, u = u, [u[(i + 1) % M] + u[(i - 1) % M] - up[i] for i in range(M)]; seq.append(u)
    return seq

def forward(R, L):
    """Stages 0 and 1 of counts transferred one adjacency per stage in each direction."""
    M = len(R); return [R[i] + L[i] for i in range(M)], [R[(i - 1) % M] + L[(i + 1) % M] for i in range(M)]

def means(V):
    """Chain means, written independently of wave_core: (even, odd); for odd M the ring is one chain."""
    M = len(V)
    if M % 2: return F(sum(V), M), F(sum(V), M)
    return F(sum(V[0::2]), M // 2), F(sum(V[1::2]), M // 2)

def rank(rows):
    A = [list(r) for r in rows]; r = 0
    for c in range(len(A[0])):
        p = next((i for i in range(r, len(A)) if A[i][c] != 0), None)
        if p is None: continue
        A[r], A[p] = A[p], A[r]
        for i in range(len(A)):
            if i != r and A[i][c] != 0:
                f = A[i][c] / A[r][c]; A[i] = [a - f * b for a, b in zip(A[i], A[r])]
        r += 1
    return r

def certify_classical(path):
    tree = ast.parse(open(path).read())
    mods = {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names} | {n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
    return mods <= {'math'}

def mutant(old, new):
    """wave_core with one source replacement (must match exactly once), loaded as a separate namespace."""
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'wave_core.py')).read()
    if src.count(old) != 1: return None                                      # the anchor is gone: no fault was injected
    ns = {}; exec(compile(src.replace(old, new), 'wave_core_mutant', 'exec'), ns); return ns

def main():
    rng = random.Random(20261218)
    # ---------- C.1 - C.3, C.5 - C.7: arbitrary asserted counts, odd and even M ----------
    n_rings = 0; f1 = f2 = f3 = f5 = f6a = f6b = f7 = 0; n_law = 0; parities = set()
    for _ in range(200):
        M = rng.randint(3, 48); parities.add(M % 2)
        V = [F(rng.randint(-60, 60)) for _ in range(M)]; V1 = [F(rng.randint(-60, 60)) for _ in range(M)]
        sp = W.wave_split(V, V1); R, L, edge, _ = sp; K = rng.randint(M + 3, 4 * M)
        reads = [W.wave_read(sp, k)[0] for k in range(K + 1)]
        f1 += (reads[0] != V or reads[1] != V1)
        f2 += (reads != leapfrog_exact(V, V1, K))
        for k in range(1, K):
            for i in range(M):
                n_law += 1
                f3 += (reads[k + 1][i] + reads[k - 1][i] != reads[k][(i + 1) % M] + reads[k][(i - 1) % M])
        # C.5: R and L reproduce the data less its chain means, and carry no chain mean themselves
        a0, b0 = means(V); a1, b1 = means(V1); Vz, V1z = forward(R, L)
        f5 += not (Vz == [V[i] - (a0 if i % 2 == 0 else b0) for i in range(M)] and V1z == [V1[i] - (a1 if i % 2 == 0 else b1) for i in range(M)]
                   and means(R) == (0, 0) and means(L) == (0, 0))
        # C.6: band edges, from the data alone (independent of wave_core)
        m0, m1, c0, c1 = (a0 + b0) / 2, (a1 + b1) / 2, (a0 - b0) / 2, (a1 - b1) / 2
        for k in range(K + 1):
            a, b = means(reads[k])
            f6a += ((a + b) / 2 != m0 + k * (m1 - m0)) or (M % 2 == 0 and (a - b) / 2 != (-1) ** k * (c0 - k * (c0 + c1)))
        rest = [[reads[k][i] - means(reads[k])[i % 2] for i in range(M)] for k in range(K + 1)]
        f6b += any(rest[k] != rest[k + M] for k in range(K + 1 - M))
        # C.7: capacity
        f7 += any(max(abs(x) for x in reads[k]) > W.wave_capacity(sp, k) for k in range(K + 1))
        n_rings += 1
    chk('C.1 the reading returns the asserted stages 0 and 1 exactly', f1 == 0 and parities == {0, 1}, f'{n_rings} rings, M = 3..48, odd and even')
    chk('C.2 leapfrog at Courant 1, stepped in exact arithmetic, equals the one-pass reading at every stage', f2 == 0, f'{n_rings} rings')
    chk('C.3 the relation u(k+1) + u(k-1) = u_{i+1}(k) + u_{i-1}(k) holds at every content and stage', f3 == 0, f'{n_law} checks')
    chk('C.5 R and L reproduce the data less its chain means exactly, and carry no chain mean', f5 == 0, f'{n_rings} rings')
    chk('C.6 the chain means follow the edge law at every stage: m0 + k(m1 - m0); (-1)^k (c0 - k(c0 + c1)) for even M', f6a == 0, f'{n_rings} rings')
    chk('C.6 the part with zero chain sums repeats with period M in the stage', f6b == 0, f'{n_rings} rings')
    chk('C.7 every count at every stage lies within the capacity bound fixed by the asserted counts', f7 == 0, f'{n_rings} rings')

    # ---------- C.5: the configurations the boundary does not fix are exactly those with no direction ----------
    f5k = 0
    for M in range(3, 25):
        rows = []
        for j in range(2 * M):
            e = [F(0)] * (2 * M); e[j] = F(1); V, V1 = forward(e[:M], e[M:]); rows.append(V + V1)
        deficit = 2 * M - rank(rows)
        coincide = M - rank([[F((j == (i - 1) % M) - (j == (i + 1) % M)) for j in range(M)] for i in range(M)])
        f5k += not (deficit == coincide == (2 if M % 2 == 0 else 1))
    chk('C.5 stages 0 and 1 leave unfixed exactly the configurations with chi_{i-1} = chi_{i+1}: dimension 2 (even M), 1 (odd M)', f5k == 0, 'M = 3..24')

    # ---------- C.4 - C.5: counts built from two families ----------
    f4 = f5f = 0; n4 = 0
    for _ in range(100):
        M = rng.randint(3, 48)
        fa = [F(rng.randint(-40, 40)) for _ in range(M)]; ga = [F(rng.randint(-40, 40)) for _ in range(M)]
        V, V1 = forward(fa, ga); sp = W.wave_split(V, V1); n4 += 1
        for k in range(0, 3 * M):
            u = W.wave_read(sp, k)[0]
            f4 += any(u[i] != fa[(i - k) % M] + ga[(i + k) % M] for i in range(M))
        R, L, _, _ = sp; (fe, fo), (ge, go) = means(fa), means(ga)
        f5f += not (R == [fa[i] - (fe if i % 2 == 0 else fo) for i in range(M)] and L == [ga[i] - (ge if i % 2 == 0 else go) for i in range(M)])
        Rk, Lk = W.wave_directions(sp, 5)
        f5f += not (Rk == [R[(i - 5) % M] for i in range(M)] and Lk == [L[(i + 5) % M] for i in range(M)])
    chk("C.4 counts built from two families: the reading returns f_{i-k} + g_{i+k} exactly at every content and stage", f4 == 0 and n4 > 0, f'{n4} rings, 3M stages each')
    chk('C.5 two families: R = f and L = g, each less its chain means, exactly; no constant is left free', f5f == 0, f'{n4} rings')

    # ---------- C.7: with no rate at an edge, every stage stays within the bound at stage 0 ----------
    f7b = 0
    for _ in range(60):
        M = rng.randint(3, 40)
        V = [F(rng.randint(-60, 60)) for _ in range(M)]; V1 = [F(rng.randint(-60, 60)) for _ in range(M)]
        (a, b), (a1, b1) = means(V), means(V1)
        V1 = [V1[i] - ((a1 - a) if M % 2 else ((a1 - b) if i % 2 == 0 else (b1 - a))) for i in range(M)]   # m1 = m0; c1 = -c0
        sp = W.wave_split(V, V1); cap0 = W.wave_capacity(sp, 0)
        f7b += any(max(abs(x) for x in W.wave_read(sp, k)[0]) > cap0 for k in range(5 * M))
    chk('C.7 with no rate at an edge, every count at every stage stays within the bound at stage 0', f7b == 0, '60 rings, 5M stages each')

    # ---------- C.8: substrate speed ----------
    lo, hi = W.brackets()
    chk('C.8 the Fibonacci brackets enclose s exactly: s_lo^2 + s_lo < 1 < s_hi^2 + s_hi', lo * lo + lo < 1 < hi * hi + hi,
        f's_lo = {lo.numerator}/{lo.denominator}, s_hi = {hi.numerator}/{hi.denominator}')
    chk('C.8 transfer of one adjacency per stage stands within the substrate speed sqrt(2s)', W.within_substrate(1, lo))
    chk('C.8 fault caught: transfer of two adjacencies per stage exceeds sqrt(2s)', W.exceeds_substrate(2, hi))
    chk('C.8 the decision is exact on both sides: 1 is not beyond sqrt(2s), and 9/8 is not within it (sqrt(2s) = 1.1118...)',
        not W.exceeds_substrate(1, hi) and not W.within_substrate(F(9, 8), lo) and W.exceeds_substrate(F(9, 8), hi))

    # ---------- C.9 - C.12: the continuum and the grid schemes, measured against the finite answer ----------
    Q = 10 ** 12
    print("Table C1 - the continuum and the grid schemes against the finite answer (ring, c = 1, Q = 1e12)")
    print(f"  {'M':>5} {'t':>8}  {'method':34s} {'departure from the finite answer':>32} {'RAM ops':>14}")
    rows = {}; cost_ok = True; cont_ok = True
    for M, targets in ((256, (3.0, 30.0, 300.0)), (1024, (3.0, 30.0))):
        a = 2 * math.pi / M; x = [(2 * i + 1) * a / 2 for i in range(M)]
        fc = [int(round(Q * Cl.f(s))) for s in x]; gc = [int(round(Q * Cl.g(s))) for s in x]
        V = [F(fc[i] + gc[i]) for i in range(M)]; V1 = [F(fc[(i - 1) % M] + gc[(i + 1) % M]) for i in range(M)]
        sp = W.wave_split(V, V1); split_ops = sp[3]
        chk(f'C.9 M={M}: the split costs 17M + 4 operations', split_ops == 17 * M + 4, f'{split_ops}')
        for tt in targets:
            k = int(round(tt / a)); t = k * a
            u_rl, read_ops = W.wave_read(sp, k); fin = [float(v / Q) for v in u_rl]
            rl_ops = split_ops + read_ops
            chk(f'C.9 M={M} t={t:.3f}: the reading costs 7M + 7', read_ops == 7 * M + 7)
            dc = max(abs(Cl.f(x[(i - k) % M]) + Cl.g(x[(i + k) % M]) - fin[i]) for i in range(M))   # the continuum at its exact feet
            cont_ok = cont_ok and dc <= 1.0 / Q * 1.0001
            res = [('Continuum (d\'Alembert)', dc, None)]
            o = Cl.Ops(); u = Cl.leapfrog([Cl.wave_exact(s, 0.0) for s in x], [Cl.wave_exact(s, a / 2) for s in x], 0.5, 2 * k - 1, o)
            res.append(('Leapfrog, Courant 0.5', max(abs(u[i] - fin[i]) for i in range(M)), o.n))
            o = Cl.Ops(); u = Cl.central_rk4([Cl.wave_exact(s, 0.0) for s in x], [Cl.wave_rate(s) for s in x], a, a / 2, 2 * k, o)
            res.append(('Central differences + RK4, Courant 0.5', max(abs(u[i] - fin[i]) for i in range(M)), o.n))
            o = Cl.Ops(); u = Cl.leapfrog([Cl.wave_exact(s, 0.0) for s in x], [Cl.wave_exact(s, a) for s in x], 1.0, k - 1, o)
            res.append(('Leapfrog, Courant 1', max(abs(u[i] - fin[i]) for i in range(M)), o.n))
            res.append(('Reading from the boundary', 0.0, rl_ops))
            for name, d, ops in res:
                print(f"  {M:5d} {t:8.3f}  {name:34s} {('exact' if name.startswith('Reading') else f'{d:.2e}'):>32} {('' if ops is None else f'{ops:,d}'):>14}")
                rows[(M, round(t, 1), name)] = (d, ops)
                if ops is not None and not name.startswith('Reading'): cost_ok = cost_ok and rl_ops < ops
            sys.stdout.flush()
    odd_ok = all(W.wave_split([F(1)] * M, [F(0)] * M)[3] == 17 * M + 4 + 1 + M // 2 for M in (3, 5, 11, 33))
    chk('C.9 odd M: the split costs 17M + 4 + 1 + floor(M/2) operations', odd_ok, 'M = 3, 5, 11, 33')
    chk('C.9 the reading costs less than every scheme at every row', cost_ok)
    chk('C.10 the continuum departs from the finite answer by at most one count at every row', cont_ok, 'one count = 1e-12')
    g_lf = rows[(256, 300.0, 'Leapfrog, Courant 0.5')][0] / rows[(256, 3.0, 'Leapfrog, Courant 0.5')][0]
    g_rk = rows[(256, 300.0, 'Central differences + RK4, Courant 0.5')][0] / rows[(256, 3.0, 'Central differences + RK4, Courant 0.5')][0]
    e_lf = rows[(1024, 3.0, 'Leapfrog, Courant 0.5')][0]; e_rk = rows[(1024, 3.0, 'Central differences + RK4, Courant 0.5')][0]
    chk('C.11 gate: at M = 1024, t = 3 each scheme stands within 1e-3 of the finite answer before any cost is compared', e_lf < 1e-3 and e_rk < 1e-3, f'leapfrog {e_lf:.1e}, central+RK4 {e_rk:.1e}')
    chk('C.11 leapfrog and central+RK4 at Courant 0.5 depart, and the departure grows from t = 3 to t = 300', g_lf > 10 and g_rk > 10, f'growth {g_lf:.0f}x and {g_rk:.0f}x')
    chk('C.12 classical.py imports no Relational Lysis module (syntax tree)', certify_classical(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'classical.py')))

    # ---------- C.13: injected faults, each a one-line change to wave_core, caught by the independent route ----------
    faults = [('the rate enters the split with the wrong sign', '- 2 * (v1[i] - v[i])', '+ 2 * (v1[i] - v[i])'),
              ('the chain means left in the counts in each direction', 'v = [V[i] - (a0 if i % 2 == 0 else b0) for i in range(M)]', 'v = list(V)'),
              ('the two halves of the single chain not tied (odd M)', 'Delta = [Delta[j] - d if j % 2 else Delta[j] for j in range(M)]', 'Delta = Delta[:M]'),
              ('both counts read from the same direction of transfer', 'out.append(R[(i - k) % M] + L[(i + k) % M]', 'out.append(R[(i - k) % M] + L[(i - k) % M]'),
              ('the half dropped from R', 'R = [(v[i] + Delta[i]) / 2 for i in range(M)]', 'R = [(v[i] + Delta[i]) for i in range(M)]'),
              ('the reading taken one stage late', 'm, c = _edge(edge, k); ops = 7', 'm, c = _edge(edge, k + 1); k = k + 1; ops = 7'),
              ('the alternating edge part read without its sign per stage', '* (1 if k % 2 == 0 else -1)', '* 1'),
              ('the rate at the uniform edge dropped', 'return m0 + k * (m1 - m0),', 'return m0,')]
    rf = random.Random(7)
    for desc, old, new in faults:
        ns = mutant(old, new); caught = False
        if ns is None: chk(f'C.13 fault caught: {desc}', False, 'not injected: anchor not found once'); continue
        for _ in range(40):
            M = rf.randint(3, 20)
            V = [F(rf.randint(-30, 30)) for _ in range(M)]; V1 = [F(rf.randint(-30, 30)) for _ in range(M)]
            K = 3 * M; ref = leapfrog_exact(V, V1, K)
            try:
                sp = ns['wave_split'](V, V1)
                if any(ns['wave_read'](sp, k)[0] != ref[k] for k in range(K + 1)): caught = True; break
            except Exception:
                caught = True; break
        chk(f'C.13 fault caught: {desc}', caught)

    # ---------- output ----------
    print('\nTable C2 - protocol mapping')
    for p, t_, m in MAP: print(f'  {p:6s} | {t_:18s} | {m}')
    n = sum(o for _, o, _ in out)
    print(f'\nTable C3 - outputs and verdicts. {"All" if n == len(out) else n} of {len(out)} checks pass.')
    for name, ok, d in sorted(out, key=lambda r: int(r[0].split()[0].split('.')[1])): print(('  [PASS] ' if ok else '  [FAIL] ') + name + (f'  ({d})' if d else ''))
    sys.exit(0 if n == len(out) else 1)

if __name__ == '__main__':
    main()

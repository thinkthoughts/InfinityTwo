"""Supplement, Appendix D - Laplace's and Poisson's equations in one dimension with held ends, from the boundary.
The boundary asserts N interior contents at fixed positions between two held contents, the held counts A and B and, for
Poisson's equation, a source count G_i at each interior content, at resolution Q. No stage is asserted. The interior is
read from the boundary in one pass (elliptic_core). Ground truth is the finite answer; the continuum and the classical
solvers are measured against it. Standard library only; every verdict is decided in exact arithmetic except the
comparisons with the floating-point solvers, which are reported with their precision."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import ast, math, os, random, sys
from fractions import Fraction as F
import elliptic_core as E
import classical as Cl

SWEEPS = 20000
MAP = [('D.1', 'the reading', 'holds the asserted ends and satisfies 2u_i = u_{i+1} + u_{i-1} + G_i at every interior content, exactly'),
       ('D.2', 'independent routes', 'Gaussian elimination in exact arithmetic (the Thomas algorithm) and the closed form per content each equal the reading'),
       ('D.3', 'no stage', 'under the step 1 relation with held ends, the reading is the same at every stage, and it is the only such configuration'),
       ('D.4', "Laplace's equation", 'with no source the steps are equal and every count lies between the held counts (corr. P1 Thms 59.1, 62.3)'),
       ('D.5', 'capacity', 'every count lies within max(|A|, |B|) + max|G| (N + 1)^2 / 8, fixed by the asserted counts'),
       ('D.6', 'cost', 'the reading costs N + 2 operations (Laplace) and 4N + 3 (Poisson); less than every solver at every row'),
       ('D.7', 'the continuum', "the continuum departs from the finite answer by at most the asserted half-counts carried to each content, 1/2 + (N + 1)^2 / 16 counts"),
       ('D.8', 'classical solvers', f'Jacobi and Gauss-Seidel at {SWEEPS:,d} sweeps depart from the finite answer, and the departure grows with N'),
       ('D.9', 'independence', 'classical.py imports no Relational Lysis module'),
       ('D.10', 'faults', 'each injected fault fails its check')]

out = []
def chk(name, ok, detail=''): out.append((name, bool(ok), detail))

def eliminate(N, A, B, G):
    """Independent route: Gaussian elimination of the tridiagonal system in exact arithmetic (the Thomas algorithm)."""
    d = [F(g) for g in G]; d[0] += A; d[-1] += B
    cp, dp = [F(0)] * N, [F(0)] * N; pc = pd = F(0)
    for i in range(N):
        m = 2 + pc; cp[i] = F(-1) / m; dp[i] = (d[i] + pd) / m; pc, pd = cp[i], dp[i]
    x = [F(0)] * N; x[-1] = dp[-1]
    for i in range(N - 2, -1, -1): x[i] = dp[i] - cp[i] * x[i + 1]
    return [F(A)] + x + [F(B)]

def closed_form(N, A, B, G):
    """Independent route: u_i = (A (N + 1 - i) + B i) / (N + 1) + sum_j K_ij G_j, K_ij = min(i, j)(N + 1 - max(i, j)) / (N + 1)."""
    return [F(A * (N + 1 - i) + B * i, N + 1) + sum(F(min(i, j) * (N + 1 - max(i, j)), N + 1) * G[j - 1] for j in range(1, N + 1))
            for i in range(N + 2)]

def staged(u0, u1, A, B, G, K):
    """The step 1 relation on the segment with held ends: u(k+1) = u_{i+1}(k) + u_{i-1}(k) + G_i - u(k-1)."""
    N = len(G); seq = [list(u0), list(u1)]
    for _ in range(2, K + 1):
        p, c = seq[-2], seq[-1]
        seq.append([F(A)] + [c[i + 1] + c[i - 1] + G[i - 1] - p[i] for i in range(1, N + 1)] + [F(B)])
    return seq

def certify_classical(path):
    tree = ast.parse(open(path).read())
    mods = {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names} | {n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
    return mods <= {'math'}

def mutant(old, new):
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'elliptic_core.py')).read()
    if src.count(old) != 1: return None                                      # the anchor is gone: no fault was injected
    ns = {}; exec(compile(src.replace(old, new), 'elliptic_core_mutant', 'exec'), ns); return ns

def main():
    rng = random.Random(20261220)
    f1 = f2a = f2b = f3a = f3b = f4 = f5 = f6 = 0; n = 0
    for _ in range(300):
        N = rng.randint(1, 60); A = rng.randint(-99, 99); B = rng.randint(-99, 99); G = [rng.randint(-60, 60) for _ in range(N)]
        u, ops = E.held_read(N, A, B, G); n += 1
        f1 += not (u[0] == A and u[-1] == B and len(u) == N + 2 and all(2 * u[i] == u[i + 1] + u[i - 1] + G[i - 1] for i in range(1, N + 1)))
        f2a += (u != eliminate(N, A, B, G))
        if N <= 40: f2b += (u != closed_form(N, A, B, G))
        seq = staged(u, u, A, B, G, 3 * N + 3)
        f3a += any(s != u for s in seq)
        j = rng.randint(1, N); w = list(u); w[j] += 1                          # one unit more at one interior content
        f3b += (staged(w, w, A, B, G, 2)[2] == w)
        f5 += any(abs(x) > E.held_capacity(N, A, B, G) for x in u)
        f6 += (ops != 4 * N + 3)
        v, ops0 = E.held_read(N, A, B)
        steps = {v[i] - v[i - 1] for i in range(1, N + 2)}
        f4 += not (len(steps) == 1 and all(min(A, B) <= x <= max(A, B) for x in v) and v == [F(A * (N + 1 - i) + B * i, N + 1) for i in range(N + 2)]
                   and v == eliminate(N, A, B, [0] * N))
        f6 += (ops0 != N + 2)
    chk('D.1 the reading holds the asserted ends and satisfies 2u_i = u_{i+1} + u_{i-1} + G_i at every interior content', f1 == 0 and n > 0, f'{n} assertions, N = 1..60')
    chk('D.2 Gaussian elimination in exact arithmetic (the Thomas algorithm) equals the reading', f2a == 0, f'{n} assertions')
    chk('D.2 the closed form A(N+1-i)/(N+1) + Bi/(N+1) + sum_j K_ij G_j equals the reading', f2b == 0, 'assertions with N <= 40')
    chk('D.3 under the step 1 relation with held ends, the reading is the same at every stage', f3a == 0, f'{n} assertions, 3N + 3 stages each')
    chk('D.3 it is the only such configuration: one unit more at any interior content changes stage 2', f3b == 0, f'{n} assertions')
    chk("D.4 Laplace's equation: equal steps, every count between the held counts, equal to (A(N+1-i) + Bi)/(N+1)", f4 == 0, f'{n} assertions')
    chk('D.5 every count lies within the capacity bound fixed by the asserted counts', f5 == 0, f'{n} assertions')
    chk('D.6 the reading costs 4N + 3 operations (Poisson) and N + 2 (Laplace)', f6 == 0, f'{n} assertions')

    # ---------- D.6 - D.9: the continuum and the classical solvers, measured against the finite answer ----------
    Q = 10 ** 12
    print(f"Table D1 - Poisson's equation -u'' = f on [0, pi], held ends 0.3 and -0.7: the continuum and the classical solvers against the finite answer (Q = 1e12)")
    print(f"  {'N':>5}  {'method':36s} {'departure from the finite answer':>32} {'RAM ops':>14}")
    rows = {}; cost_ok = True; cont_ok = True; lap_ok = True
    for N in (31, 127, 511):
        h = Cl.ELL / (N + 1); x = [i * h for i in range(N + 2)]
        A = int(round(Q * Cl.ALPHA)); B = int(round(Q * Cl.BETA)); G = [int(round(Q * Cl.held_source(x[i], h))) for i in range(1, N + 1)]
        u, rl_ops = E.held_read(N, A, B, G); fin = [float(v / Q) for v in u]
        bound = (0.5 + (N + 1) ** 2 / 16) / Q
        dc = max(abs(Cl.poisson_exact(x[i]) - fin[i]) for i in range(N + 2)); cont_ok = cont_ok and dc <= bound * 1.0001
        res = [(f'Continuum (Green\'s function)', dc, None)]
        Gf = [g / Q for g in G]; Af, Bf = A / Q, B / Q
        o = Cl.Ops(); w = Cl.jacobi(Gf, Af, Bf, SWEEPS, o); res.append((f'Jacobi, {SWEEPS:,d} sweeps', max(abs(w[i] - fin[i]) for i in range(N + 2)), o.n))
        o = Cl.Ops(); w = Cl.gauss_seidel(Gf, Af, Bf, SWEEPS, o); res.append((f'Gauss-Seidel, {SWEEPS:,d} sweeps', max(abs(w[i] - fin[i]) for i in range(N + 2)), o.n))
        o = Cl.Ops(); w, s = Cl.sor(Gf, Af, Bf, 1e-14, 100 * N, o); res.append((f'SOR, optimal factor ({s} sweeps)', max(abs(w[i] - fin[i]) for i in range(N + 2)), o.n))
        o = Cl.Ops(); w = Cl.thomas(Gf, Af, Bf, o); res.append(('Thomas (tridiagonal, direct)', max(abs(w[i] - fin[i]) for i in range(N + 2)), o.n))
        res.append(('Reading from the boundary', 0.0, rl_ops))
        for name, d, ops in res:
            print(f"  {N:5d}  {name:36s} {('exact' if name.startswith('Reading') else f'{d:.2e}'):>32} {('' if ops is None else f'{ops:,d}'):>14}")
            rows[(N, name.split(',')[0].split(' (')[0])] = (d, ops)
            if ops is not None and not name.startswith('Reading'): cost_ok = cost_ok and rl_ops < ops
        o = Cl.Ops(); Cl.thomas([0.0] * N, Af, Bf, o); lap_ok = lap_ok and E.held_read(N, A, B)[1] < o.n
        sys.stdout.flush()
    chk('D.6 the reading costs less than every solver at every row, for Poisson and for Laplace', cost_ok and lap_ok)
    chk('D.7 the continuum departs from the finite answer by at most 1/2 + (N + 1)^2 / 16 counts at every row', cont_ok, 'the asserted half-counts carried to each content')
    gate = all(rows[(31, m)][0] < 1e-9 for m in ('Jacobi', 'Gauss-Seidel', 'SOR', 'Thomas'))
    chk('D.8 gate: at N = 31 each solver stands within 1e-9 of the finite answer before any cost is compared', gate,
        ', '.join(f"{m} {rows[(31, m)][0]:.1e}" for m in ('Jacobi', 'Gauss-Seidel', 'SOR', 'Thomas')))
    gj = rows[(511, 'Jacobi')][0] / max(rows[(31, 'Jacobi')][0], 1e-300); gg = rows[(511, 'Gauss-Seidel')][0] / max(rows[(31, 'Gauss-Seidel')][0], 1e-300)
    chk(f'D.8 Jacobi and Gauss-Seidel at {SWEEPS:,d} sweeps depart, and the departure grows from N = 31 to N = 511',
        rows[(511, 'Jacobi')][0] > 1e-3 and rows[(511, 'Gauss-Seidel')][0] > 1e-3 and gj > 1e3 and gg > 1e3,
        f"at N = 511: {rows[(511, 'Jacobi')][0]:.1e} and {rows[(511, 'Gauss-Seidel')][0]:.1e}")
    chk('D.9 classical.py imports no Relational Lysis module (syntax tree)', certify_classical(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'classical.py')))

    # ---------- D.10: injected faults, each a one-line change to elliptic_core ----------
    faults = [('the source enters with the wrong sign', 'u.append(u[-1] + d); d -= g', 'u.append(u[-1] + d); d += g'),
              ('the first step set without the source', 'd = (B - A + T) / (N + 1); ops += 3', 'd = (B - A) / (N + 1); ops += 3'),
              ('the source not accumulated twice', 'S += g; T += S; ops += 2', 'S += g; T += g; ops += 2'),
              ('the separation of the held ends counted as N', 'd = Fraction(B - A) / (N + 1); ops = 2', 'd = Fraction(B - A) / N; ops = 2'),
              ('each source count read at the neighbouring content', 'for g in G:\n        u.append', 'for g in G[1:] + G[:1]:\n        u.append'),
              ('the capacity bound omits the source', ' + Fraction(g) * (N + 1) ** 2 / 8', '')]
    rf = random.Random(5)
    for desc, old, new in faults:
        ns = mutant(old, new); caught = False
        if ns is None: chk(f'D.10 fault caught: {desc}', False, 'not injected: anchor not found once'); continue
        for _ in range(40):
            N = rf.randint(2, 20); A = rf.randint(-30, 30); B = rf.randint(-30, 30); G = [rf.randint(1, 30) for _ in range(N)]
            try:
                ok = ns['held_read'](N, A, B, G)[0] == eliminate(N, A, B, G) and ns['held_read'](N, A, B)[0] == eliminate(N, A, B, [0] * N) \
                     and all(abs(v) <= ns['held_capacity'](N, A, B, G) for v in eliminate(N, A, B, G))
            except Exception:
                ok = False
            if not ok: caught = True; break
        chk(f'D.10 fault caught: {desc}', caught)

    print('\nTable D2 - protocol mapping')
    for p, t_, m in MAP: print(f'  {p:6s} | {t_:18s} | {m}')
    k = sum(o for _, o, _ in out)
    print(f'\nTable D3 - outputs and verdicts. {"All" if k == len(out) else k} of {len(out)} checks pass.')
    for name, ok, d in sorted(out, key=lambda r: int(r[0].split()[0].split('.')[1])): print(('  [PASS] ' if ok else '  [FAIL] ') + name + (f'  ({d})' if d else ''))
    sys.exit(0 if k == len(out) else 1)

if __name__ == '__main__':
    main()

"""Supplement, Appendix E - the heat equation from the boundary: exchange.
The boundary asserts M contents at fixed positions on a ring and their counts at stage 0, at resolution Q, with the stage
asserted with it. With one stage asserted, no direction of transfer is held, and each count divides equally across its
two adjacencies at every stage. The answer at any stage is read from the boundary in one pass (exchange_core).
Ground truth is the finite answer; the continuum and the grid schemes are measured against it, and the continuum's
departure is accounted mode by mode. Standard library only; every verdict is decided in exact arithmetic except the
comparisons with the floating-point schemes, which are reported with their precision."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import ast, math, os, random, sys
from fractions import Fraction as F
import exchange_core as X
import wave_core as W
import classical as Cl

MAP = [('E.1', 'independent route', 'each count divided equally across its two adjacencies, stage by stage in exact arithmetic, equals the one-pass reading'),
       ('E.2', 'conservation', 'the total count is the same at every stage'),
       ('E.3', 'capacity', 'every count at every stage lies between the least and the greatest asserted count (corr. P1 Thm 62.3)'),
       ('E.4', 'inner boundary', 'the configuration read at stage k, taken as a boundary, reads every later stage exactly as the first boundary does'),
       ('E.5', 'covariance', 'exchanging the two directions of transfer commutes with the reading (P1 Thm 16.1)'),
       ('E.6', 'band edges', 'only the uniform configuration is read the same at every stage (P1 Thm 39.1); for even M the alternating one '
                             'is read with its sign reversed at each stage, and the two parity chains never mix'),
       ('E.7', 'exchange', 'the change at a content is the net exchange across its two adjacencies, each half the difference of counts (corr. P1 Thm 63.1)'),
       ('E.8', 'substrate speed', 'transfer of one adjacency per stage stands within sqrt(2s) (corr. P1 Thm 47.2)'),
       ('E.9', 'cost', 'per content the reading costs no more than stepping, and less for k >= 3; with its path weights, less than every scheme at every row'),
       ('E.10', 'the continuum', 'the finite answer is the mode-wise reading cos(nh)^k of the data to within the asserted half count; '
                                 'the continuum departs by exp(-n^2 t) - cos(nh)^k, and the departure shrinks as 1/M^2'),
       ('E.11', 'grid schemes', 'FTCS at r = 1/2 in floating point returns the finite answer to rounding; FTCS at r = 1/4 and Crank-Nicolson depart by their own discretization'),
       ('E.12', 'independence', 'classical.py imports no Relational Lysis module'),
       ('E.13', 'faults', 'each injected fault fails its check')]

out = []
def chk(name, ok, detail=''): out.append((name, bool(ok), detail))

def stepped(V, K):
    """Independent route: each count divided equally across its two adjacencies, one stage at a time, in exact arithmetic."""
    M = len(V); u = [F(v) for v in V]; seq = [u]
    for _ in range(K):
        nxt = [F(0)] * M
        for i in range(M):
            half = u[i] / 2; nxt[(i + 1) % M] += half; nxt[(i - 1) % M] += half
        u = nxt; seq.append(u)
    return seq

def certify_classical(path):
    tree = ast.parse(open(path).read())
    mods = {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names} | {n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
    return mods <= {'math'}

def mutant(old, new):
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'exchange_core.py')).read()
    if src.count(old) != 1: return None                                      # the anchor is gone: no fault was injected
    ns = {}; exec(compile(src.replace(old, new), 'exchange_core_mutant', 'exec'), ns); return ns

def main():
    rng = random.Random(20261221)
    n = 0; f1 = f2 = f3 = f4 = f5 = f6a = f6b = f6c = f7 = f9a = f9b = 0; parities = set()
    for _ in range(120):
        M = rng.randint(3, 32); parities.add(M % 2)
        V = [F(rng.randint(-60, 60)) for _ in range(M)]; K = rng.randint(M, 3 * M)
        ref = stepped(V, K); reads = []
        for k in range(K + 1):
            u, ops = X.heat_read(V, k); reads.append(u)
            w, wops = X.path_weights(M, k)
            nz = [d for d in range(M) if w[d]]; pairs = sum(1 for d in nz if 0 < d < M - d); singles = len(nz) - 2 * pairs
            f9b += (wops != (k // 2 + 1) + (k + 1) // 2 + 3 * (k // 2) + max(k.bit_length(), 1) + len(nz))   # path weights: one sum per path count and per mirrored one, 3 per step of the recurrence, 2^k, one division per weight
            f9b += (ops - wops != M * (singles + 2 * pairs + (singles + pairs) - 1))    # one product per distinct weight, one sum per mirrored pair, one per further term
            if k >= 1:
                per = (ops - wops) / M
                f9a += per > 2 * k or (k >= 3 and per >= 2 * k)
        n += 1
        f1 += (reads != ref)
        f2 += any(sum(u) != sum(V) for u in reads)
        f3 += any(not (min(V) <= x <= max(V)) for u in reads for x in u)
        k0 = rng.randint(0, K); f4 += any(X.heat_read(reads[k0], j)[0] != reads[k0 + j] for j in range(0, K - k0 + 1))
        Vr = [V[(-i) % M] for i in range(M)]                                   # the two directions exchanged
        f5 += any(X.heat_read(Vr, k)[0] != [reads[k][(-i) % M] for i in range(M)] for k in range(0, K + 1, 3))
        for k in range(K):
            f7 += any(reads[k + 1][i] - reads[k][i] != (reads[k][i - 1] - reads[k][i]) / 2 - (reads[k][i] - reads[k][(i + 1) % M]) / 2 for i in range(M))
        c = F(rng.randint(-9, 9)); uni = [c] * M
        f6a += any(X.heat_read(uni, k)[0] != uni for k in range(5))
        j = rng.randrange(M); bump = list(uni); bump[j] += 1
        f6a += (X.heat_read(bump, 1)[0] == bump)
        if M % 2 == 0:
            alt = [F((-1) ** i) for i in range(M)]
            f6b += any(X.heat_read(alt, k)[0] != [(-1) ** k * a for a in alt] for k in range(2 * M))
            e = [F(0)] * M; e[j] = F(1)
            f6c += any(X.heat_read(e, k)[0][i] != 0 for k in range(2 * M) for i in range(M) if (i - j - k) % 2)
    chk('E.1 the count divided equally across both adjacencies, stage by stage in exact arithmetic, equals the one-pass reading', f1 == 0 and parities == {0, 1}, f'{n} rings, M = 3..32, odd and even')
    chk('E.2 the total count is the same at every stage', f2 == 0, f'{n} rings')
    chk('E.3 every count at every stage lies between the least and the greatest asserted count', f3 == 0, f'{n} rings')
    chk('E.4 the configuration read at any stage, taken as a boundary, reads every later stage exactly as the first boundary does', f4 == 0, f'{n} rings')
    chk('E.5 exchanging the two directions of transfer commutes with the reading', f5 == 0, f'{n} rings')
    chk('E.6 the uniform configuration is read the same at every stage, and one unit more at any content changes stage 1', f6a == 0, f'{n} rings')
    chk('E.6 even M: the alternating configuration is read with its sign reversed at each stage', f6b == 0)
    chk('E.6 even M: a unit at content j reaches content i at stage k only if i - j - k is even (the parity chains never mix)', f6c == 0)
    chk('E.7 the change at each content is the exchange across its two adjacencies, each half the difference of counts', f7 == 0, f'{n} rings, every stage')
    chk('E.9 per content the reading costs no more than stepping at every stage, and less for k >= 3', f9a == 0, f'{n} rings, every stage')
    chk('E.9 the charge equals a recount of the one-pass form: one product per distinct weight, one sum per mirrored pair, one per further term', f9b == 0, f'{n} rings, every stage')

    lo, hi = W.brackets()
    chk('E.8 transfer of one adjacency per stage stands within the substrate speed sqrt(2s)', W.within_substrate(1, lo) and not W.within_substrate(F(9, 8), lo))

    # ---------- E.9 - E.12: the continuum and the grid schemes, measured against the finite answer ----------
    Q = 10 ** 12
    print("Table E1 - the heat equation u_t = u_xx on the ring: the continuum and the grid schemes against the finite answer (Q = 1e12)")
    print(f"  {'M':>5} {'t':>7} {'k':>6}  {'method':34s} {'departure from the finite answer':>32} {'RAM ops':>14}")
    rows = {}; cost_ok = True; attrib_ok = True; half_ok = True
    for M, targets in ((64, (0.1, 0.5, 2.0)), (256, (0.1, 0.5, 2.0))):
        h = 2 * math.pi / M; x = [(2 * i + 1) * h / 2 for i in range(M)]
        V = [F(int(round(Q * Cl.u0(s)))) for s in x]
        for tt in targets:
            k = int(round(2 * tt / h ** 2)); t = k * h * h / 2
            u_rl, rl_ops = X.heat_read(V, k); fin = [float(v / Q) for v in u_rl]
            pred = [math.sin(s) * math.cos(h) ** k + 0.5 * math.sin(2 * s + 0.4) * math.cos(2 * h) ** k for s in x]
            attrib_ok = attrib_ok and max(abs(pred[i] - fin[i]) for i in range(M)) <= 0.5 / Q * 1.0001 + 1e-15
            dc = max(abs(Cl.heat_exact(x[i], t) - fin[i]) for i in range(M))
            res = [('Continuum (Fourier modes)', dc, None)]
            o = Cl.Ops(); w = Cl.ftcs_half([Cl.u0(s) for s in x], k, o); d = max(abs(w[i] - fin[i]) for i in range(M))
            half_ok = half_ok and d <= 1e-12; res.append(('FTCS, r = 1/2 (floating point)', d, o.n))
            o = Cl.Ops(); w = Cl.ftcs([Cl.u0(s) for s in x], 0.25, 2 * k, o); res.append(('FTCS, r = 1/4', max(abs(w[i] - fin[i]) for i in range(M)), o.n))
            o = Cl.Ops(); w = Cl.crank_nicolson([Cl.u0(s) for s in x], 0.5, k, o); res.append(('Crank-Nicolson, r = 1/2', max(abs(w[i] - fin[i]) for i in range(M)), o.n))
            res.append(('Reading from the boundary', 0.0, rl_ops))
            for name, dd, ops in res:
                print(f"  {M:5d} {t:7.3f} {k:6d}  {name:34s} {('exact' if name.startswith('Reading') else f'{dd:.2e}'):>32} {('' if ops is None else f'{ops:,d}'):>14}")
                rows[(M, tt, name.split(',')[0].split(' (')[0])] = (dd, ops)
                if ops is not None and not name.startswith('Reading'): cost_ok = cost_ok and rl_ops < ops
            sys.stdout.flush()
    chk('E.9 with its path weights, the reading costs less than every scheme at every row', cost_ok)
    chk('E.10 the finite answer is the mode-wise reading cos(nh)^k of the data to within the asserted half count, at every row', attrib_ok, 'half a count = 5e-13')
    shrink = rows[(64, 0.5, 'Continuum')][0] / rows[(256, 0.5, 'Continuum')][0]
    chk('E.10 the continuum departs by its own exp(-n^2 t) - cos(nh)^k, which shrinks as 1/M^2 from M = 64 to M = 256', 12 < shrink < 20, f'ratio {shrink:.1f} (16 expected)')
    chk('E.11 FTCS at r = 1/2 in floating point returns the finite answer to rounding (within 1e-12) at every row', half_ok)
    gate = rows[(256, 0.1, 'FTCS')][0] < 1e-3 and rows[(256, 0.1, 'Crank-Nicolson')][0] < 1e-3
    chk('E.11 gate: at M = 256, t = 0.1 FTCS at r = 1/4 and Crank-Nicolson stand within 1e-3 of the finite answer before any cost is compared', gate,
        f"{rows[(256, 0.1, 'FTCS')][0]:.1e}, {rows[(256, 0.1, 'Crank-Nicolson')][0]:.1e}")
    chk('E.12 classical.py imports no Relational Lysis module (syntax tree)', certify_classical(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'classical.py')))

    # ---------- E.13: injected faults, each a one-line change to exchange_core, caught by the independent route ----------
    faults = [('the count divided unequally (both halves sent the same way)', 'w[d] * (V[(i + d) % M] + V[(i - d) % M])', 'w[d] * (V[(i + d) % M] + V[(i + d) % M])'),
              ('paths counted in one direction only', 'c[(k - 2 * j) % M] += b; ops += 1', 'ops += 1'),
              ('the division by 2^k misread', 'den = 2 ** k;', 'den = 2 ** (k + 1);'),
              ('the path counts off by one in the recurrence', 'b = b * (k - j) // (j + 1); ops += 3', 'b = b * (k - j) // (j + 2); ops += 3'),
              ("the content's own count omitted", 'for d in singles:\n            s +=', 'for d in singles[1:]:\n            s +='),
              ('the reading taken one stage late', 'M = len(V); w, ops = path_weights(M, k)', 'M = len(V); w, ops = path_weights(M, k + 1)')]
    rf = random.Random(9)
    for desc, old, new in faults:
        ns = mutant(old, new); caught = False
        if ns is None: chk(f'E.13 fault caught: {desc}', False, 'not injected: anchor not found once'); continue
        for _ in range(30):
            M = rf.randint(3, 16); V = [F(rf.randint(-30, 30)) for _ in range(M)]; ref = stepped(V, 2 * M)
            try:
                if any(ns['heat_read'](V, k)[0] != ref[k] for k in range(2 * M + 1)): caught = True; break
            except Exception:
                caught = True; break
        chk(f'E.13 fault caught: {desc}', caught)

    print('\nTable E2 - protocol mapping')
    for p, t_, m in MAP: print(f'  {p:6s} | {t_:18s} | {m}')
    k_ = sum(o for _, o, _ in out)
    print(f'\nTable E3 - outputs and verdicts. {"All" if k_ == len(out) else k_} of {len(out)} checks pass.')
    for name, ok, d in sorted(out, key=lambda r: int(r[0].split()[0].split('.')[1])): print(('  [PASS] ' if ok else '  [FAIL] ') + name + (f'  ({d})' if d else ''))
    sys.exit(0 if k_ == len(out) else 1)

if __name__ == '__main__':
    main()

"""Supplement, Appendix F - viscous Burgers u_t + u u_x = nu u_xx from the boundary: transport and exchange composed.
The withdrawal of the continuum's own exact resolution (Hopf-Cole) leaves M contents at fixed positions on a ring, positive
counts phi0 at stage 0, and the stage k. The counts are exchanged (exchange_core); the finite content at content i is the ratio
sigma_i(k) = phi_{i+1}(k) / phi_{i-1}(k); the velocity is its rendering u = -(nu/h) ln sigma (R1), with the rendered stage
unit t = k h^2 / (2 nu). Ground truth is the finite answer; the Hopf-Cole continuum and the grid schemes are measured
against it, and the continuum's departure is accounted. Standard library only; every verdict on the finite answer is decided
in exact arithmetic; the rendered comparisons are reported with their precision."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import ast, cmath, math, os, random, sys
from fractions import Fraction as F
import exchange_core as X
import wave_core as W
import classical as Cl

NU = 0.1
MAP = [('F.1', 'independent route', 'the counts divided equally across both adjacencies, stage by stage in exact arithmetic, then the ratio, equal the one-pass reading'),
       ('F.2', 'composition', 'sigma_i(k+1) = sigma_{i-1}(k) (1 + sigma_{i+1}(k)) / (1 + sigma_{i-1}(k)): the ratio carried across one adjacency times the '
                              'exchange factor; the same from the other side (P1 Thm 16.1)'),
       ('F.3', 'capacity', 'every ratio at every stage is positive and lies between min phi0 / max phi0 and max phi0 / min phi0; the rendered velocity '
                           'within (nu/h) ln(max phi0 / min phi0)'),
       ('F.4', 'inner boundary', 'the counts read at stage k, taken as a boundary, read every later ratio exactly as the first boundary does'),
       ('F.5', 'cost', 'the reading is charged the exchange plus one division per content, verified by recount; with its rendering, less than every scheme at every row'),
       ('F.6', 'substrate speed', 'transfer of one adjacency per stage stands within sqrt(2s) (corr. P1 Thm 47.2)'),
       ('F.7', 'the continuum', 'the finite answer is the ratio of the mode-wise exchange of its asserted counts; the Hopf-Cole continuum departs by its exchange '
                                'truncation and by its derivative against the ratio, and the departure shrinks as 1/M^2'),
       ('F.8', 'grid schemes', 'conservative central differences (forward in time, and RK4) depart from the finite answer by their own discretization'),
       ('F.9', 'the inviscid assertion', 'each viscosity is its own assertion with its own resolution; as the viscosity is smaller, the rendered reading stands '
                                         'closer to the inviscid answer before the shock; with no exchange the boundary is the Burgers paper\'s own'),
       ('F.10', 'independence', 'classical.py imports no Relational Lysis module'),
       ('F.11', 'faults', 'each injected fault fails its check')]

out = []
def chk(name, ok, detail=''): out.append((name, bool(ok), detail))

def stepped(phi0, K):
    """Independent route: each count divided equally across its two adjacencies, one stage at a time; then the ratio."""
    M = len(phi0); u = [F(v) for v in phi0]; seq = []
    for k in range(K + 1):
        seq.append([u[(i + 1) % M] / u[(i - 1) % M] for i in range(M)])
        nxt = [F(0)] * M
        for i in range(M):
            half = u[i] / 2; nxt[(i + 1) % M] += half; nxt[(i - 1) % M] += half
        u = nxt
    return seq

def certify_classical(path):
    tree = ast.parse(open(path).read())
    mods = {a.name for n in ast.walk(tree) if isinstance(n, ast.Import) for a in n.names} | {n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
    return mods <= {'math'}

def mutant(old, new):
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'exchange_core.py')).read()
    if src.count(old) != 1: return None                                      # the anchor is gone: no fault was injected
    ns = {}; exec(compile(src.replace(old, new), 'exchange_core_mutant', 'exec'), ns); return ns

def asserted(nu, M):
    """The data, withdrawn: positive counts phi0_i = round(Q exp(-Phi0(x_i) / 2nu)), with Q such that the least count is at least 1e12."""
    h = 2 * math.pi / M; xs = [(2 * i + 1) * h / 2 for i in range(M)]
    f0 = [math.exp(-Cl.Phi0(x) / (2 * nu)) for x in xs]; Q = 10 ** (12 + int(-math.log10(min(f0))) + 1)
    return h, xs, f0, [F(int(round(Q * v))) for v in f0]

def render(sig, nu, h):
    return [-(nu / h) * math.log(float(s)) for s in sig]

def csum(zs):
    """An exactly rounded sum of complex terms (math.fsum on each part), the same under every Python version."""
    zs = list(zs); return complex(math.fsum(z.real for z in zs), math.fsum(z.imag for z in zs))

def modewise(f0, k, nu, h):
    """The exchange of the sampled potential, mode by mode: sum_n c_n cos(2 pi n / M)^k e^{2 pi i n j / M}; rendered as the ratio."""
    M = len(f0); w = [cmath.exp(-2j * math.pi * n / M) for n in range(M)]
    c = [csum(f0[j] * w[(n * j) % M] for j in range(M)) / M for n in range(M)]
    g = [math.cos(2 * math.pi * n / M) ** k for n in range(M)]
    phi = [csum(c[n] * g[n] * w[(-n * j) % M] for n in range(M)).real for j in range(M)]
    return [-(nu / h) * math.log(phi[(i + 1) % M] / phi[(i - 1) % M]) for i in range(M)]

def main():
    rng = random.Random(20261222)
    n = 0; f1 = f2a = f2b = f3 = f4 = f5 = 0; parities = set()
    for _ in range(100):
        M = rng.randint(4, 24); parities.add(M % 2)
        phi0 = [F(rng.randint(1, 99)) for _ in range(M)]; K = rng.randint(M, 2 * M + 2)
        ref = stepped(phi0, K + 1); sig = []
        for k in range(K + 2):
            s, ops = X.viscous_read(phi0, k); sig.append(s)
            f5 += (ops != X.heat_read(phi0, k)[1] + M)
        n += 1
        f1 += (sig != ref)
        for k in range(K + 1):
            f2a += any(sig[k + 1][i] != sig[k][i - 1] * (1 + sig[k][(i + 1) % M]) / (1 + sig[k][i - 1]) for i in range(M))
            f2b += any(sig[k + 1][i] != sig[k][(i + 1) % M] * (1 + 1 / sig[k][(i + 1) % M]) / (1 + 1 / sig[k][i - 1]) for i in range(M))
        lo_, hi_ = min(phi0) / max(phi0), max(phi0) / min(phi0)
        f3 += any(not (0 < x and lo_ <= x <= hi_) for s in sig for x in s)
        k0 = rng.randint(0, K); phik = X.heat_read(phi0, k0)[0]
        f4 += any(X.viscous_read(phik, j)[0] != sig[k0 + j] for j in range(0, K + 2 - k0))
    refused = False
    try: X.viscous_read([F(1), F(0), F(2), F(3)], 1)
    except ValueError: refused = True
    chk('F.1 the counts divided equally across both adjacencies, stage by stage in exact arithmetic, then the ratio, equal the one-pass reading', f1 == 0 and parities == {0, 1}, f'{n} rings, M = 4..24, odd and even')
    chk('F.2 sigma_i(k+1) = sigma_{i-1}(k) (1 + sigma_{i+1}(k)) / (1 + sigma_{i-1}(k)) at every content and stage: transport times exchange', f2a == 0, f'{n} rings, every stage')
    chk('F.2 the same from the other side: sigma_i(k+1) = sigma_{i+1}(k) (1 + 1/sigma_{i+1}(k)) / (1 + 1/sigma_{i-1}(k))', f2b == 0, f'{n} rings, every stage')
    chk('F.3 every ratio at every stage is positive and lies between min phi0 / max phi0 and max phi0 / min phi0', f3 == 0, f'{n} rings')
    chk('F.3 a boundary with a count that is not positive is refused', refused)
    chk('F.4 the counts read at any stage, taken as a boundary, read every later ratio exactly as the first boundary does', f4 == 0, f'{n} rings')
    chk('F.5 the charge equals a recount: the exchange of the counts plus one division per content', f5 == 0, f'{n} rings, every stage')
    lo, hi = W.brackets()
    chk('F.6 transfer of one adjacency per stage stands within the substrate speed sqrt(2s)', W.within_substrate(1, lo) and not W.within_substrate(F(9, 8), lo))

    # ---------- F.5, F.7, F.8: rendered comparisons ----------
    print(f"Table F1 - viscous Burgers, nu = {NU}, on the ring: the continuum and the grid schemes against the finite answer (rendered velocity)")
    print(f"  {'M':>5} {'t':>7} {'k':>5}  {'method':40s} {'departure from the finite answer':>32} {'RAM ops':>12}")
    rows = {}; acct = {}; cost_ok = True; modes_ok = True; cap_ok = True
    for M in (64, 128, 256):
        h, xs, f0, phi0 = asserted(NU, M)
        for tt in (0.5, 1.5):
            k = int(round(2 * NU * tt / h ** 2)); t = k * h * h / (2 * NU)
            sig, ops = X.viscous_read(phi0, k); u = render(sig, NU, h); rl_ops = ops + 2 * M          # rendering: one logarithm and one product per content
            cap_ok = cap_ok and max(map(abs, u)) <= (NU / h) * math.log(float(max(phi0) / min(phi0)))
            um = modewise(f0, k, NU, h); dm = max(abs(u[i] - um[i]) for i in range(M)); modes_ok = modes_ok and dm <= 1e-9
            U, P, _ = Cl.hopf_cole(NU, xs, t)
            uc = [-(NU / h) * math.log(P[(i + 1) % M] / P[i - 1]) for i in range(M)]
            total = max(abs(U[i] - u[i]) for i in range(M)); ex = max(abs(uc[i] - um[i]) for i in range(M)); dv = max(abs(U[i] - uc[i]) for i in range(M))
            acct[(M, tt)] = (total, ex, dv, dm)
            res = [('Continuum (Hopf-Cole)', total, None)]
            o = Cl.Ops(); w = Cl.ftcs_burgers([Cl.u0(s) for s in xs], NU, h, h * h / (4 * NU), 2 * k, o); res.append(('Central, forward in time, r = 1/4', max(abs(w[i] - u[i]) for i in range(M)), o.n))
            o = Cl.Ops(); w = Cl.rk4_burgers([Cl.u0(s) for s in xs], NU, h, h * h / (2 * NU), k, o); res.append(('Central + RK4, r = 1/2', max(abs(w[i] - u[i]) for i in range(M)), o.n))
            res.append(('Reading from the boundary', 0.0, rl_ops))
            for name, d, o_ in res:
                print(f"  {M:5d} {t:7.3f} {k:5d}  {name:40s} {('exact' if name.startswith('Reading') else f'{d:.2e}'):>32} {('' if o_ is None else f'{o_:,d}'):>12}")
                rows[(M, tt, name.split(',')[0].split(' (')[0])] = (d, o_)
                if o_ is not None and not name.startswith('Reading'): cost_ok = cost_ok and rl_ops < o_
            sys.stdout.flush()
    print("\nTable F2 - the continuum's departure, accounted (rendered velocity)")
    print(f"  {'M':>5} {'t':>5}  {'total departure':>16} {'exchange truncation':>20} {'derivative vs ratio':>20} {'finite vs mode-wise':>20}")
    for (M, tt), (total, ex, dv, dm) in acct.items():
        print(f"  {M:5d} {tt:5.1f}  {total:16.2e} {ex:20.2e} {dv:20.2e} {dm:20.1e}")
    chk('F.3 the rendered velocity lies within (nu/h) ln(max phi0 / min phi0) at every row', cap_ok)
    chk('F.5 with its rendering, the reading costs less than every scheme at every row', cost_ok)
    chk('F.7 the finite answer is the ratio of the mode-wise exchange of its asserted counts, to within 1e-9, at every row', modes_ok)
    r_tot = [acct[(128, tt)][0] / acct[(256, tt)][0] for tt in (0.5, 1.5)]
    r_ex = [acct[(128, tt)][1] / acct[(256, tt)][1] for tt in (0.5, 1.5)]; r_dv = [acct[(128, tt)][2] / acct[(256, tt)][2] for tt in (0.5, 1.5)]
    chk('F.7 the continuum departs by its exchange truncation and its derivative against the ratio; all three shrink as 1/M^2 from M = 128 to 256',
        all(3 < r < 5 for r in r_tot + r_ex + r_dv), 'ratios ' + ', '.join(f'{r:.2f}' for r in r_tot + r_ex + r_dv))
    gate = rows[(256, 0.5, 'Central')][0] < 2e-2 and rows[(256, 0.5, 'Central + RK4')][0] < 2e-2
    chk('F.8 gate: at M = 256, t = 0.5 both schemes stand within 2e-2 of the finite answer before any cost is compared', gate,
        f"{rows[(256, 0.5, 'Central')][0]:.1e}, {rows[(256, 0.5, 'Central + RK4')][0]:.1e}")
    sh = [rows[(128, tt, m)][0] / rows[(256, tt, m)][0] for tt in (0.5, 1.5) for m in ('Central', 'Central + RK4')]
    chk('F.8 the schemes depart by their own discretization, which shrinks with M (from M = 128 to 256)', all(r > 2 for r in sh), 'ratios ' + ', '.join(f'{r:.2f}' for r in sh))

    # ---------- F.9: the inviscid assertion ----------
    tstar = 1 / max(-(math.cos(s) + math.cos(2 * s + 0.4)) for s in [2 * math.pi * j / 20000 for j in range(20000)])
    print(f"\nTable F3 - each viscosity its own assertion: the rendered reading against the inviscid answer before the shock (t = t*/2, t* = {tstar:.4f})")
    print(f"  {'nu':>7} {'M':>5} {'k':>5}  {'departure from the inviscid answer':>36}")
    dep = {}
    for nu, M in ((0.2, 256), (0.1, 256), (0.05, 512), (0.025, 1024), (0.025, 256)):
        h, xs, f0, phi0 = asserted(nu, M); k = int(round(2 * nu * (tstar / 2) / h ** 2)); t = k * h * h / (2 * nu)
        u = render(X.viscous_read(phi0, k)[0], nu, h)
        dep[(nu, M)] = max(abs(u[i] - Cl.burgers_inviscid(xs[i], t)) for i in range(M))
        print(f"  {nu:7.3f} {M:5d} {k:5d}  {dep[(nu, M)]:36.3e}"); sys.stdout.flush()
    seq = [dep[(0.2, 256)], dep[(0.1, 256)], dep[(0.05, 512)], dep[(0.025, 1024)]]
    chk('F.9 as the viscosity is smaller, each at its own resolution, the rendered reading stands closer to the inviscid answer',
        all(a > b for a, b in zip(seq, seq[1:])), ', '.join(f'{d:.3f}' for d in seq))
    chk('F.9 the smallest viscosity at too coarse a resolution stands farther: each viscosity needs its own resolution', dep[(0.025, 256)] > dep[(0.025, 1024)],
        f"M = 256: {dep[(0.025, 256)]:.3f}; M = 1024: {dep[(0.025, 1024)]:.3f}")
    chk('F.10 classical.py imports no Relational Lysis module (syntax tree)', certify_classical(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'classical.py')))

    # ---------- F.11: injected faults ----------
    faults = [('the ratio taken across one adjacency (two parity chains)', 'phi[(i + 1) % M] / phi[(i - 1) % M] for i in range(M)], ops + M', 'phi[(i + 1) % M] / phi[i] for i in range(M)], ops + M'),
              ('the ratio inverted', 'phi[(i + 1) % M] / phi[(i - 1) % M] for i in range(M)], ops + M', 'phi[(i - 1) % M] / phi[(i + 1) % M] for i in range(M)], ops + M'),
              ('the ratio charged no division', 'for i in range(M)], ops + M', 'for i in range(M)], ops'),
              ('the guard on positive counts dropped', 'if any(p <= 0 for p in phi0):', 'if False:')]
    rf = random.Random(13)
    for desc, old, new in faults:
        ns = mutant(old, new); caught = False
        if ns is None: chk(f'F.11 fault caught: {desc}', False, 'not injected: anchor not found once'); continue
        for _ in range(30):
            M = rf.randint(4, 14); phi0 = [F(rf.randint(1, 40)) for _ in range(M)]; ref = stepped(phi0, 2 * M)
            try:
                if any(ns['viscous_read'](phi0, k)[0] != ref[k] or ns['viscous_read'](phi0, k)[1] != ns['heat_read'](phi0, k)[1] + M for k in range(2 * M + 1)):
                    caught = True; break
                ns['viscous_read']([F(1), F(-1), F(2), F(3)], 1)
                caught = True; break                                               # a non-positive count was not refused
            except ValueError:
                pass
            except Exception:
                caught = True; break
        chk(f'F.11 fault caught: {desc}', caught)

    print('\nTable F4 - protocol mapping')
    for p, t_, m in MAP: print(f'  {p:6s} | {t_:22s} | {m}')
    k_ = sum(o for _, o, _ in out)
    print(f'\nTable F5 - outputs and verdicts. {"All" if k_ == len(out) else k_} of {len(out)} checks pass.')
    for name, ok, d in sorted(out, key=lambda r: int(r[0].split()[0].split('.')[1])): print(('  [PASS] ' if ok else '  [FAIL] ') + name + (f'  ({d})' if d else ''))
    sys.exit(0 if k_ == len(out) else 1)

if __name__ == '__main__':
    main()

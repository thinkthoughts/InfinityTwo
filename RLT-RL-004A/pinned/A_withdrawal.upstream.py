"""Supplement, Appendix A - the withdrawal principle: constructing the boundary by withdrawing the continuum.
For linear advection, the wave equation, Laplace's and Poisson's equations with held ends, the heat equation, and viscous Burgers, the classical resolution (the PDE as posed) and the reading from the
boundary run on the same problem. The continuum's objects (as in the Burgers paper's Appendix A.1) live in a Continuum
class and are withdrawn by refusing the operation; a resolution that reaches for a withdrawn object fails at that reach.
Objects: the derivative; the limit (continuation, R1); rendered real magnitudes; the completed collection of points.
After the withdrawals, what the reading consumes is the boundary. The boundary is shown sufficient (the reading
completes with nothing else) and minimal (the reading cannot complete with any one of its items removed).
Standard library only. Exits non-zero on any failure."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
import ast, cmath, math, os, sys
from fractions import Fraction as F
import wave_core as W
import elliptic_core as E
import exchange_core as XC

OBJECTS = ['the derivative', 'the limit (continuation, R1)', 'rendered real magnitudes', 'the completed collection of points']

class Withdrawn(Exception):
    pass

class Continuum:
    def __init__(self, withdrawn=()): self.w = set(withdrawn)
    def _need(self, obj):
        if obj in self.w: raise Withdrawn(obj)
    def real(self, value):                                   # a magnitude rendered as a real number
        self._need('rendered real magnitudes'); return float(value)
    def function(self, fn):                                  # data as a real function on the line
        self._need('rendered real magnitudes'); self._need('the completed collection of points')
        return fn
    def derivative(self, fn, x, h=1e-5):
        self._need('the derivative'); self._need('the limit (continuation, R1)')
        return (fn(x + h) - fn(x - h)) / (2 * h)
    def second_derivative(self, fn, x, h=1e-4):
        self._need('the derivative'); self._need('the limit (continuation, R1)')
        return (fn(x + h) - 2 * fn(x) + fn(x - h)) / (h * h)
    def integral(self, fn, lo, hi, n=2000):                  # the integral: a limit of sums over the points
        self._need('the limit (continuation, R1)'); self._need('the completed collection of points')
        h = (hi - lo) / n
        return h / 3 * (fn(lo) + fn(hi) + 4 * math.fsum(fn(lo + (2 * j - 1) * h) for j in range(1, n // 2 + 1))
                        + 2 * math.fsum(fn(lo + 2 * j * h) for j in range(1, n // 2)))

class Boundary(dict):
    """The boundary handed to the reading; records which items the reading consumes."""
    def __init__(self, *a, **k): super().__init__(*a, **k); self.used = set()
    def __getitem__(self, key): self.used.add(key); return dict.__getitem__(self, key)

# ---------------- the problem, shared by both resolutions ----------------
M, Q = 64, 10 ** 12
A = 2 * math.pi / M
X = [(2 * i + 1) * A / 2 for i in range(M)]
U0 = lambda s: math.sin(s) + 0.5 * math.sin(2 * s + 0.4)                  # advection data
FF = lambda s: math.sin(s) + 0.3 * math.cos(2 * s); GG = lambda s: 0.5 * math.sin(3 * s) + 0.2 * math.cos(s)
W0 = lambda s: FF(s) + GG(s)                                               # wave: initial displacement
W1 = lambda s: -(math.cos(s) - 0.6 * math.sin(2 * s)) + (1.5 * math.cos(3 * s) - 0.2 * math.sin(s))   # initial rate
K_ADV = 2 * 24; K_WAVE = 24                                                # stages: rendered t = K_ADV*A/2 = K_WAVE*A

def classical_advection(C):
    c = C.real(1.0); u0 = C.function(U0); t = C.real(K_ADV * A / 2)
    sol = lambda x, tt: u0(x - c * tt)
    for x in X[:4]:                                                        # the solution satisfies u_t + c u_x = 0
        ut = C.derivative(lambda tt: sol(x, tt), t); ux = C.derivative(lambda xx: sol(xx, t), x)
        if abs(ut + c * ux) > 1e-6: raise RuntimeError('classical solution fails its own equation')
    return [(C.real(x) + c * t, sol(x + c * t, t)) for x in X]           # (address, value) along each characteristic

def classical_wave(C):
    u0 = C.function(W0); u1 = C.function(W1); c = C.real(1.0); t = C.real(K_WAVE * A)
    sol = lambda x, tt: 0.5 * (u0(x - c * tt) + u0(x + c * tt)) + C.integral(u1, x - c * tt, x + c * tt) / (2 * c)
    for x in X[:2]:                                                        # the solution satisfies u_tt = c^2 u_xx
        utt = C.second_derivative(lambda tt: sol(x, tt), t); uxx = C.second_derivative(lambda xx: sol(xx, t), x)
        if abs(utt - c * c * uxx) > 1e-3: raise RuntimeError('classical solution fails its own equation')
    return [sol(x, t) for x in X]

def boundary_advection():
    return Boundary(M=M, P=[2 * i + 1 for i in range(M)], V=[int(round(Q * U0(x))) for x in X], Q=Q, C=Q, k=K_ADV)

def boundary_wave():
    fc = [int(round(Q * FF(x))) for x in X]; gc = [int(round(Q * GG(x))) for x in X]
    return Boundary(M=M, P=[2 * i + 1 for i in range(M)], V=[F(fc[i] + gc[i]) for i in range(M)],
                    V1=[F(fc[(i - 1) % M] + gc[(i + 1) % M]) for i in range(M)], Q=Q, k=K_WAVE)

def read_advection(B):
    r, _ = W.advect_read(B['P'][:B['M']], B['V'], B['C'], B['Q'], B['k'])
    return [(addr, F(cnt, B['Q'])) for addr, cnt in r]

def read_wave(B):
    sp = W.wave_split(B['V'][:B['M']], B['V1']); u, _ = W.wave_read(sp, B['k'])
    if len(B['P']) != len(u): raise RuntimeError('positions and counts disagree')
    return [v / B['Q'] for v in u]

# ---------------- step 2: Laplace's and Poisson's equations, -u'' = f on [0, ELL] with held ends ----------------
N_E = 63; ELL = math.pi; H_E = ELL / (N_E + 1); XE = [i * H_E for i in range(1, N_E + 1)]
ALPHA, BETA = 0.3, -0.7
SRC = lambda s: math.sin(s) + 0.5 * math.sin(3 * s + 0.4)
HELD_SRC = lambda s, h: math.sin(s) * 2 * (1 - math.cos(h)) + 0.5 * math.sin(3 * s + 0.4) * 2 * (1 - math.cos(3 * h)) / 9

def classical_laplace(C):
    a = C.real(ALPHA); b = C.real(BETA); l = C.real(ELL)
    sol = C.function(lambda x: a + (b - a) * x / l)
    for x in XE[:2]:                                                       # the solution satisfies u'' = 0
        if abs(C.second_derivative(sol, x)) > 1e-3: raise RuntimeError('classical solution fails its own equation')
    return [sol(x) for x in XE]

def classical_poisson(C):
    a = C.real(ALPHA); b = C.real(BETA); l = C.real(ELL); f = C.function(SRC)
    def sol(x):                                                            # Green's function: an integral over the points
        return a * (1 - x / l) + b * x / l + (C.integral(lambda y: y * (l - x) / l * f(y), 0.0, x) + C.integral(lambda y: x * (l - y) / l * f(y), x, l))
    for x in XE[:2]:                                                       # the solution satisfies -u'' = f
        if abs(C.second_derivative(sol, x) + f(x)) > 1e-3: raise RuntimeError('classical solution fails its own equation')
    return [sol(x) for x in XE]

def boundary_laplace():
    return Boundary(N=N_E, P=list(range(1, N_E + 1)), A=int(round(Q * ALPHA)), B=int(round(Q * BETA)), Q=Q)

def boundary_poisson():
    return Boundary(N=N_E, P=list(range(1, N_E + 1)), A=int(round(Q * ALPHA)), B=int(round(Q * BETA)), Q=Q,
                    G=[int(round(Q * HELD_SRC(x, H_E))) for x in XE])

def read_laplace(B):
    if len(B['P']) != B['N']: raise RuntimeError('positions and contents disagree')
    u, _ = E.held_read(B['N'], B['A'], B['B']); return [v / B['Q'] for v in u[1:-1]]

def read_poisson(B):
    if len(B['P']) != B['N']: raise RuntimeError('positions and contents disagree')
    u, _ = E.held_read(B['N'], B['A'], B['B'], B['G']); return [v / B['Q'] for v in u[1:-1]]

# ---------------- step 3: the heat equation u_t = u_xx on the ring ----------------
K_HEAT = 64                                                                 # stages: rendered t = K_HEAT * A^2 / 2

def classical_heat(C):
    u0 = C.function(U0); kappa = C.real(1.0); t = C.real(K_HEAT * A * A / 2)
    def kernel(z, tt):                                                     # the heat kernel on the ring, periodized
        return math.fsum(math.exp(-(z + 2 * math.pi * m) ** 2 / (4 * kappa * tt)) for m in range(-3, 4)) / math.sqrt(4 * math.pi * kappa * tt)
    sol = lambda x, tt: C.integral(lambda y: kernel(x - y, tt) * u0(y), 0.0, 2 * math.pi)
    for x in X[:2]:                                                        # the solution satisfies u_t = kappa u_xx
        ut = C.derivative(lambda tt: sol(x, tt), t); uxx = C.second_derivative(lambda xx: sol(xx, t), x)
        if abs(ut - kappa * uxx) > 1e-3: raise RuntimeError('classical solution fails its own equation')
    return [sol(x, t) for x in X]

def heat_truncation(x):
    """The continuum's own departure from the finite answer for the data's two modes: exp(-n^2 t) - cos(nA)^k (rendered)."""
    t = K_HEAT * A * A / 2
    return math.sin(x) * (math.exp(-t) - math.cos(A) ** K_HEAT) + 0.5 * math.sin(2 * x + 0.4) * (math.exp(-4 * t) - math.cos(2 * A) ** K_HEAT)

def boundary_heat():
    return Boundary(M=M, P=[2 * i + 1 for i in range(M)], V=[F(int(round(Q * U0(x)))) for x in X], Q=Q, k=K_HEAT)

def read_heat(B):
    if len(B['P']) != B['M']: raise RuntimeError('positions and counts disagree')
    u, _ = XC.heat_read(B['V'][:B['M']], B['k']); return [v / B['Q'] for v in u]

# ---------------- step 4: viscous Burgers u_t + u u_x = nu u_xx on the ring, by its Hopf-Cole resolution ----------------
NU_V = 0.1; K_VISC = 16                                                     # stages: rendered t = K_VISC * A^2 / (2 NU_V)
PHI0_DATA = lambda s: (1 - math.cos(s)) + 0.25 * (math.cos(0.4) - math.cos(2 * s + 0.4))      # the integral of U0, closed form

def classical_viscous(C):
    nu = C.real(NU_V); t = C.real(K_VISC * A * A / (2 * NU_V))
    phi0 = C.function(lambda y: math.exp(-PHI0_DATA(y) / (2 * nu)))
    def kernel(z, tt):
        return math.fsum(math.exp(-(z + 2 * math.pi * m) ** 2 / (4 * nu * tt)) for m in range(-3, 4)) / math.sqrt(4 * math.pi * nu * tt)
    phi = lambda x, tt: C.integral(lambda y: kernel(x - y, tt) * phi0(y), 0.0, 2 * math.pi)
    x = X[0]                                                               # the potential satisfies phi_t = nu phi_xx (Hopf-Cole)
    if abs(C.derivative(lambda tt: phi(x, tt), t) - nu * C.second_derivative(lambda xx: phi(xx, t), x)) > 1e-3:
        raise RuntimeError('classical solution fails its own equation')
    return [-2 * nu * C.derivative(lambda xx: phi(xx, t), x) / phi(x, t) for x in X]

def boundary_viscous():
    f0 = [math.exp(-PHI0_DATA(x) / (2 * NU_V)) for x in X]; Qv = 10 ** (12 + int(-math.log10(min(f0))) + 1)
    return Boundary(M=M, P=[2 * i + 1 for i in range(M)], phi=[F(int(round(Qv * v))) for v in f0], k=K_VISC)

def read_viscous(B):
    if len(B['P']) != B['M']: raise RuntimeError('positions and counts disagree')
    sig, _ = XC.viscous_read(B['phi'][:B['M']], B['k']); return sig

def csum(zs):
    """An exactly rounded sum of complex terms (math.fsum on each part), the same under every Python version."""
    zs = list(zs); return complex(math.fsum(z.real for z in zs), math.fsum(z.imag for z in zs))

def viscous_truncation():
    """The continuum's own departure from the rendered finite answer: the Hopf-Cole velocity by modes (multipliers exp(-nu n^2 t), the
    derivative) less the ratio of the mode-wise exchange (multipliers cos(2 pi n / M)^k). Rendered."""
    t = K_VISC * A * A / (2 * NU_V); f0 = [math.exp(-PHI0_DATA(x) / (2 * NU_V)) for x in X]
    w = [cmath.exp(-2j * math.pi * n / M) for n in range(M)]
    c = [csum(f0[j] * w[(n * j) % M] for j in range(M)) / M for n in range(M)]
    freq = [n if n <= M // 2 else n - M for n in range(M)]
    def at(j, mult, deriv):
        return csum(c[n] * mult(n) * ((1j * freq[n] * 2 * math.pi / (M * A)) if deriv else 1) * w[(-n * j) % M] for n in range(M) if abs(freq[n]) < M // 2 or not deriv)
    cont = lambda n: math.exp(-NU_V * freq[n] ** 2 * t); fin = lambda n: math.cos(2 * math.pi * n / M) ** K_VISC
    out = []
    for j in range(M):
        uc = (-2 * NU_V * at(j, cont, True) / at(j, cont, False)).real
        pf = [at((j + 1) % M, fin, False).real, at((j - 1) % M, fin, False).real]
        out.append(uc - (-(NU_V / A) * math.log(pf[0] / pf[1])))
    return out

def certificate(path):
    tree = ast.parse(open(path).read())
    names = {n.id for n in ast.walk(tree) if isinstance(n, ast.Name)} | {n.attr for n in ast.walk(tree) if isinstance(n, ast.Attribute)}
    imports = {a.name for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom)) for a in n.names} | \
              {n.module for n in ast.walk(tree) if isinstance(n, ast.ImportFrom)}
    floats = [n for n in ast.walk(tree) if isinstance(n, ast.Constant) and isinstance(n.value, float)]
    banned = {'math', 'float', 'sin', 'cos', 'sqrt', 'exp', 'log', 'limit', 'derivative', 'integral', 'real', 'points', 'function'}
    return imports <= {'fractions', 'Fraction'} and not (names & banned) and not floats

GAINED = {   # what each withdrawal adds to the boundary (the construction table of the paper)
    'advection': [('the completed collection of points', 'M contents at position counts P_i = 2i+1 on a ring', ('M', 'P')),
                  ('rendered real magnitudes (data)', 'signed counts V_i at resolution Q', ('V', 'Q')),
                  ('rendered real magnitudes (speed)', 'one common displacement C:Q per stage', ('C',)),
                  ('the limit (continuum time)', 'the stage k, a count asserted with the boundary', ('k',)),
                  ('the derivative', 'nothing: the address P_i + k C/Q is read, no law is run', ())],
    'wave': [('the completed collection of points', 'M contents at fixed position counts P_i = 2i+1 on a ring', ('M', 'P')),
             ('rendered real magnitudes (displacement)', 'counts V_i at stage 0, resolution Q', ('V', 'Q')),
             ('rendered real magnitudes (rate) and the integral', 'counts V1_i at stage 1; the split replaces the integral', ('V1',)),
             ('the limit (continuum time)', 'the stage k, a count asserted with the boundary', ('k',)),
             ('the derivative', 'nothing: R_{i-k} + L_{i+k} + E_i(k) is read, no law is run', ())],
    'laplace': [('the completed collection of points', 'N contents at fixed positions between two held contents', ('N', 'P')),
                ('rendered real magnitudes (held values)', 'held counts A and B at resolution Q', ('A', 'B', 'Q')),
                ('the limit (continuation, R1)', 'nothing: no stage is asserted, and the reading is the same at every stage', ()),
                ('the derivative', 'nothing: (A(N+1-i) + Bi)/(N+1) is read, no law is run', ())],
    'heat': [('the completed collection of points', 'M contents at fixed positions on a ring', ('M', 'P')),
             ('rendered real magnitudes (data)', 'counts V_i at stage 0, resolution Q', ('V', 'Q')),
             ('rendered real magnitudes (diffusivity)', 'nothing: one stage is one exchange across every adjacency', ()),
             ('the limit (continuum time)', 'the stage k, a count asserted with the boundary', ('k',)),
             ('the integral (the heat kernel)', 'nothing: the counts of paths of k transfers replace the kernel', ()),
             ('the derivative', 'nothing: sum_d w_d V_{i+d} is read, no law is run', ())],
    'viscous': [('the completed collection of points', 'M contents at fixed positions on a ring', ('M', 'P')),
                ('rendered real magnitudes (exp(-Phi0 / 2 nu))', 'positive counts phi_i at stage 0', ('phi',)),
                ('the integral (the heat kernel)', 'nothing: the counts of paths of k transfers replace the kernel', ()),
                ('the limit (continuum time)', 'the stage k, a count asserted with the boundary', ('k',)),
                ('the derivative (u = -2 nu d/dx ln phi)', 'nothing: sigma_i = phi_{i+1}/phi_{i-1} is read; the velocity is its rendering', ())],
    'poisson': [('the completed collection of points', 'N contents at fixed positions between two held contents', ('N', 'P')),
                ('rendered real magnitudes (held values)', 'held counts A and B at resolution Q', ('A', 'B', 'Q')),
                ('rendered real magnitudes (source) and the integral', 'source counts G_i; one pass replaces the integral', ('G',)),
                ('the limit (continuation, R1)', 'nothing: no stage is asserted, and the reading is the same at every stage', ()),
                ('the derivative', 'nothing: the interior is read in one pass from A, B and G, no law is run', ())]}

T = {'advection': 0, 'wave': 3, 'laplace': 6, 'poisson': 9, 'heat': 12, 'viscous': 15}

def main():
    out = []; chk = lambda n_, ok, d='': out.append((n_, bool(ok), d))
    for core in ('wave_core.py', 'elliptic_core.py', 'exchange_core.py'):
        chk(f'{core} imports only fractions and names no continuum object, transcendental or float (syntax tree)',
            certificate(os.path.join(os.path.dirname(os.path.abspath(__file__)), core)))
    for eq, classical, bfn, read in (('advection', classical_advection, boundary_advection, read_advection),
                                     ('wave', classical_wave, boundary_wave, read_wave),
                                     ('laplace', classical_laplace, boundary_laplace, read_laplace),
                                     ('poisson', classical_poisson, boundary_poisson, read_poisson),
                                     ('heat', classical_heat, boundary_heat, read_heat),
                                     ('viscous', classical_viscous, boundary_viscous, read_viscous)):
        cref = classical(Continuum()); B = bfn(); rref = read(B)
        if eq == 'advection':
            dev = max(max(abs(float(a_) * A / 2 % (2 * math.pi) - ca % (2 * math.pi)), abs(float(v) - cv)) for (a_, v), (ca, cv) in zip(rref, cref))
        elif eq == 'heat':                                                 # the continuum's own truncation, accounted mode by mode
            raw = max(abs(float(v) - cv) for v, cv in zip(rref, cref))
            dev = max(abs(cv - float(v) - heat_truncation(x)) for v, cv, x in zip(rref, cref, X))
        elif eq == 'viscous':                                              # rendered: u = -(nu/h) ln sigma; the truncation accounted by modes
            ur = [-(NU_V / A) * math.log(float(v)) for v in rref]; tr = viscous_truncation()
            raw = max(abs(a_ - b_) for a_, b_ in zip(ur, cref)); dev = max(abs(cv - a_ - d_) for a_, cv, d_ in zip(ur, cref, tr))
        else:
            dev = max(abs(float(v) - cv) for v, cv in zip(rref, cref))
        if eq == 'viscous':
            chk(f'{eq}: nothing withdrawn: both resolutions complete, and the rendered reading differs from Hopf-Cole by exactly its exchange truncation and its derivative against the ratio',
                dev < 1e-8, f'difference {raw:.1e}; after the truncation is accounted, {dev:.1e}')
        elif eq == 'heat':
            chk(f'{eq}: nothing withdrawn: both resolutions complete, and they differ by exactly the continuum truncation exp(-n^2 t) - cos(nA)^k',
                dev < 1e-9, f'difference {raw:.1e}; after the truncation is accounted, {dev:.1e}')
        else:
            chk(f'{eq}: nothing withdrawn: both resolutions complete with the same answer', dev < 1e-9, f'largest difference {dev:.1e}')
        def row(wd):
            try: classical(Continuum(wd)); c = 'completes'
            except Withdrawn as e: c = f'fails: {e}'
            return c, read(bfn()) == rref
        print(f'Table A{T[eq] + 1} - {eq}: cumulative withdrawal')
        print(f'  {"withdrawn":40s} {"classical (the PDE as posed)":46s} reading from the boundary')
        cum = []
        for j in range(len(OBJECTS) + 1):
            c, same = row(OBJECTS[:j]); cum.append((c, same))
            lab = 'nothing withdrawn' if j == 0 else ('+ ' if j > 1 else '') + OBJECTS[j - 1]
            print(f'  {lab:40s} {c:46s} {"completes, identical answer" if same else "DIFFERS"}')
        chk(f'{eq}: cumulative: the classical resolution completes only with nothing withdrawn', cum[0][0] == 'completes' and all(c != 'completes' for c, _ in cum[1:]))
        chk(f'{eq}: cumulative: the reading completes at every row with the identical answer (exact)', all(s for _, s in cum))
        print(f'Table A{T[eq] + 2} - {eq}: single withdrawal')
        single = []
        for obj in OBJECTS:
            c, same = row([obj]); single.append((obj, c, same)); print(f'  {obj:40s} {c:46s} {"completes, identical answer" if same else "DIFFERS"}')
        chk(f'{eq}: single: each continuum object is load-bearing for the classical resolution', all(c == f'fails: {o}' for o, c, _ in single))
        chk(f'{eq}: single: the reading completes with the identical answer under every single withdrawal', all(s for _, _, s in single))
        print(f'Table A{T[eq] + 3} - {eq}: the boundary constructed by the withdrawal')
        print(f'  {"withdrawn":52s} {"added to the boundary":74s} items')
        for w_, g_, items in GAINED[eq]: print(f'  {w_:52s} {g_:74s} {", ".join(items) if items else "-"}')
        declared = {i for _, _, its in GAINED[eq] for i in its}
        B = bfn(); read(B)
        chk(f'{eq}: sufficient: the reading consumes exactly the items the withdrawal added, and nothing else', B.used == declared == set(B.keys()), ', '.join(sorted(B.used)))
        minimal = []
        for item in sorted(declared):
            Bm = bfn(); del Bm[item]
            try: read(Bm); minimal.append((item, False))
            except Exception: minimal.append((item, True))
        chk(f'{eq}: minimal: with any one item removed the reading cannot complete', all(m for _, m in minimal), ', '.join(f'{i}' for i, _ in minimal))
        def perturbed(item):
            Bp = bfn(); v = dict.__getitem__(Bp, item)
            if item in ('M', 'N'): Bp[item] = v - 1
            elif item in ('Q', 'C', 'k', 'A', 'B'): Bp[item] = v + 1
            elif item == 'P': Bp['P'] = [p + 2 for p in v]
            else: Bp[item] = [v[0] + 1] + list(v[1:])
            try: return read(Bp) != rref
            except Exception: return True
        dep = {item for item in declared if perturbed(item)}
        expect = declared if eq == 'advection' else declared - {'P'}
        where = {'wave': 'the ring of contents', 'heat': 'the ring of contents', 'viscous': 'the ring of contents', 'laplace': 'the order of contents between the held ends', 'poisson': 'the order of contents between the held ends'}
        chk(f'{eq}: the answer depends on every item it reads' + ('' if eq == 'advection' else f' except the position values, which enter only as {where[eq]}'),
            dep == expect, ', '.join(sorted(dep)))
    # fault: a resolution that secretly reaches for a withdrawn object must fail at that reach
    def cheating(C):
        C.integral(W1, 0.0, 1.0); return read_wave(boundary_wave())
    try: cheating(Continuum(['the limit (continuation, R1)'])); caught = False
    except Withdrawn: caught = True
    chk('fault caught: a reading that reaches for the integral fails at that reach', caught)
    n = sum(o for _, o, _ in out)
    print(f'\nTable A19 - outputs and verdicts. {"All" if n == len(out) else n} of {len(out)} checks pass.')
    for n_, ok, d in out: print(('  [PASS] ' if ok else '  [FAIL] ') + n_ + (f'  ({d})' if d else ''))
    sys.exit(0 if n == len(out) else 1)

if __name__ == '__main__':
    main()

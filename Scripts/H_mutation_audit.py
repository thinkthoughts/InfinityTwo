"""Supplement, Appendix H - mutation audit of Appendices A to G and J.
A protocol that cannot fail establishes nothing. Each fault below is a plausible implementation error, injected into
a copy of the archive one at a time (a source replacement that must match exactly once); the named protocols are run
on the copy and at least one must exit non-zero. Also: every protocol refuses an empty workload, and every log is
byte-identical across hash seeds. Standard library only."""
import os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
FILES = ['wave_core.py', 'elliptic_core.py', 'exchange_core.py', 'classical.py', 'A_withdrawal.py', 'B_advection.py', 'C_wave.py', 'D_elliptic.py', 'E_heat.py', 'F_viscous.py', 'G_challenge.py', 'J_worked_examples.py']
PROT = {'A': 'A_withdrawal.py', 'B': 'B_advection.py', 'C': 'C_wave.py', 'D': 'D_elliptic.py', 'E': 'E_heat.py', 'F': 'F_viscous.py', 'G': 'G_challenge.py', 'J': 'J_worked_examples.py'}

FAULTS = [
 ('the rate enters the split with the wrong sign', 'wave_core.py',
  '- 2 * (v1[i] - v[i])', '+ 2 * (v1[i] - v[i])', ['C']),
 ('the chain means left in the counts in each direction', 'wave_core.py',
  'v = [V[i] - (a0 if i % 2 == 0 else b0) for i in range(M)]', 'v = list(V)', ['C']),
 ('the two halves of the single chain not tied (odd M)', 'wave_core.py',
  'Delta = [Delta[j] - d if j % 2 else Delta[j] for j in range(M)]', 'Delta = Delta[:M]', ['C']),
 ('both counts read from the same direction of transfer', 'wave_core.py',
  'out.append(R[(i - k) % M] + L[(i + k) % M]', 'out.append(R[(i - k) % M] + L[(i - k) % M]', ['C']),
 ('the half dropped from R', 'wave_core.py',
  'R = [(v[i] + Delta[i]) / 2 for i in range(M)]', 'R = [(v[i] + Delta[i]) for i in range(M)]', ['C']),
 ('the alternating edge part read without its sign per stage', 'wave_core.py',
  '* (1 if k % 2 == 0 else -1)', '* 1', ['C']),
 ('the rate at the uniform edge dropped', 'wave_core.py',
  'return m0 + k * (m1 - m0),', 'return m0,', ['C']),
 ('the capacity bound omits the rate at the uniform edge', 'wave_core.py',
  'abs(m0) + k * abs(m1 - m0) + abs(c0)', 'abs(m0) + abs(c0)', ['C']),
 ('the split charged one operation short', 'wave_core.py',
  'Delta[i + 1] = Delta[i - 1] + term; ops += 7', 'Delta[i + 1] = Delta[i - 1] + term; ops += 6', ['C']),
 ('the substrate bound loosened', 'wave_core.py',
  'return d * d <= 2 * lo', 'return d * d <= 3 * lo', ['C', 'B']),
 ('the Fibonacci brackets placed on the wrong sides of s', 'wave_core.py',
  '- c[j + 1] ** 2 < 0:', '- c[j + 1] ** 2 > 0:', ['C', 'B']),
 ('the displacement misread (Q + 1)', 'wave_core.py',
  'd = Fraction(C, Q) * k; ops = 2', 'd = Fraction(C, Q + 1) * k; ops = 2', ['B', 'A']),
 ('each count carried by the neighbouring content', 'wave_core.py',
  'out.append(((P[i] + d) % (2 * M), V[i])); ops += 2', 'out.append(((P[i] + d) % (2 * M), V[(i + 1) % M])); ops += 2', ['B']),
 ('a continuum object enters the core', 'wave_core.py',
  'from fractions import Fraction', 'from fractions import Fraction\nimport math', ['A']),
 ('the source enters the held-ends reading with the wrong sign', 'elliptic_core.py',
  'u.append(u[-1] + d); d -= g', 'u.append(u[-1] + d); d += g', ['D', 'A']),
 ('the first step set without the source', 'elliptic_core.py',
  'd = (B - A + T) / (N + 1); ops += 3', 'd = (B - A) / (N + 1); ops += 3', ['D', 'A']),
 ('the source accumulated once, not twice', 'elliptic_core.py',
  'S += g; T += S; ops += 2', 'S += g; T += g; ops += 2', ['D', 'A']),
 ('the separation of the held ends counted as N', 'elliptic_core.py',
  'd = Fraction(B - A) / (N + 1); ops = 2', 'd = Fraction(B - A) / N; ops = 2', ['D', 'A']),
 ('the held-ends capacity bound omits the source', 'elliptic_core.py',
  ' + Fraction(g) * (N + 1) ** 2 / 8', '', ['D']),
 ('the held-ends reading charged one operation short per content', 'elliptic_core.py',
  'u.append(u[-1] + d); d -= g; ops += 2', 'u.append(u[-1] + d); d -= g; ops += 1', ['D']),
 ('a continuum object enters the held-ends core', 'elliptic_core.py',
  'from fractions import Fraction', 'from fractions import Fraction\nimport math', ['A']),
 ('the count divided unequally (both halves sent the same way)', 'exchange_core.py',
  'w[d] * (V[(i + d) % M] + V[(i - d) % M])', 'w[d] * (V[(i + d) % M] + V[(i + d) % M])', ['E', 'A']),
 ('paths counted in one direction only', 'exchange_core.py',
  'c[(k - 2 * j) % M] += b; ops += 1', 'ops += 1', ['E', 'A']),
 ('the path counts off by one in the recurrence', 'exchange_core.py',
  'b = b * (k - j) // (j + 1); ops += 3', 'b = b * (k - j) // (j + 2); ops += 3', ['E', 'A']),
 ('the exchange reading charged too little per content', 'exchange_core.py',
  'ops += M * (len(singles) + 2 * len(pairs) + terms - 1)', 'ops += M * (len(singles) + len(pairs) + terms - 1)', ['E']),
 ('the viscous ratio taken across one adjacency (two parity chains)', 'exchange_core.py',
  'phi[(i + 1) % M] / phi[(i - 1) % M] for i in range(M)], ops + M', 'phi[(i + 1) % M] / phi[i] for i in range(M)], ops + M', ['F', 'A']),
 ('the viscous ratio inverted', 'exchange_core.py',
  'phi[(i + 1) % M] / phi[(i - 1) % M] for i in range(M)], ops + M', 'phi[(i - 1) % M] / phi[(i + 1) % M] for i in range(M)], ops + M', ['F', 'A']),
 ('the viscous ratio charged no division', 'exchange_core.py',
  'for i in range(M)], ops + M', 'for i in range(M)], ops', ['F']),
 ('the guard on positive counts dropped', 'exchange_core.py',
  'if any(p <= 0 for p in phi0):', 'if False:', ['F']),
 ('a continuum object enters the exchange core', 'exchange_core.py',
  'from fractions import Fraction', 'from fractions import Fraction\nimport math', ['A']),
 ('the classical module borrows the core', 'classical.py',
  'import math', 'import math\nimport wave_core', ['C']),
 ('upwind takes the downwind difference', 'classical.py',
  'u = [u[i] - nu * (u[i] - u[i - 1]) for i in range(M)]', 'u = [u[i] - nu * (u[(i + 1) % M] - u[i]) for i in range(M)]', ['B']),
 ('the classical tridiagonal solver drops a held end', 'classical.py',
  'd = list(G); d[0] += A; d[-1] += B; ops.n += 2', 'd = list(G); d[0] += A; ops.n += 2', ['D']),
 ('the classical held source loses its factor 2', 'classical.py',
  'return math.sin(x) * 2 * (1 - math.cos(h))', 'return math.sin(x) * (1 - math.cos(h))', ['D']),
 ('FTCS at r = 1/2 averages one neighbour twice', 'classical.py',
  'u = [(u[i - 1] + u[(i + 1) % M]) / 2 for i in range(M)]; ops.n += 2 * M', 'u = [(u[i - 1] + u[i - 1]) / 2 for i in range(M)]; ops.n += 2 * M', ['E']),
 ('Crank-Nicolson drops the Sherman-Morrison correction', 'classical.py',
  'u = [y[i] - f * z[i] for i in range(M)]; ops.n += 2 * M', 'u = list(y); ops.n += 2 * M', ['E']),
 ('the Hopf-Cole velocity with the wrong sign', 'classical.py',
  'U.append(-2 * nu * px / p)', 'U.append(2 * nu * px / p)', ['F']),
 ('the classical viscous scheme transports the wrong way', 'classical.py',
  'u = [u[i] - a * (q[(i + 1) % M] - q[i - 1]) + b *', 'u = [u[i] + a * (q[(i + 1) % M] - q[i - 1]) + b *', ['F']),
 ('the inviscid reference loses its time', 'classical.py',
  'xi -= (xi + t * u0(xi) - x) / (1 + t * (math.cos(xi) + math.cos(2 * xi + 0.4)))', 'xi -= (xi - x)', ['F']),
 ('leapfrog with the prior level added', 'classical.py',
  'up, u = u, [2 * u[i] - up[i] + s * ', 'up, u = u, [2 * u[i] + up[i] + s * ', ['C']),
 ('the classical advection takes its data without the continuum', 'A_withdrawal.py',
  'c = C.real(1.0); u0 = C.function(U0); t = C.real(K_ADV * A / 2)', 'c = 1.0; u0 = U0; t = K_ADV * A / 2', ['A']),
 ('the construction table omits an item the reading consumes', 'A_withdrawal.py',
  "'one common displacement C:Q per stage', ('C',))", "'one common displacement C:Q per stage', ())", ['A']),
 ('the classical Poisson resolution swaps the halves of its Green function', 'A_withdrawal.py',
  'C.integral(lambda y: y * (l - x) / l * f(y), 0.0, x)', 'C.integral(lambda y: x * (l - y) / l * f(y), 0.0, x)', ['A']),
 ('the classical heat kernel loses its normalization', 'A_withdrawal.py',
  '/ math.sqrt(4 * math.pi * kappa * tt)', '/ math.sqrt(2 * math.pi * kappa * tt)', ['A']),
 ('the classical Hopf-Cole resolution renders the velocity with the wrong sign', 'A_withdrawal.py',
  'return [-2 * nu * C.derivative(lambda xx: phi(xx, t), x) / phi(x, t) for x in X]', 'return [2 * nu * C.derivative(lambda xx: phi(xx, t), x) / phi(x, t) for x in X]', ['A']),
 ('the independent advection route misreads the resolution', 'B_advection.py',
  'step = F(C, Q) / k_den', 'step = F(C, Q + 1) / k_den', ['B']),
 ('the independent wave route adds the prior stage', 'C_wave.py',
  'up, u = u, [u[(i + 1) % M] + u[(i - 1) % M] - up[i] for i in range(M)]; seq.append(u)',
  'up, u = u, [u[(i + 1) % M] + u[(i - 1) % M] + up[i] for i in range(M)]; seq.append(u)', ['C']),
 ('the independent elimination route drops a held end', 'D_elliptic.py',
  'd = [F(g) for g in G]; d[0] += A; d[-1] += B', 'd = [F(g) for g in G]; d[0] += A', ['D']),
 ('the no-stage route adds the prior stage', 'D_elliptic.py',
  'c[i + 1] + c[i - 1] + G[i - 1] - p[i]', 'c[i + 1] + c[i - 1] + G[i - 1] + p[i]', ['D']),
 ('the independent exchange route sends both halves one way', 'E_heat.py',
  'nxt[(i + 1) % M] += half; nxt[(i - 1) % M] += half', 'nxt[(i + 1) % M] += half; nxt[(i + 1) % M] += half', ['E']),
 ('the independent viscous route takes the ratio inverted', 'F_viscous.py',
  'seq.append([u[(i + 1) % M] / u[(i - 1) % M] for i in range(M)])', 'seq.append([u[(i - 1) % M] / u[(i + 1) % M] for i in range(M)])', ['F']),
 ('the challenge misreads the Courant number the boundary forces', 'G_challenge.py',
  "upwind, [F(1, 4), F(1, 2), F(3, 4), F(1)], F(1)),", "upwind, [F(1, 4), F(1, 2), F(3, 4), F(1)], F(1, 2)),", ['G']),
 ('the Chebyshev recurrence loses its factor 2', 'G_challenge.py',
  'T.append([2 * a for a in [0] + T[-1]])', 'T.append([a for a in [0] + T[-1]])', ['G']),
 ('the stage matrix raised one power short', 'G_challenge.py',
  'Pk = matpow(S, k - 1)', 'Pk = matpow(S, k - 2)', ['G']),
 ('the path enumeration reads one content off', 'G_challenge.py',
  'for i in range(M): acc[i] += V[(i - d) % M]', 'for i in range(M): acc[i] += V[(i - d - 1) % M]', ['G']),
 ('the energy identity loses its half', 'G_challenge.py',
  'sum((e[i + 1] - e[i]) ** 2 for i in range(N + 1)) / 2: return None', 'sum((e[i + 1] - e[i]) ** 2 for i in range(N + 1)): return None', ['G']),
 ('the ledger recorder refuses instead of recording', 'G_challenge.py',
  'def _need(self, obj): self.reached.add(obj)', 'def _need(self, obj): raise AW.Withdrawn(obj)', ['G']),
 ('the worked advection example takes its independent route in the reversed direction', 'J_worked_examples.py',
  'for _ in range(k): pos = [(x + sign * F(C, Q)) % (2 * M) for x in pos]', 'for _ in range(k): pos = [(x - sign * F(C, Q)) % (2 * M) for x in pos]', ['J']),
 ('the worked wave example steps with the prior stage added', 'J_worked_examples.py',
  'u[(i + 1) % M] + u[(i - 1) % M] - prior[i] for i in range(M)]', 'u[(i + 1) % M] + u[(i - 1) % M] + prior[i] for i in range(M)]', ['J']),
 ('the worked held-ends elimination loses a held end', 'J_worked_examples.py',
  'd = [F(g) for g in G]; d[0] += A\n', 'd = [F(g) for g in G]\n', ['J']),
 ('the worked heat example enumerates its paths one content off', 'J_worked_examples.py',
  'for i in range(M): acc[i] += V[(i - d) % M]', 'for i in range(M): acc[i] += V[(i - d - 1) % M]', ['J']),
 ('the worked viscous relation loses its exchange factor', 'J_worked_examples.py',
  'return [F(s[(i - 1) % M]) * (1 + s[(i + 1) % M]) / (1 + s[(i - 1) % M]) for i in range(M)]', 'return [F(s[(i - 1) % M]) for i in range(M)]', ['J']),
 ('a stated count of the worked Poisson example altered', 'J_worked_examples.py',
  'steps=[3, 1, 1, 3], reading=[0, 3, 4, 5, 8]', 'steps=[3, 1, 1, 3], reading=[0, 3, 4, 6, 8]', ['J']),
 ('a stated count of the worked wave example altered', 'J_worked_examples.py',
  'stage3=[0, 0, 0, 6, 0, 0]', 'stage3=[0, 0, 6, 0, 0, 0]', ['J']),
 ('the uniform chain mean left out of the wave reading', 'wave_core.py',
  '+ m + (c if i % 2 == 0 else -c)); ops += 7', '+ (c if i % 2 == 0 else -c)); ops += 7', ['J', 'C']),
]
EMPTY = [('A', 'A_withdrawal.py', 'M, Q = 64, 10 ** 12', 'M, Q = 0, 10 ** 12'),
         ('B', 'B_advection.py', 'for _ in range(150):', 'for _ in range(0):'),
         ('C', 'C_wave.py', 'for _ in range(200):', 'for _ in range(0):'),
         ('D', 'D_elliptic.py', 'for _ in range(300):', 'for _ in range(0):'),
         ('E', 'E_heat.py', 'for _ in range(120):', 'for _ in range(0):'),
         ('F', 'F_viscous.py', 'for _ in range(100):', 'for _ in range(0):'),
         ('G', 'G_challenge.py', "for case, builder in (('advection', advection_moves),", "for case, builder in () and (('advection', advection_moves),"),
         ('J', 'J_worked_examples.py', 'for run in EXAMPLES:', 'for run in ():')]

def copy_archive():
    d = tempfile.mkdtemp(prefix='supp_mut_')
    for f in FILES: shutil.copy(os.path.join(HERE, f), d)
    return d

def run(d, script, env=None):
    e = dict(os.environ); e.update(env or {})
    try:
        p = subprocess.run([sys.executable, '-I', script], cwd=d, capture_output=True, text=True, timeout=900, env=e)
        return p.returncode, p.stdout
    except subprocess.TimeoutExpired:
        return 99, 'timeout'

def detected(rc, out):
    """A fault is detected when a check other than the protocol's own injected-fault section fails, or the protocol stops
    before its verdicts. A protocol whose own fault anchor was overwritten by the injected fault detects nothing by that."""
    if rc in (0, 99): return False
    failed = [l for l in out.splitlines() if l.startswith('  [FAIL] ')]
    return any(' fault caught: ' not in l for l in failed) or 'checks pass.' not in out

def mutate(d, fname, old, new):
    path = os.path.join(d, fname); s = open(path).read()
    if s.count(old) != 1: return False
    open(path, 'w').write(s.replace(old, new)); return True

def main():
    out = []; chk = lambda n, o, dd='': out.append((n, bool(o), dd))
    base = copy_archive()
    for k, s in PROT.items():
        rc, _ = run(base, s); chk(f'baseline: protocol {k} passes unmutated', rc == 0)
    print('Table H1 - injected faults')
    caught = 0
    for i, (desc, fname, old, new, prots) in enumerate(FAULTS, 1):
        d = copy_archive(); applied = mutate(d, fname, old, new)
        runs = {p: run(d, PROT[p]) for p in prots} if applied else {}; res = {p: rc for p, (rc, _) in runs.items()}
        hit = applied and any(detected(rc, o) for rc, o in runs.values()); caught += hit
        print(f'  F.{i:02d} {desc:62s} {fname:18s} ' + ' '.join(f'{p}:{"FAIL" if rc else "pass"}' for p, rc in res.items())
              + ('  -> caught' if hit else ('  -> NOT APPLIED' if not applied else '  -> MISSED')))
        sys.stdout.flush(); shutil.rmtree(d)
    chk('every injected fault is caught by a named protocol', caught == len(FAULTS), f'{caught} of {len(FAULTS)}')
    print('Table H2 - empty workload')
    for p, fname, old, new in EMPTY:
        d = copy_archive(); applied = mutate(d, fname, old, new); rc = run(d, PROT[p])[0] if applied else 0
        chk(f'protocol {p} refuses an empty workload (exits non-zero)', applied and rc != 0); shutil.rmtree(d)
    print('Table H3 - reproducibility')
    for k, s in PROT.items():
        logs = [run(base, s, {'PYTHONHASHSEED': h})[1] for h in ('0', '1', 'random')]
        chk(f'protocol {k}: log byte-identical across hash seeds 0, 1, random', logs[0] == logs[1] == logs[2] and len(logs[0]) > 0)
    shutil.rmtree(base)
    n = sum(o for _, o, _ in out)
    print(f'Table H4 - verdicts. {"All" if n == len(out) else n} of {len(out)} checks pass.')
    for nme, ok, dd in out: print(('  [PASS] ' if ok else '  [FAIL] ') + nme + (f'  ({dd})' if dd else ''))
    sys.exit(0 if n == len(out) else 1)

if __name__ == '__main__':
    main()

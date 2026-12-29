"""RLT-RL-004B loader. Builds one namespace holding the frozen 004A methods, the 004B representations and transfer
methods (reps.py) and the published functions, plain (MEASURED) or rewritten through the 004A meter (MODEL).

The 004A meter (RLT-RL-004A/tools/meter.py) is imported read-only after its SHA-256 is checked; 004B extends it by
subclassing only: a DISCOVER phase, and rational `%` decomposed into charged integer operations (needed by the
published advection reading). No 004A file is written; bytecode writing is disabled before any import."""
import ast, hashlib, os, sys, types
sys.dont_write_bytecode = True
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
B4 = os.path.dirname(HERE)
ROOT = os.path.dirname(B4)
A4T = os.path.join(ROOT, 'RLT-RL-004A', 'tools')

A4_TOOLS = {
    'meter.py': None, 'methods.py': '95678529454a10dfdb8dbbe86e14ed10a87e1b1a9c57e493d86c460eaaa0d880',
    'child.py': None, 'load.py': None, 'o3.c': None,
}
PINNED = {
    'exchange_core.upstream.py': '2dd8be5984e1e8e48d2b849f277979e26ecc09202f31f4846f9c063cc03fbadb',
    'exchange_core.base.py': 'e4cf0f2722904e12b7d1c48e5220462544bf497bf7acb219a8da7be4a8f992b2',
    'wave_core.upstream.py': '6366b32e2e4ce143556f6233f87f2e144431ada5901cef71e7ff23782c326ef5',
    'wave_core.base.py': '0e002ccbc84ad21759dd40a39ceb46ae20089e4a31357265bb1ae1288e09af25',
    'elliptic_core.py': 'f6dfa2f62f24e696b5cdce3489410d871aac820418ba4ac3b0b29b254d9c18ff',
    'A_withdrawal.py': 'ab2820bbc0b951c88d99017191e30e69d4433125f5e3a0594dbd02c6114301d2',
}


class PinError(Exception): pass


def _sha(path): return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def a4_manifest():
    """{relative path: sha256} from the sealed 004A manifest; every 004A file read is checked against it."""
    out = {}
    for ln in open(os.path.join(ROOT, 'RLT-RL-004A', 'SHA256SUMS')):
        h, p = ln.split(); out[p[2:] if p.startswith('./') else p] = h
    return out


_A4 = a4_manifest()


def a4_path(rel):
    p = os.path.join(ROOT, 'RLT-RL-004A', rel)
    if _sha(p) != _A4[rel]:
        raise PinError('004A file differs from its seal: ' + rel)
    return p


if _sha(a4_path('tools/methods.py')) != A4_TOOLS['methods.py']:
    raise PinError('methods.py')
a4_path('tools/meter.py'); a4_path('tools/child.py'); a4_path('tools/load.py')
sys.path.insert(0, A4T)
import meter as MT                      # 004A, byte-verified above
sys.path.remove(A4T)


def pinned(name):
    data = open(os.path.join(B4, 'pinned', name), 'rb').read()
    if hashlib.sha256(data).hexdigest() != PINNED[name]:
        raise PinError(name)
    return data.decode()


PHASES = ('DISCOVER', 'COLD', 'CACHE', 'INSTANTIATE', 'NONE')


class Meter4B(MT.Meter):
    def __init__(self, gcd_charge=True):
        super().__init__(gcd_charge)
        self.charge['DISCOVER'] = [0, 0, 0]

    def phase(self, p):
        if p not in PHASES: raise ValueError(p)
        self.ph = p

    def bin(self, op, a, b):
        if op == 'Mod' and MT.isnum(a) and MT.isnum(b) and not (MT.isint(a) and MT.isint(b)):
            (na, da), (nb, db) = self._parts(a), self._parts(b)
            if self.icmp('Eq', nb, 0): raise ZeroDivisionError('Fraction modulo by zero')
            q = self.i2('FloorDiv', self.i2('Mult', na, db), self.i2('Mult', da, nb))   # CPython: floor(a / b)
            r = self.radd(a, self.rmul(b, q), sub=True)
            return r if type(r) is Fraction else Fraction(r)
        return super().bin(op, a, b)


class Timer:
    def __init__(self):
        import time
        self.t = time
    def begin(self):
        self.acc = {p: [0, 0] for p in PHASES}; self.cur = 'NONE'; self.c0 = self.t.process_time_ns(); self.w0 = self.t.perf_counter_ns()
    def phase(self, p):
        c, w = self.t.process_time_ns(), self.t.perf_counter_ns()
        a = self.acc[self.cur]; a[0] += c - self.c0; a[1] += w - self.w0
        self.cur, self.c0, self.w0 = p, c, w
    def end(self):
        self.phase('NONE'); return self.acc


TAKE = {
    'exchange_core': ('path_weights', 'heat_read', 'viscous_read'),
    'wave_core': ('advect_read', '_chain_means', 'wave_split', '_edge', 'wave_read'),
    'elliptic_core': ('held_read',),
    'A_withdrawal': ('Boundary', 'read_heat'),
}


def sources(xc='upstream', wc='base'):
    return {'methods': open(a4_path('tools/methods.py')).read(),
            'reps': open(os.path.join(HERE, 'reps.py')).read(),
            'exchange_core': pinned('exchange_core.%s.py' % xc),
            'wave_core': pinned('wave_core.%s.py' % wc),
            'elliptic_core': pinned('elliptic_core.py'),
            'A_withdrawal': pinned('A_withdrawal.py')}


def nodes(srcs):
    out = []
    for key, src in srcs.items():
        for n in ast.parse(src).body:
            if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and (key in ('methods', 'reps') or n.name in TAKE[key]):
                out.append(n)
    return out


def apply_mutant(srcs, mutant):
    srcs = dict(srcs)
    for key, anchor, repl in mutant or ():
        if srcs[key].count(anchor) != 1: raise PinError('mutant anchor count %s' % key)
        srcs[key] = srcs[key].replace(anchor, repl)
    return srcs


def build(mode, meter=None, timer=None, xc='upstream', wc='base', mutant=None):
    srcs = apply_mutant(sources(xc, wc), mutant)
    nd = nodes(srcs); names = {n.name for n in nd}
    lint = []
    if mode == 'model':
        mod, lint = MT.instrument(nd, names)
        code = compile(mod, '<rlt-rl-004b:model>', 'exec')
    else:
        code = compile(ast.fix_missing_locations(ast.Module(body=nd, type_ignores=[])), '<rlt-rl-004b:plain>', 'exec')
    ns = {'__builtins__': __builtins__}
    if mode == 'model':
        ns.update(_rlt_meter=meter, Fraction=meter.Fraction, F=meter.Fraction, phase=meter.phase, freeze=meter.freeze)
    else:
        ns.update(Fraction=Fraction, F=Fraction, phase=(timer.phase if timer else (lambda p: None)), freeze=(lambda x: x))
    author = []
    xcns = types.SimpleNamespace(); ns['XC'] = xcns
    exec(code, ns)
    inner = ns['heat_read']
    def heat_read_recorded(V, k):
        u, ops = inner(V, k); author.append(ops); return u, ops
    xcns.heat_read = heat_read_recorded
    if mode == 'model':
        codes = set()
        for nm in names:
            obj = ns[nm]
            fns = [obj] if isinstance(obj, types.FunctionType) else [v for v in vars(obj).values() if isinstance(v, types.FunctionType)]
            for f in fns: codes |= MT.code_objects(f.__code__)
        meter.codes = codes
    return ns, lint, author

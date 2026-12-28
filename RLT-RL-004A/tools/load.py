"""Builds the methods' namespace, plain (MEASURED) or rewritten through the meter (MODEL), from byte-verified sources."""
import ast, hashlib, os, types
from fractions import Fraction
import meter as MT

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PINNED = {
    'exchange_core.upstream.py': '2dd8be5984e1e8e48d2b849f277979e26ecc09202f31f4846f9c063cc03fbadb',
    'exchange_core.base.py': 'e4cf0f2722904e12b7d1c48e5220462544bf497bf7acb219a8da7be4a8f992b2',
    'A_withdrawal.upstream.py': 'ab2820bbc0b951c88d99017191e30e69d4433125f5e3a0594dbd02c6114301d2',
}


class PinError(Exception): pass
class MutantAnchorError(Exception): pass


def pinned(name):
    data = open(os.path.join(ROOT, 'pinned', name), 'rb').read()
    if hashlib.sha256(data).hexdigest() != PINNED[name]:
        raise PinError(name)
    return data.decode()


def sources(xc='upstream'):
    return {'methods': open(os.path.join(HERE, 'methods.py')).read(),
            'exchange_core': pinned('exchange_core.%s.py' % xc),
            'A_withdrawal': pinned('A_withdrawal.upstream.py')}


TAKE = {'exchange_core': ('path_weights', 'heat_read'), 'A_withdrawal': ('Boundary', 'read_heat')}


def apply_mutant(srcs, mutant):
    srcs = dict(srcs)
    for key, anchor, repl in mutant or ():
        n = srcs[key].count(anchor)
        if n != 1:
            raise MutantAnchorError('%s: anchor occurs %d times: %r' % (key, n, anchor[:60]))
        srcs[key] = srcs[key].replace(anchor, repl)
    return srcs


def nodes(srcs):
    out = []
    for key, src in srcs.items():
        tree = ast.parse(src)
        for n in tree.body:
            if isinstance(n, (ast.FunctionDef, ast.ClassDef)) and (key == 'methods' or n.name in TAKE[key]):
                out.append(n)
    return out


class Timer:
    """MEASURED phase timing: process CPU and wall, accumulated per phase of the current request."""
    def __init__(self):
        import time
        self.t = time; self.cur = None; self.acc = None
    def begin(self):
        self.acc = {p: [0, 0] for p in MT.PHASES}; self.cur = 'NONE'; self.c0 = self.t.process_time_ns(); self.w0 = self.t.perf_counter_ns()
    def phase(self, p):
        c, w = self.t.process_time_ns(), self.t.perf_counter_ns()
        a = self.acc[self.cur]; a[0] += c - self.c0; a[1] += w - self.w0
        self.cur, self.c0, self.w0 = p, c, w
    def end(self):
        self.phase('NONE'); return self.acc


def build(mode, meter=None, timer=None, mutant=None, xc='upstream'):
    srcs = apply_mutant(sources(xc), mutant)
    nd = nodes(srcs)
    names = {n.name for n in nd}
    lint = []
    if mode == 'model':
        mod, lint = MT.instrument(nd, names)
        code = compile(mod, '<rlt-rl-004a:model>', 'exec')
    else:
        code = compile(ast.fix_missing_locations(ast.Module(body=nd, type_ignores=[])), '<rlt-rl-004a:measured>', 'exec')
    ns = {'__builtins__': __builtins__}
    author = []
    if mode == 'model':
        ns.update(_rlt_meter=meter, Fraction=meter.Fraction, phase=meter.phase, freeze=meter.freeze,
                  pause=lambda: setattr(meter, 'paused', meter.paused + 1),
                  resume=lambda: setattr(meter, 'paused', meter.paused - 1))
    else:
        ns.update(Fraction=Fraction, phase=(timer.phase if timer else (lambda p: None)), freeze=(lambda x: x),
                  pause=lambda: None, resume=lambda: None)
    xcns = types.SimpleNamespace()
    ns['XC'] = xcns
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


def lint_report():
    """P-10: the unmutated sources rewrite with no finding, and no method pauses the meter."""
    srcs = sources()
    _, lint = MT.instrument(nodes(srcs), {n.name for n in nodes(srcs)})
    tree = ast.parse(srcs['methods'])
    bad = [n.id for n in ast.walk(tree) if isinstance(n, ast.Name) and n.id in ('pause', 'resume', '_rlt_meter')]
    return lint + ['methods.py names %s' % b for b in bad]

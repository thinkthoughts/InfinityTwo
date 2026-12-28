"""RLT-RL-004A instrument: source-level cost meter (MODEL-UNIT, MODEL-LOG, MODEL-WORD) and storage snapshots.

Every method, the published reading included, is compiled from its source through the same AST rewrite:
  * every arithmetic operator, comparison and numeric truth test becomes a call into the meter;
  * rational arithmetic is decomposed into the integer operations CPython 3.13's `fractions` performs, each charged;
  * sequence repetition, concatenation, slicing and list() copies are charged one MODEL-UNIT per element;
  * a storage snapshot is taken after every top-level statement of every instrumented function, and before each return.
Statements that only maintain the author's own operation counter (and names used only by such statements) are run
unmetered: they are bookkeeping of the AUTHOR-CHARGED label, not part of the computation.
The meter never computes a value it does not also return: every metered result is produced by the decomposition itself.
"""
import ast, math, operator, sys
from fractions import Fraction

_FROM = getattr(Fraction, '_from_coprime_ints', None)
def _mk(n, d):                                        # n/d already in lowest terms with d > 0
    return _FROM(n, d) if _FROM else Fraction(n, d)

def ell(x):
    """Cook-Reckhow length of an integer: max(1, ceil(log2(|x| + 1))) = max(1, bit length of |x|)."""
    b = (x if x >= 0 else -x).bit_length()
    return b if b > 1 else 1

INT_OPS = {'Add': operator.add, 'Sub': operator.sub, 'Mult': operator.mul, 'FloorDiv': operator.floordiv,
           'Mod': operator.mod, 'LShift': operator.lshift, 'RShift': operator.rshift, 'BitAnd': operator.and_,
           'BitOr': operator.or_, 'BitXor': operator.xor}
CMP_OPS = {'Eq': operator.eq, 'NotEq': operator.ne, 'Lt': operator.lt, 'LtE': operator.le, 'Gt': operator.gt, 'GtE': operator.ge}
PHASES = ('COLD', 'CACHE', 'INSTANTIATE', 'NONE')

def isint(x): return type(x) is int or type(x) is bool
def isnum(x): return isint(x) or type(x) is Fraction


class Meter:
    def __init__(self, gcd_charge=True):
        self.gcd_charge = gcd_charge
        self.ph = 'NONE'
        self.charge = {p: [0, 0, 0] for p in PHASES}     # phase -> [MODEL-UNIT, MODEL-LOG, MODEL-WORD]
        self.kinds = {}
        self.cum_alloc_bits = 0
        self.peak_live_bits = 0
        self.gcd_events = 0                              # every gcd performed, charged or not (control N-8)
        self.paused = 0
        self.frozen = {}
        self.codes = set()
        self.exclude = set()                             # ids of input containers, never counted as intermediate
        self.stop = None

    # ---------------- charging ----------------
    def ch(self, kind, la, lb, res_bits):
        if self.paused:
            return
        c = self.charge[self.ph]
        c[0] += 1; c[1] += la + lb; c[2] += -(-(la if la > lb else lb) // 64)
        self.kinds[kind] = self.kinds.get(kind, 0) + 1
        self.cum_alloc_bits += res_bits

    def i2(self, op, a, b):                              # one charged integer operation
        r = INT_OPS[op](a, b)
        self.ch(op, ell(a), ell(b), ell(r))
        return r

    def icmp(self, op, a, b):
        r = CMP_OPS[op](a, b)
        self.ch('Cmp', ell(a), ell(b), 1)
        return r

    def gcd(self, a, b):
        self.gcd_events += 1
        r = math.gcd(a, b)
        if self.gcd_charge:
            self.ch('gcd', ell(a), ell(b), ell(r))
        return r

    # ---------------- rational arithmetic: CPython 3.13 fractions, operation by operation ----------------
    def _parts(self, x):
        return (x.numerator, x.denominator) if type(x) is Fraction else (x, 1)

    def radd(self, a, b, sub=False):
        (na, da), (nb, db) = self._parts(a), self._parts(b)
        pm = 'Sub' if sub else 'Add'
        g = self.gcd(da, db)
        if self.icmp('Eq', g, 1):
            return _mk(self.i2(pm, self.i2('Mult', na, db), self.i2('Mult', da, nb)), self.i2('Mult', da, db))
        s = self.i2('FloorDiv', da, g)
        t = self.i2(pm, self.i2('Mult', na, self.i2('FloorDiv', db, g)), self.i2('Mult', nb, s))
        g2 = self.gcd(t, g)
        if self.icmp('Eq', g2, 1):
            return _mk(t, self.i2('Mult', s, db))
        return _mk(self.i2('FloorDiv', t, g2), self.i2('Mult', s, self.i2('FloorDiv', db, g2)))

    def rmul(self, a, b):
        (na, da), (nb, db) = self._parts(a), self._parts(b)
        g1 = self.gcd(na, db)
        if self.icmp('Gt', g1, 1):
            na = self.i2('FloorDiv', na, g1); db = self.i2('FloorDiv', db, g1)
        g2 = self.gcd(nb, da)
        if self.icmp('Gt', g2, 1):
            nb = self.i2('FloorDiv', nb, g2); da = self.i2('FloorDiv', da, g2)
        return _mk(self.i2('Mult', na, nb), self.i2('Mult', db, da))

    def rdiv(self, a, b):
        (na, da), (nb, db) = self._parts(a), self._parts(b)
        if self.icmp('Eq', nb, 0):
            raise ZeroDivisionError('Fraction division by zero')
        g1 = self.gcd(na, nb)
        if self.icmp('Gt', g1, 1):
            na = self.i2('FloorDiv', na, g1); nb = self.i2('FloorDiv', nb, g1)
        g2 = self.gcd(db, da)
        if self.icmp('Gt', g2, 1):
            da = self.i2('FloorDiv', da, g2); db = self.i2('FloorDiv', db, g2)
        n, d = self.i2('Mult', na, db), self.i2('Mult', nb, da)
        if self.icmp('Lt', d, 0):
            n, d = self.un('USub', n), self.un('USub', d)
        return _mk(n, d)

    def rcmp(self, op, a, b):
        (na, da), (nb, db) = self._parts(a), self._parts(b)
        if op in ('Eq', 'NotEq'):
            r = self.icmp('Eq', na, nb) and self.icmp('Eq', da, db)
            return r if op == 'Eq' else not r
        return self.icmp(op, self.i2('Mult', na, db), self.i2('Mult', da, nb))

    def ipow(self, a, e):
        """a ** e, e >= 0, by right-to-left square-and-multiply; each multiplication charged, one unit per exponent bit."""
        if type(e) is not int or e < 0:
            raise TypeError('only non-negative integer exponents are metered')
        r, base, x = 1, a, e
        while x:
            self.ch('expbit', 1, 0, 1)
            if x & 1:
                r = self.i2('Mult', r, base)
            x >>= 1
            if x:
                base = self.i2('Mult', base, base)
        return r

    # ---------------- entry points called by rewritten code ----------------
    def bin(self, op, a, b):
        if isint(a) and isint(b):
            if op == 'Pow':
                return self.ipow(a, b)
            if op == 'Div':
                raise TypeError('integer true division would produce a float')
            return self.i2(op, a, b)
        if isnum(a) and isnum(b):
            if op == 'Add': return self.radd(a, b)
            if op == 'Sub': return self.radd(a, b, sub=True)
            if op == 'Mult': return self.rmul(a, b)
            if op == 'Div': return self.rdiv(a, b)
            raise TypeError('unmetered rational operation ' + op)
        if op == 'Mult' and isinstance(a, list) and isint(b):      # repetition: one initialisation per element
            r = a * b
            for v in r: self.ch('init', self.vb(v), 0, self.vb(v))
            return r
        if op == 'Add' and isinstance(a, list) and isinstance(b, list):
            r = a + b
            for v in r: self.ch('copy', self.vb(v), 0, self.vb(v))
            return r
        raise TypeError('unmetered operands for %s: %s, %s' % (op, type(a).__name__, type(b).__name__))

    def un(self, op, a):
        if op == 'Not':
            return not a
        if type(a) is Fraction:
            n = self.un(op, a.numerator) if op == 'USub' else a.numerator
            return _mk(n, a.denominator)
        if isint(a):
            r = -a if op == 'USub' else (+a if op == 'UAdd' else ~a)
            self.ch(op, ell(a), 0, ell(r))
            return r
        raise TypeError('unmetered unary operand')

    def cmp(self, op, a, b):
        if isint(a) and isint(b):
            return self.icmp(op, a, b)
        if isnum(a) and isnum(b):
            return self.rcmp(op, a, b)
        if op in ('In', 'NotIn', 'Is', 'IsNot', 'Eq', 'NotEq'):  # non-numeric: membership and identity, uncharged
            return {'In': lambda: a in b, 'NotIn': lambda: a not in b, 'Is': lambda: a is b,
                    'IsNot': lambda: a is not b, 'Eq': lambda: a == b, 'NotEq': lambda: a != b}[op]()
        raise TypeError('unmetered comparison')

    def truth(self, x):
        if isint(x):
            self.ch('truth', ell(x), 0, 1); return x != 0
        if type(x) is Fraction:
            self.ch('truth', ell(x.numerator), 0, 1); return x.numerator != 0
        return bool(x)

    def aug(self, container, index, op, value):
        container[index] = self.bin(op, container[index], value)

    def slc(self, obj, lo, hi, st):
        r = obj[lo:hi:st]
        for v in r: self.ch('copy', self.vb(v), 0, self.vb(v))
        return r

    def copy(self, obj):
        r = list(obj)
        for v in r: self.ch('copy', self.vb(v), 0, self.vb(v))
        return r

    def Fraction(self, n, d=None):
        """The Fraction constructor, as CPython 3.13 runs it for int arguments."""
        if d is None:
            if type(n) is Fraction: return n
            if isint(n): return Fraction(int(n))          # a type tag: denominator 1, nothing computed
            raise TypeError('unmetered Fraction argument')
        if not (isint(n) and isint(d)):
            raise TypeError('unmetered Fraction arguments')
        if self.icmp('Eq', d, 0):
            raise ZeroDivisionError('Fraction(%s, 0)' % n)
        g = self.gcd(n, d)
        if self.icmp('Lt', d, 0):
            g = self.un('USub', g)
        return _mk(self.i2('FloorDiv', n, g), self.i2('FloorDiv', d, g))

    def phase(self, p):
        if p not in PHASES: raise ValueError(p)
        self.ph = p

    # ---------------- storage ----------------
    def vb(self, v, seen=None):
        """Bits held by a value: ell per integer, numerator and denominator per rational, containers summed once each."""
        t = type(v)
        if t is int or t is bool: return ell(v)
        if t is Fraction: return ell(v.numerator) + ell(v.denominator)
        if isinstance(v, (list, tuple, dict)):
            i = id(v)
            if i in self.exclude: return 0
            if seen is not None:
                if i in seen: return 0
                seen.add(i)
            if i in self.frozen: return self.frozen[i][1]
            vals = v.values() if isinstance(v, dict) else v
            return sum(self.vb(x, seen) for x in vals)
        return 0

    def freeze(self, obj):
        """Declares a container that will not be mutated again; its bits are computed once."""
        self.frozen[id(obj)] = (obj, self.vb(obj, set()))
        return obj

    def snap(self):
        f = sys._getframe(1); seen = set(); total = 0
        while f is not None and f is not self.stop:
            if f.f_code in self.codes:
                for v in list(f.f_locals.values()):
                    total += self.vb(v, seen)
            f = f.f_back
        if total > self.peak_live_bits:
            self.peak_live_bits = total

    def totals(self):
        return {p: list(c) for p, c in self.charge.items()}


# ======================= the rewrite =======================
ALLOWED_CALLS = {'range', 'len', 'list', 'set', 'super', 'Fraction', 'phase', 'freeze', 'Boundary', 'isinstance'}
ALLOWED_ATTR_CALLS = {'append', 'add', '__init__', '__getitem__', 'heat_read'}


def bookkeeping_names(fn, seed=('ops',)):
    """Names whose every load lies inside statements that assign only bookkeeping names (fixpoint)."""
    book = set(seed)
    def targets(st):
        if isinstance(st, ast.AugAssign): ts = [st.target]
        elif isinstance(st, ast.Assign): ts = st.targets
        else: return None
        names = set()
        for t in ts:
            if not isinstance(t, ast.Name): return None
            names.add(t.id)
        return names
    stmts = [s for s in ast.walk(fn) if isinstance(s, ast.stmt)]
    while True:
        excluded = [s for s in stmts if (targets(s) or set()) and targets(s) <= book]
        inside = set()
        for s in excluded:
            for n in ast.walk(s): inside.add(id(n))
        loads = {}
        for n in ast.walk(fn):
            if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load):
                loads.setdefault(n.id, []).append(id(n) in inside)
        assigned = set()
        for s in stmts:
            t = targets(s)
            if t and len(t) == 1: assigned |= t
        new = {nm for nm in assigned if nm in loads and all(loads[nm])} | book
        if new == book: return book
        book = new


class Rewrite(ast.NodeTransformer):
    def __init__(self, book):
        self.book = book; self.lint = []

    def _m(self, attr, *args):
        return ast.Call(func=ast.Attribute(value=ast.Name('_rlt_meter', ast.Load()), attr=attr, ctx=ast.Load()), args=list(args), keywords=[])

    def visit_BinOp(self, n):
        self.generic_visit(n)
        return self._m('bin', ast.Constant(type(n.op).__name__), n.left, n.right)

    def visit_UnaryOp(self, n):
        self.generic_visit(n)
        if isinstance(n.op, ast.Not): return n
        return self._m('un', ast.Constant(type(n.op).__name__), n.operand)

    def visit_Compare(self, n):
        self.generic_visit(n)
        if len(n.ops) != 1:
            self.lint.append('chained comparison at line %d' % n.lineno); return n
        return self._m('cmp', ast.Constant(type(n.ops[0]).__name__), n.left, n.comparators[0])

    def _test(self, t):
        if isinstance(t, (ast.Compare, ast.BoolOp)) or (isinstance(t, ast.UnaryOp) and isinstance(t.op, ast.Not)):
            return self.visit(t)
        return self._m('truth', self.visit(t))

    def visit_If(self, n):
        n.test = self._test(n.test); n.body = [self.visit(s) for s in n.body]; n.orelse = [self.visit(s) for s in n.orelse]; return n
    def visit_While(self, n):
        n.test = self._test(n.test); n.body = [self.visit(s) for s in n.body]; n.orelse = [self.visit(s) for s in n.orelse]; return n
    def visit_IfExp(self, n):
        n.test = self._test(n.test); n.body = self.visit(n.body); n.orelse = self.visit(n.orelse); return n
    def visit_comprehension(self, n):
        n.iter = self.visit(n.iter); n.ifs = [self._test(t) for t in n.ifs]; return n

    def visit_Subscript(self, n):
        self.generic_visit(n)
        if isinstance(n.slice, ast.Slice) and isinstance(n.ctx, ast.Load):
            s = n.slice; none = lambda x: x if x is not None else ast.Constant(None)
            return self._m('slc', n.value, none(s.lower), none(s.upper), none(s.step))
        return n

    def _is_book(self, st):
        if isinstance(st, ast.AugAssign): ts = [st.target]
        elif isinstance(st, ast.Assign): ts = st.targets
        else: return False
        return all(isinstance(t, ast.Name) and t.id in self.book for t in ts)

    def visit_AugAssign(self, n):
        if self._is_book(n): return n
        op = ast.Constant(type(n.op).__name__); val = self.visit(n.value)
        if isinstance(n.target, ast.Name):
            return ast.Assign(targets=[ast.Name(n.target.id, ast.Store())], value=self._m('bin', op, ast.Name(n.target.id, ast.Load()), val))
        if isinstance(n.target, ast.Subscript):
            return ast.Expr(self._m('aug', self.visit(n.target.value), self.visit(n.target.slice), op, val))
        self.lint.append('unsupported augmented target at line %d' % n.lineno); return n

    def visit_Assign(self, n):
        if self._is_book(n): return n
        self.generic_visit(n); return n

    def visit_Call(self, n):
        f = n.func
        if isinstance(f, ast.Name):
            if f.id == 'list' and len(n.args) == 1:
                self.generic_visit(n); return self._m('copy', n.args[0])
            if not (f.id in ALLOWED_CALLS or f.id in self.local_fns or f.id.endswith('Error')):
                self.lint.append('call to %s at line %d' % (f.id, n.lineno))
        elif isinstance(f, ast.Attribute):
            if f.attr not in ALLOWED_ATTR_CALLS:
                self.lint.append('call to .%s at line %d' % (f.attr, n.lineno))
        self.generic_visit(n); return n

    def visit_Constant(self, n):
        if isinstance(n.value, float): self.lint.append('float literal at line %d' % n.lineno)
        return n

    def body_with_snaps(self, body):
        out = []
        for st in body:
            st2 = self.visit(st)
            snap = ast.Expr(self._m('snap'))
            if isinstance(st, ast.Return):
                out.append(snap); out.append(st2)
            else:
                out.append(st2); out.append(snap)
        return out

    def visit_FunctionDef(self, n):
        n.body = self.body_with_snaps(n.body)
        return n


def instrument(source_nodes, local_fns, book_seed=('ops',)):
    """Returns (module AST, lint findings) for the given top-level definitions."""
    lint = []; out = []
    for node in source_nodes:
        fns = [x for x in ast.walk(node) if isinstance(x, ast.FunctionDef)]
        book = set()
        for fn in fns: book |= bookkeeping_names(fn, book_seed)
        rw = Rewrite(book); rw.local_fns = local_fns
        out.append(rw.visit(node)); lint += rw.lint
    mod = ast.Module(body=out, type_ignores=[])
    return ast.fix_missing_locations(mod), lint


def code_objects(fn_or_code):
    stack = [fn_or_code]; seen = set()
    while stack:
        c = stack.pop()
        if c in seen: continue
        seen.add(c)
        for k in c.co_consts:
            if hasattr(k, 'co_code'): stack.append(k)
    return seen

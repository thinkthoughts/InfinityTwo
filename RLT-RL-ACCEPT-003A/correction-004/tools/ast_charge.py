#!/usr/bin/env python3
"""Correction 004, rule R-03: charge every integer operation of the pvnp reading, by AST instrumentation.

usage: ast_charge.py UP OUTFILE          H-14 reading runs (WORKED and SECOND x 2^b, b = 0 ... 256 step 8)
       ast_charge.py UP --controls       P4-2 and A4-2
An instrumented copy of C_reading.py and D_boundary.py is compiled; the upstream files are only read.
Charged (MODEL-UNIT 1; MODEL-LOG l(x)+l(y), or l(x) for unary; l = max(1, bit length of |x|)):
  every BinOp, UnaryOp (-, +, ~), Compare (<, <=, >, >=, ==, !=) and AugAssign whose operands are integers,
  and the additions and comparisons inside sum, min, max, sorted and abs on integers.
Counted apart as OTHER: the same operations on non-integers (tuples, floats, lists).
Uncharged and listed: range iteration, len, membership tests (in, not in), identity tests (is),
  and operations inside uninstrumented callees (itertools, math.sqrt, statistics, random, conventions).
Inputs are plain int, so no operation is charged twice.
"""
import ast, builtins, functools, json, operator, sys, types
from pathlib import Path

sys.dont_write_bytecode = True
UP = Path(sys.argv[1])
SCRIPTS = UP / "pvnp" / "Scripts"


class Charge:
    unit = 0; log = 0; other = 0


def _l(x):
    return max(1, int.bit_length(abs(int(x))))


def _isint(x):
    return isinstance(x, int)


BIN = {"Add": operator.add, "Sub": operator.sub, "Mult": operator.mul, "FloorDiv": operator.floordiv, "Mod": operator.mod,
       "Pow": operator.pow, "Div": operator.truediv, "LShift": operator.lshift, "RShift": operator.rshift,
       "BitAnd": operator.and_, "BitOr": operator.or_, "BitXor": operator.xor, "MatMult": operator.matmul}
CMP = {"Lt": operator.lt, "LtE": operator.le, "Gt": operator.gt, "GtE": operator.ge, "Eq": operator.eq, "NotEq": operator.ne,
       "In": lambda a, b: a in b, "NotIn": lambda a, b: a not in b, "Is": operator.is_, "IsNot": operator.is_not}
UN = {"USub": operator.neg, "UAdd": operator.pos, "Invert": operator.invert}


def _ch_bin(op, a, b):
    r = BIN[op](a, b)
    if _isint(a) and _isint(b):
        Charge.unit += 1; Charge.log += _l(a) + _l(b)
    else:
        Charge.other += 1
    return r


def _ch_un(op, a):
    r = UN[op](a)
    if _isint(a):
        Charge.unit += 1; Charge.log += _l(a)
    else:
        Charge.other += 1
    return r


def _charge_cmp(op, a, b):
    if op in ("In", "NotIn", "Is", "IsNot"):
        return
    if _isint(a) and _isint(b):
        Charge.unit += 1; Charge.log += _l(a) + _l(b)
    else:
        Charge.other += 1


def _ch_cmp(left, pairs):
    a = left
    for op, thunk in pairs:
        b = thunk()
        _charge_cmp(op, a, b)
        if not CMP[op](a, b):
            return False
        a = b
    return True


_NOARG = object()


def _sum(it, start=0):
    t = start
    for x in it:
        t = _ch_bin("Add", t, x)
    return t


def _minmax(which, args, key, default):
    items = list(args[0]) if len(args) == 1 else list(args)
    if not items:
        if default is not _NOARG:
            return default
        raise ValueError(f"{which}() arg is an empty sequence")
    best = items[0]; kb = key(best) if key else best
    for x in items[1:]:
        kx = key(x) if key else x
        _charge_cmp("Lt", kx, kb)
        if (kx < kb) if which == "min" else (kx > kb):
            best, kb = x, kx
    return best


def _min(*args, key=None, default=_NOARG): return _minmax("min", args, key, default)
def _max(*args, key=None, default=_NOARG): return _minmax("max", args, key, default)


def _sorted(it, key=None, reverse=False):
    def cmp(x, y):
        kx, ky = (key(x), key(y)) if key else (x, y)
        _charge_cmp("Lt", kx, ky)
        return -1 if kx < ky else (1 if ky < kx else 0)
    return builtins.sorted(it, key=functools.cmp_to_key(cmp), reverse=reverse)


def _abs(x):
    return _ch_un("USub", x) if (_isint(x) and x < 0) else (Charge.__setattr__("unit", Charge.unit + 1) or Charge.__setattr__("log", Charge.log + _l(x)) or x) if _isint(x) else builtins.abs(x)


class T(ast.NodeTransformer):
    def visit_BinOp(self, n):
        self.generic_visit(n)
        return ast.copy_location(ast.Call(ast.Name("_ch_bin", ast.Load()), [ast.Constant(type(n.op).__name__), n.left, n.right], []), n)

    def visit_UnaryOp(self, n):
        self.generic_visit(n)
        if type(n.op).__name__ not in UN:
            return n
        return ast.copy_location(ast.Call(ast.Name("_ch_un", ast.Load()), [ast.Constant(type(n.op).__name__), n.operand], []), n)

    def visit_Compare(self, n):
        self.generic_visit(n)
        pairs = ast.Tuple([ast.Tuple([ast.Constant(type(o).__name__), ast.Lambda(ast.arguments([], [], None, [], [], None, []), c)], ast.Load())
                           for o, c in zip(n.ops, n.comparators)], ast.Load())
        return ast.copy_location(ast.Call(ast.Name("_ch_cmp", ast.Load()), [n.left, pairs], []), n)

    def visit_AugAssign(self, n):
        self.generic_visit(n)
        load = ast.parse(ast.unparse(n.target), mode="eval").body          # the target in Load context
        val = ast.Call(ast.Name("_ch_bin", ast.Load()), [ast.Constant(type(n.op).__name__), load, n.value], [])
        return ast.copy_location(ast.Assign([n.target], val), n)


HELPERS = {"_ch_bin": _ch_bin, "_ch_un": _ch_un, "_ch_cmp": _ch_cmp, "sum": _sum, "min": _min, "max": _max, "sorted": _sorted, "abs": _abs}


def instrumented(name, path, deps=()):
    tree = T().visit(ast.parse(path.read_text(), str(path)))
    ast.fix_missing_locations(tree)
    mod = types.ModuleType(name); mod.__file__ = str(path)
    mod.__dict__.update(HELPERS)
    for k, v in deps: sys.modules[k] = v
    sys.modules[name] = mod
    exec(compile(tree, str(path), "exec"), mod.__dict__)
    return mod


def load_pair():
    """Uninstrumented and instrumented C_reading, each with its own D_boundary."""
    sys.path.insert(0, str(SCRIPTS))
    import conventions                                       # constants and headers only; uninstrumented
    import importlib
    for k in ("C_reading", "D_boundary"): sys.modules.pop(k, None)
    plainD = importlib.import_module("D_boundary"); plainC = importlib.import_module("C_reading")
    for k in ("C_reading", "D_boundary"): sys.modules.pop(k, None)
    instD = instrumented("D_boundary", SCRIPTS / "D_boundary.py")
    instC = instrumented("C_reading", SCRIPTS / "C_reading.py")
    assert instC.D is instD
    return plainC, instC


if __name__ == "__main__":
    if sys.argv[2] == "--controls":
        out = []
        src = ("def f():\n t = 0\n for i in range(5):\n  a = i + 1; b = a + 2; c = b + 3; d = c + 4; e = d + 5\n"
               "  g = e + 6; h = g + 7; k = h + 8; p = k + 9; t = t + p\n  x = a < b; y = c > d; z = e == g\n return t\n")
        tree = T().visit(ast.parse(src)); ast.fix_missing_locations(tree); ns = dict(HELPERS); exec(compile(tree, "<p42>", "exec"), ns)
        Charge.unit = Charge.log = Charge.other = 0; ns["f"]()
        out.append({"control": "P4-2", "unit": Charge.unit, "expected": 65, "pass": Charge.unit == 65})
        for b in (8, 12):
            src = f"def g():\n x = 0\n for i in range(2 ** {b}):\n  x = x + 0\n return x\n"
            tree = T().visit(ast.parse(src)); ast.fix_missing_locations(tree); ns = dict(HELPERS); exec(compile(tree, "<a42>", "exec"), ns)
            Charge.unit = 0; ns["g"]()
            out.append({"control": "A4-2", "b": b, "unit": Charge.unit, "at_least": 2 ** b, "pass": Charge.unit >= 2 ** b})
        print(json.dumps(out)); print("AST_CONTROLS=" + ("PASS" if all(x["pass"] for x in out) else "FAIL"))
        sys.exit(0)
    plainC, instC = load_pair()
    rows = []
    for name, base in (("WORKED", [-7, -3, -2, 5, 8]), ("SECOND", list(plainC.SECOND))):
        for b in range(0, 257, 8):
            X = [v * (1 << b) for v in base]
            r0 = plainC.resolve(list(X))
            Charge.unit = Charge.log = Charge.other = 0
            r1 = instC.resolve(list(X))
            same = json.dumps(r0, sort_keys=True, default=str) == json.dumps(r1, sort_keys=True, default=str)
            rows.append({"base": name, "b": b, "archive_ram": r0["ram"], "decision": r0["decision"], "model_unit_ast": Charge.unit,
                         "model_log_ast": Charge.log, "other_ops": Charge.other, "P4_3_same_output": same, "rule": "R-03"})
    with open(sys.argv[2], "w") as f:
        for r in rows: f.write(json.dumps(r) + "\n")
    print(json.dumps({"rows": len(rows), "all_same_output": all(r["P4_3_same_output"] for r in rows)}))

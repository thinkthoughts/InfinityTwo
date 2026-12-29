"""RLT-RL-004B shared definitions: encoding conventions (Amendment 002, B-13), representation parts (header, shared,
instance) and canonical output strings."""
import math, os, sys
sys.dont_write_bytecode = True
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import load4b as L
sys.path.insert(0, L.A4T)
import child as C4A                       # 004A §5.4 serialization, used for E-PUB
sys.path.remove(L.A4T)


# ---------------- E-SD: self-delimiting (prefix-free) ----------------
def delta_len(n):
    """Length of the Elias-delta codeword of a positive integer n."""
    if n < 1: raise ValueError(n)
    Lb = n.bit_length(); LL = Lb.bit_length()
    return (Lb - 1) + 2 * (LL - 1) + 1


def sd(v):
    t = type(v)
    if t is bool or t is int: return 1 + delta_len(abs(v) + 1)
    if t is Fraction: return sd(v.numerator) + delta_len(v.denominator)
    if isinstance(v, (list, tuple)): return delta_len(len(v) + 1) + sum(sd(x) for x in v)
    if isinstance(v, dict): return sum(sd(v[k]) for k in sorted(v))
    raise TypeError(t)


# ---------------- E-PUB: the 004A §5.4 count ----------------
def pub(v):
    return C4A.ser_bits(v, set())


# ---------------- E-FIX: ceil(log2(range size)) per value, ranges given by the domain ----------------
def clog2(n):
    return 0 if n <= 1 else (n - 1).bit_length()


def fix(obj, ranges):
    """obj: dict field -> value or list of values; ranges: dict field -> range size per value (1 for a fixed field)."""
    total = 0
    for f, v in obj.items():
        n = len(v) if isinstance(v, list) else 1
        total += n * clog2(ranges.get(f, 1))
    return total


# ---------------- representation parts ----------------
def heat_parts(rep, M, Q, k, V, shared_cache=None):
    """(header, shared, instance) objects of a representation for one instance (V, Q, k) of a heat task whose header
    fields are M and k (and Q when the task fixes it). Shared objects depend on (M, k) only."""
    P = [2 * i + 1 for i in range(M)]
    if rep == 'R-PUB':
        return {}, {}, {'M': M, 'P': P, 'V': [Fraction(v) for v in V], 'Q': Q, 'k': k}
    if rep == 'R-INT':
        return {}, {}, {'M': M, 'V': list(V), 'Q': Q, 'k': k}
    if rep == 'R-RED':
        g = Q
        for v in V: g = math.gcd(g, v)
        return {'M': M, 'k': k}, {}, {'V': [v // g for v in V], 'Q': Q // g}
    if rep == 'R-KER':
        a, b = V[0], V[1]
        r = [V[i] - (a if i % 4 == 0 else -a if i % 4 == 2 else b if i % 4 == 1 else -b) for i in range(M)]
        return {'M': M, 'k': k, 'Q': Q}, {}, {'R': r[2:]}
    if rep in ('R-W', 'R-CIRC', 'R-BIN', 'R-DENSE'):
        return {'M': M, 'Q': Q}, {'S': shared_object(rep, M, k)}, {'V': list(V)}
    if rep == 'R-STG':
        stages = [list(V)]
        for _ in range(k):
            n = stages[-1]; stages.append([n[(i - 1) % M] + n[(i + 1) % M] for i in range(M)])
        return {'M': M, 'Q': Q}, {}, {'S': stages}
    if rep == 'R-ANS':
        return {'M': M, 'Q': Q, 'k': k}, {}, {'A': answer(V, k, Q)}
    raise KeyError(rep)


def shared_object(rep, M, k):
    if rep == 'R-W':
        c = [0] * M; b = 1
        for j in range(k + 1):
            c[(2 * j - k) % M] += b; b = b * (k - j) // (j + 1)
        return [Fraction(x, 2 ** k) for x in c]
    if rep == 'R-CIRC':
        c = [0] * M; b = 1
        for j in range(k + 1):
            c[(2 * j - k) % M] += b; b = b * (k - j) // (j + 1)
        return c
    if rep == 'R-BIN':
        w = [1]; b = 1
        for j in range(k):
            b = b * (k - j) // (j + 1); w.append(b)
        return w
    if rep == 'R-DENSE':
        row = shared_object('R-CIRC', M, k)
        return [[row[(j - i) % M] for j in range(M)] for i in range(M)]
    raise KeyError(rep)


def answer(V, k, Q):
    M = len(V); n = list(V)
    for _ in range(k): n = [n[(i - 1) % M] + n[(i + 1) % M] for i in range(M)]
    return [Fraction(x, 2 ** k * Q) for x in n]


def canon(out):
    """Canonical output string of a list of Fractions, or of (address, count) pairs."""
    if out and isinstance(out[0], tuple):
        return ' '.join('%d/%d:%d/%d' % (a.numerator, a.denominator, c.numerator, c.denominator) for a, c in out)
    return ' '.join('%d/%d' % (x.numerator, x.denominator) for x in out)

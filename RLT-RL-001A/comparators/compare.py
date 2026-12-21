"""Matched exact comparators for the heat reading (RLT-RL-001A, registration section 'performance').

    python3 -I compare.py SCRIPTS_DIR OUT.json [--quick]

Every method receives the same M integer counts and the stage k and returns the same exact rationals T^k V.
RAM operations follow the archive's convention (one per addition, subtraction, multiplication or division of numbers; index
arithmetic free; 2^k charged its bit length) and are counted as performed. Word operations charge ceil(a/64)*ceil(b/64)
for a product or a quotient and max(words) for a sum: this is the cost the RAM count hides. A method whose output differs
from the others is excluded and recorded (control N-2)."""
import json, platform, random, resource, signal, statistics, sys, time, tracemalloc
from fractions import Fraction as F
from pathlib import Path

LIMIT = 60
w = lambda x: (x.bit_length() + 63) // 64 or 1


class C:                                                                      # operation counters
    def __init__(s): s.ram = s.word = 0
    def mul(s, a, b): s.ram += 1; s.word += w(a) * w(b); return a * b
    def add(s, a, b): s.ram += 1; s.word += max(w(a), w(b)); return a + b
    def div(s, a, b): s.ram += 1; s.word += w(a) * w(b); return a // b


def apply(nums, V, k, c):
    """sum_d w_d V_{i+d} with mirrored weights grouped, exactly as heat_read; numerators over the common denominator 2^k."""
    M = len(V); c.ram += max(k.bit_length(), 1) + sum(1 for x in nums if x)     # 2^k, and one division per non-zero weight, as the archive charges
    singles = [d for d in ([0] + ([M // 2] if M % 2 == 0 else [])) if nums[d]]; pairs = [d for d in range(1, (M + 1) // 2) if nums[d]]
    out = []
    for i in range(M):
        s = None
        for d in singles:
            t = c.mul(nums[d], V[(i + d) % M]); s = t if s is None else c.add(s, t)
        for d in pairs:
            t = c.mul(nums[d], c.add(V[(i + d) % M], V[(i - d) % M])); s = t if s is None else c.add(s, t)
        out.append(s)
    return out


def path_numerators(M, k, c):
    """The archive's own loop."""
    n = [0] * M; b = 1
    for j in range(k // 2 + 1):
        n[(2 * j - k) % M] = c.add(n[(2 * j - k) % M], b)
        if j != k - j: n[(k - 2 * j) % M] = c.add(n[(k - 2 * j) % M], b)
        if j < k // 2: b = c.div(c.mul(b, k - j), j + 1); c.ram += 1
    return n


def square_numerators(M, k, c, wrong=False):
    """(S + S^-1)^k in Z[S]/(S^M - 1) by repeated squaring, schoolbook, zero coefficients skipped. Classical polynomial powering."""
    if wrong: k -= 1
    p = [0] * M; p[0] = 1
    for bit in bin(k)[2:] if k else "":
        nz = [(i, x) for i, x in enumerate(p) if x]; q = [None] * M
        for a, (i, x) in enumerate(nz):                                          # squares once, cross terms once and doubled
            t = c.mul(x, x); r = 2 * i % M; q[r] = t if q[r] is None else c.add(q[r], t)
            for j, y in nz[a + 1:]:
                t = c.mul(x, y); t = c.add(t, t); r = (i + j) % M; q[r] = t if q[r] is None else c.add(q[r], t)
        p = [x or 0 for x in q]
        if bit == "1":
            q = [0] * M
            for i in range(M):
                a, b = p[i - 1], p[(i + 1) % M]; q[i] = c.add(a, b) if a and b else a or b
            p = q
    return p


def packed_numerators(M, k):
    """The same powering with all coefficients packed into one integer (Kronecker substitution); no RAM count is meaningful."""
    p = [1] + [0] * (M - 1); e = 0
    for bit in bin(k)[2:] if k else "":
        s = (2 * e + 8) // 8; z = int.from_bytes(b"".join(x.to_bytes(s, "little") for x in p), "little"); z *= z
        b = z.to_bytes(2 * M * s, "little"); q = [int.from_bytes(b[i * s:(i + 1) * s], "little") for i in range(2 * M)]
        p = [q[i] + q[i + M] for i in range(M)]; e *= 2
        if bit == "1": p = [p[i - 1] + p[(i + 1) % M] for i in range(M)]; e += 1
    return p


fin = lambda nums, k: [F(x, 1 << k) for x in nums]
def m_reading(X, V, k): return X.heat_read([F(v) for v in V], k)[0]
def m_stepping(X, V, k):
    M = len(V); u = [F(v) for v in V]
    for _ in range(k): u = [(u[i - 1] + u[(i + 1) % M]) / 2 for i in range(M)]
    return u
def m_square(X, V, k): c = C(); return fin(apply(square_numerators(len(V), k, c), V, k, c), k)
def m_packed(X, V, k): return fin(apply(packed_numerators(len(V), k), V, k, C()), k)
def m_formula(X, V, k): c = C(); return fin(apply(path_numerators(len(V), k, c), V, k, c), k)
METHODS = {"reading": m_reading, "stepping": m_stepping, "squaring": m_square, "packed squaring": m_packed, "reading, common denominator": m_formula}


def counts(name, X, V, k):
    """(RAM operations, word operations) or None where no count is defined."""
    M = len(V); c = C()
    if name == "reading":                                                        # the archive's own charge; words from the same formula on numerators
        ram = X.heat_read([F(v) for v in V], k)[1]; apply(path_numerators(M, k, c), V, k, c); return ram, c.word
    if name == "stepping":                                                       # 2 per content per stage, as classical.ftcs_half charges
        u, word = list(V), 0
        for _ in range(k):
            word += sum(max(w(u[i - 1]), w(u[(i + 1) % M])) for i in range(M)); u = [u[i - 1] + u[(i + 1) % M] for i in range(M)]
        return 2 * M * k, word
    if name == "squaring": apply(square_numerators(M, k, c), V, k, c); return c.ram, c.word
    if name == "reading, common denominator": apply(path_numerators(M, k, c), V, k, c); return c.ram, c.word
    return None, None


class Late(Exception): pass
def alarm(*_): raise Late()


def timed(fn):
    signal.signal(signal.SIGALRM, alarm); signal.alarm(LIMIT); t = time.process_time()
    try: r = fn(); return r, time.process_time() - t
    except Late: return None, None
    finally: signal.alarm(0)


def main():
    src, dest = Path(sys.argv[1]).resolve(), Path(sys.argv[2]); quick = "--quick" in sys.argv
    sys.dont_write_bytecode = True; sys.path.insert(0, str(src)); import exchange_core as X
    Ms, ks = ([6, 8], [1, 2, 3, 100, 10000]) if quick else ([6, 8, 16, 64, 256], [1, 2, 3, 10, 100, 1000, 10000, 100000])
    rng = random.Random(20261220); rows = []; gate = True
    for M in Ms:
        V = [rng.randint(-60, 60) for _ in range(M)]
        for k in ks:
            ref = fin(apply(packed_numerators(M, k), V, k, C()), k); cell = {"M": M, "k": k, "methods": {}}
            cell["largest_numerator_bits"] = max(x.numerator.bit_length() for x in ref)
            for name, fn in METHODS.items():
                r, t = timed(lambda: fn(X, V, k)); m = {}
                if r is None: m["status"] = "TIMEOUT"
                elif r != ref: m["status"] = "DIFFERS"; gate = False
                else:
                    ts = [t] + ([timed(lambda: fn(X, V, k))[1] for _ in range(4)] if t < 5 else [])
                    m.update(status="EXACT", cpu_s=round(statistics.median(ts), 6), runs=len(ts))
                    if t < 5: tracemalloc.start(); fn(X, V, k); m["peak_bytes"] = tracemalloc.get_traced_memory()[1]; tracemalloc.stop()
                    cw, _ = timed(lambda: counts(name, X, V, k)); m["ram_ops"], m["word_ops"] = cw or (None, None)
                    if cw is None: m["count_status"] = "TIMEOUT"
                cell["methods"][name] = m
            rows.append(cell); r = cell["methods"]
            print(f"M={M:4d} k={k:6d} " + " | ".join(f"{n}: {m['status'] if m['status'] != 'EXACT' else str(m.get('ram_ops')) + ' ops ' + format(m['cpu_s'], '.2e') + 's'}" for n, m in r.items()), flush=True)
    # N-2: a comparator raised to the wrong power must be rejected by the equality gate
    V = [3, -1, 4, 1, -5, 9]; c = C(); bad = fin(apply(square_numerators(6, 9, c, wrong=True), V, 9, c), 9)
    n2 = bad != fin(apply(packed_numerators(6, 9), V, 9, C()), 9)
    counter = [{"M": r["M"], "k": r["k"], "method": n, "ram_ops": m["ram_ops"], "reading_ram_ops": r["methods"]["reading"]["ram_ops"]} for r in rows for n, m in r["methods"].items()
               if n in ("stepping", "squaring") and m.get("ram_ops") and r["methods"]["reading"].get("ram_ops") and m["ram_ops"] < r["methods"]["reading"]["ram_ops"]]
    best = sum(1 for r in rows if r["methods"]["reading"].get("ram_ops") and all(not r["methods"][n].get("ram_ops") or r["methods"][n]["ram_ops"] >= r["methods"]["reading"]["ram_ops"] for n in ("stepping", "squaring")))
    dest.write_text(json.dumps({"format": "rlt-rl-001a/comparators/1", "python": platform.python_version(), "machine": platform.machine(), "limit_s": LIMIT, "all_exact_outputs_equal": gate,
                                "N-2_detected": n2, "cells": rows, "ram_counterexamples": counter, "cells_where_reading_has_fewest_ram_ops": best, "cells_total": len(rows)}, indent=1) + "\n")
    print(f"RAM counterexample cells: {len({(c['M'], c['k']) for c in counter})}; reading cheapest in {best} of {len(rows)}; N-2 detected: {n2}")
    sys.exit(0 if gate and n2 else 1)


if __name__ == "__main__":
    main()

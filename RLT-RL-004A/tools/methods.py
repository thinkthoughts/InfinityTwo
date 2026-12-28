"""RLT-RL-004A methods. Each is served one request at a time: serve(state, vid, V, k, Q) returns the M readings
(T^k V)_i / Q as Fractions. `state` persists across the requests of one cell. phase() labels the work that follows:
COLD (built for this request alone), CACHE (built once and reused), INSTANTIATE (the reading itself).

Written in the restricted style the meter rewrites: arithmetic by operators only; calls limited to range, len, list,
Fraction, phase, freeze and the functions of this file. The RL methods call the published functions, loaded unchanged
from the pinned sources: Boundary and read_heat (A_withdrawal.py), heat_read and path_weights (exchange_core.py)."""


# ---------------- RL: the published boundary and reading ----------------
def rl_construct(M, V, Q, k):
    # A_withdrawal.boundary_heat, with the counts given instead of sampled from the continuum's data
    return Boundary(M=M, P=[2 * i + 1 for i in range(M)], V=[Fraction(v) for v in V], Q=Q, k=k)


def rl_serve(state, vid, V, k, Q):
    phase('COLD')
    B = rl_construct(len(V), V, Q, k)
    phase('INSTANTIATE')
    return read_heat(B)


def rlr_serve(state, vid, V, k, Q):
    # the same reading, the boundary held per vector and the stage supplied per request (read_heat with k supplied)
    phase('CACHE')
    if vid not in state:
        state[vid] = rl_construct(len(V), V, Q, k)
    B = state[vid]
    phase('INSTANTIATE')
    if len(B['P']) != B['M']: raise RuntimeError('positions and counts disagree')
    u, _ = XC.heat_read(B['V'][:B['M']], k)
    return [v / B['Q'] for v in u]


# ---------------- CD-B: classical direct evaluation, binomial expression ----------------
def cdb_weights(k):
    w = [1]
    b = 1
    for j in range(k):
        b = b * (k - j) // (j + 1)
        w.append(b)
    return freeze(w)


def cdb_serve(state, vid, V, k, Q):
    M = len(V)
    phase('CACHE')
    if k not in state:
        state[k] = cdb_weights(k)
    w = state[k]
    phase('INSTANTIATE')
    den = 2 ** k * Q
    out = []
    for i in range(M):
        s = 0
        for j in range(k + 1):
            s += w[j] * V[(i + 2 * j - k) % M]
        out.append(Fraction(s, den))
    return out


# ---------------- CD-MD: classical direct evaluation, dense matrix exponentiation ----------------
def md_matmul(A, B):
    M = len(A)
    C = []
    for i in range(M):
        Ai = A[i]
        row = [0] * M
        for t in range(M):
            a = Ai[t]
            Bt = B[t]
            for j in range(M):
                row[j] += a * Bt[j]
        C.append(row)
    return C


def md_power(M, k):
    A = []
    for i in range(M):
        row = [0] * M
        row[(i - 1) % M] += 1
        row[(i + 1) % M] += 1
        A.append(row)
    R = []
    for i in range(M):
        row = [0] * M
        row[i] = 1
        R.append(row)
    e = k
    while e > 0:
        if e % 2 == 1:
            R = md_matmul(R, A)
        e = e // 2
        if e > 0:
            A = md_matmul(A, A)
    return freeze(R)


def cdmd_serve(state, vid, V, k, Q):
    M = len(V)
    phase('CACHE')
    if k not in state:
        state[k] = md_power(M, k)
    P = state[k]
    phase('INSTANTIATE')
    den = 2 ** k * Q
    out = []
    for i in range(M):
        Pi = P[i]
        s = 0
        for j in range(M):
            s += Pi[j] * V[j]
        out.append(Fraction(s, den))
    return out


# ---------------- CD-MC: classical direct evaluation, circulant exponentiation in Z[x]/(x^M - 1) ----------------
def mc_mul(a, b):
    M = len(a)
    c = [0] * M
    for i in range(M):
        ai = a[i]
        for j in range(M):
            c[(i + j) % M] += ai * b[j]
    return c


def mc_power(M, k):
    base = [0] * M
    base[1 % M] += 1
    base[(M - 1) % M] += 1
    r = [0] * M
    r[0] = 1
    e = k
    while e > 0:
        if e % 2 == 1:
            r = mc_mul(r, base)
        e = e // 2
        if e > 0:
            base = mc_mul(base, base)
    return freeze(r)


def cdmc_serve(state, vid, V, k, Q):
    M = len(V)
    phase('CACHE')
    if k not in state:
        state[k] = mc_power(M, k)
    p = state[k]
    phase('INSTANTIATE')
    den = 2 ** k * Q
    out = []
    for i in range(M):
        s = 0
        for d in range(M):
            s += p[d] * V[(i + d) % M]
        out.append(Fraction(s, den))
    return out


# ---------------- IT-F: classical iteration in exact rationals (the archive's `stepped`) ----------------
def itf_step(u):
    M = len(u)
    nxt = [Fraction(0)] * M
    for i in range(M):
        half = u[i] / 2
        nxt[(i + 1) % M] += half
        nxt[(i - 1) % M] += half
    return nxt


def itf_serve(state, vid, V, k, Q):
    phase('INSTANTIATE')
    u = [Fraction(v) for v in V]
    for s in range(k):
        u = itf_step(u)
    return [x / Q for x in u]


def itfr_serve(state, vid, V, k, Q):
    phase('CACHE')
    if vid not in state:
        state[vid] = [freeze([Fraction(v) for v in V])]
    seq = state[vid]
    while len(seq) <= k:
        seq.append(freeze(itf_step(seq[len(seq) - 1])))
    phase('INSTANTIATE')
    u = seq[k]
    return [x / Q for x in u]


# ---------------- IT-N: classical iteration on numerators over a shared denominator 2^k ----------------
def itn_step(n):
    M = len(n)
    nxt = [0] * M
    for i in range(M):
        nxt[i] = n[(i - 1) % M] + n[(i + 1) % M]
    return nxt


def itn_finish(n, k, Q):
    den = 2 ** k * Q
    return [Fraction(x, den) for x in n]


def itn_serve(state, vid, V, k, Q):
    phase('INSTANTIATE')
    n = V
    for s in range(k):
        n = itn_step(n)
    return itn_finish(n, k, Q)


def itnr_serve(state, vid, V, k, Q):
    phase('CACHE')
    if vid not in state:
        state[vid] = [V]
    seq = state[vid]
    while len(seq) <= k:
        seq.append(freeze(itn_step(seq[len(seq) - 1])))
    phase('INSTANTIATE')
    return itn_finish(seq[k], k, Q)


METHODS = {'RL': 'rl_serve', 'RL-R': 'rlr_serve', 'CD-B': 'cdb_serve', 'CD-MD': 'cdmd_serve', 'CD-MC': 'cdmc_serve',
           'IT-F:streaming': 'itf_serve', 'IT-F:retaining': 'itfr_serve',
           'IT-N:streaming': 'itn_serve', 'IT-N:retaining': 'itnr_serve'}

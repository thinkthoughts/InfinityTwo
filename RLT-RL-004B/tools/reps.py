"""RLT-RL-004B representations, metered builtins and transfer methods (Amendment 002, B-6 to B-9).

Written in the restricted style the 004A meter rewrites. Each representation serve function has the signature
serve(state, vid, V, k, Q, I): it returns the readings (T^k V)_i / Q for the sites in I (all sites when I is None).
phase() labels the work that follows: DISCOVER (computed discovery, once per task), COLD (construction from the
instance), CACHE (input-independent preprocessing, reused), INSTANTIATE (the reading from the stored representation).
The published functions (path_weights, heat_read, viscous_read, advect_read, wave_split, wave_read, held_read,
Boundary, read_heat) are loaded unchanged from the pinned sources into the same namespace."""


# ---------------- metered replacements of builtins called by the published readings ----------------
def sum(xs, start=0):
    s = start
    for x in xs:
        s = s + x
    return s


def any(xs):
    for x in xs:
        if x:
            return True
    return False


def pick(out, I):
    if I is None:
        return out
    return [out[i] for i in I]


# ---------------- R-INT: {M, V as integers, Q, k}; the published reading on integer counts ----------------
def rint_serve(state, vid, V, k, Q, I):
    phase('COLD')
    if vid not in state:
        state[vid] = {'M': len(V), 'V': V, 'Q': Q, 'k': k}
    R = state[vid]
    phase('INSTANTIATE')
    if len(R['V']) != R['M']: raise RuntimeError('counts and sites disagree')
    u, _ = XC.heat_read(R['V'], k)
    return pick([x / R['Q'] for x in u], I)


# ---------------- R-RED: domain-fixed fields to the header; (V, Q) reduced by their gcd ----------------
def gcd_e(a, b):
    if a < 0:
        a = -a
    if b < 0:
        b = -b
    while b != 0:
        a, b = b, a % b
    return a


def rred_construct(V, Q):
    g = Q
    for v in V:
        g = gcd_e(g, v)
    return {'V': [v // g for v in V], 'Q': Q // g}


def rred_serve(state, vid, V, k, Q, I):
    phase('COLD')
    if vid not in state:
        state[vid] = rred_construct(V, Q)
    R = state[vid]
    phase('INSTANTIATE')
    u, _ = XC.heat_read(R['V'], k)
    return pick([x / R['Q'] for x in u], I)


# ---------------- R-KER: the class of V modulo ker T, representative with coordinates 0 and 1 zero ----------------
def rker_construct(V):
    M = len(V)
    a = V[0]
    b = V[1]
    r = [0, 0]
    for i in range(2, M):
        m = i % 4
        if m == 0:
            r.append(V[i] - a)
        elif m == 2:
            r.append(V[i] + a)
        elif m == 1:
            r.append(V[i] - b)
        else:
            r.append(V[i] + b)
    return r


def rker_serve(state, vid, V, k, Q, I):
    phase('DISCOVER')
    if 'four' not in state:
        state['four'] = len(V) % 4 == 0
    if not state['four']: raise RuntimeError('R-KER needs 4 | M')
    phase('COLD')
    if vid not in state:
        state[vid] = freeze(rker_construct(V))
    r = state[vid]
    phase('INSTANTIATE')
    u, _ = XC.heat_read(r, k)
    return pick([x / Q for x in u], I)


# ---------------- R-W: cached folded path weights for k; weighted sums at the requested sites ----------------
def rw_weights(M, k):
    w, _ = path_weights(M, k)
    nz = []
    for d in range(M):
        if w[d] != 0:
            nz.append(d)
    return freeze([w, nz])


def rw_serve(state, vid, V, k, Q, I):
    M = len(V)
    phase('CACHE')
    if k not in state:
        state[k] = rw_weights(M, k)
    w = state[k][0]
    nz = state[k][1]
    phase('INSTANTIATE')
    sites = I
    if sites is None:
        sites = range(M)
    out = []
    for i in sites:
        s = Fraction(0)
        for d in nz:
            s += w[d] * V[(i + d) % M]
        out.append(s / Q)
    return out


# ---------------- R-ANS: the requested output itself, computed by IT-N streaming and stored ----------------
def rans_serve(state, vid, V, k, Q, I):
    phase('COLD')
    if vid not in state:
        n = V
        for s in range(k):
            n = itn_step(n)
        state[vid] = freeze(pick(itn_finish(n, k, Q), I))
    a = state[vid]
    phase('INSTANTIATE')
    return list(a)


REPS = {'R-INT': 'rint_serve', 'R-RED': 'rred_serve', 'R-KER': 'rker_serve', 'R-W': 'rw_serve', 'R-ANS': 'rans_serve'}


# ======================= transfer domains: the published reading (PUB) and direct stepping (STEP) =======================
def pub_heat(c):
    phase('COLD')
    M = c['M']
    B = Boundary(M=M, P=[2 * i + 1 for i in range(M)], V=[Fraction(v) for v in c['V']], Q=c['Q'], k=c['k'])
    phase('INSTANTIATE')
    return read_heat(B)


def pub_visc(c):
    phase('COLD')
    M = c['M']
    B = Boundary(M=M, P=[2 * i + 1 for i in range(M)], phi=[Fraction(v) for v in c['phi']], k=c['k'])
    phase('INSTANTIATE')
    if len(B['P']) != B['M']: raise RuntimeError('positions and counts disagree')
    sig, _ = viscous_read(B['phi'][:B['M']], B['k'])
    return sig


def pub_adv(c):
    phase('COLD')
    M = c['M']
    B = Boundary(M=M, P=[2 * i + 1 for i in range(M)], V=c['V'], Q=c['Q'], C=c['C'], k=c['k'])
    phase('INSTANTIATE')
    r, _ = advect_read(B['P'][:B['M']], B['V'], B['C'], B['Q'], B['k'])
    return [(a, Fraction(n, B['Q'])) for a, n in r]


def pub_wave(c):
    phase('COLD')
    M = c['M']
    B = Boundary(M=M, P=[2 * i + 1 for i in range(M)], V=[Fraction(v) for v in c['V']], V1=[Fraction(v) for v in c['V1']], Q=c['Q'], k=c['k'])
    phase('INSTANTIATE')
    sp = wave_split(B['V'][:B['M']], B['V1'])
    u, _ = wave_read(sp, B['k'])
    if len(B['P']) != len(u): raise RuntimeError('positions and counts disagree')
    return [v / B['Q'] for v in u]


def pub_lap(c):
    phase('COLD')
    N = c['N']
    B = Boundary(N=N, P=list(range(1, N + 1)), A=c['A'], B=c['B'], Q=c['Q'])
    phase('INSTANTIATE')
    if len(B['P']) != B['N']: raise RuntimeError('positions and contents disagree')
    u, _ = held_read(B['N'], B['A'], B['B'])
    return [v / B['Q'] for v in u[1:-1]]


def pub_pois(c):
    phase('COLD')
    N = c['N']
    B = Boundary(N=N, P=list(range(1, N + 1)), A=c['A'], B=c['B'], Q=c['Q'], G=c['G'])
    phase('INSTANTIATE')
    if len(B['P']) != B['N']: raise RuntimeError('positions and contents disagree')
    u, _ = held_read(B['N'], B['A'], B['B'], B['G'])
    return [v / B['Q'] for v in u[1:-1]]


def step_heat(c):
    phase('INSTANTIATE')
    n = c['V']
    for s in range(c['k']):
        n = itn_step(n)
    return itn_finish(n, c['k'], c['Q'])


def step_visc(c):
    phase('INSTANTIATE')
    n = c['phi']
    M = len(n)
    for s in range(c['k']):
        n = itn_step(n)
    return [Fraction(n[(i + 1) % M], n[(i - 1) % M]) for i in range(M)]


def step_adv(c):
    phase('INSTANTIATE')
    M = c['M']
    d = Fraction(c['C'], c['Q'])
    out = []
    for i in range(M):
        pos = Fraction(2 * i + 1)
        for s in range(c['k']):
            pos = pos + d
        out.append((pos % (2 * M), Fraction(c['V'][i], c['Q'])))
    return out


def step_wave(c):
    phase('INSTANTIATE')
    u0 = c['V']
    u1 = c['V1']
    M = len(u0)
    k = c['k']
    if k == 0:
        u = u0
    else:
        u = u1
        for s in range(k - 1):
            u2 = [u1[(i - 1) % M] + u1[(i + 1) % M] - u0[i] for i in range(M)]
            u0 = u1
            u1 = u2
            u = u2
    return [Fraction(x, c['Q']) for x in u]


def step_held(c):
    phase('INSTANTIATE')
    N = c['N']
    G = None
    if 'G' in c:
        G = c['G']
    cp = []
    dp = []
    for i in range(N):
        r = Fraction(0)
        if G is not None:
            r = r + G[i]
        if i == 0:
            r = r + c['A']
        if i == N - 1:
            r = r + c['B']
        if i == 0:
            m = Fraction(2)
            cp.append(Fraction(-1) / m)
            dp.append(r / m)
        else:
            m = 2 + cp[i - 1]
            cp.append(Fraction(-1) / m)
            dp.append((r + dp[i - 1]) / m)
    u = [Fraction(0)] * N
    u[N - 1] = dp[N - 1]
    for j in range(N - 1):
        i = N - 2 - j
        u[i] = dp[i] - cp[i] * u[i + 1]
    return [x / c['Q'] for x in u]


TRANSFER = {'D-HEAT': ('pub_heat', 'step_heat'), 'D-VISC': ('pub_visc', 'step_visc'), 'D-ADV': ('pub_adv', 'step_adv'),
            'D-WAVE': ('pub_wave', 'step_wave'), 'D-LAP': ('pub_lap', 'step_held'), 'D-POIS': ('pub_pois', 'step_held')}

"""Step 1 core: the reading for linear advection and for the wave equation. Counts and ratios only.
No float, no math module, no limit. The answer at any stage is read from the boundary; no stage is stepped.
A stage is a count asserted with the boundary. No stage is produced from another: Relational Lysis is not a
dynamical theory (Paper 2, App. H.11).

Advection: content i at position count P_i carries the signed count V_i; the medium carries one common
displacement C:Q per stage; at stage k the content stands at P_i + k*C/Q (mod 2M) and carries V_i.

Wave: M contents at fixed positions on a ring; the boundary asserts their counts at stage 0 (V) and at stage 1 (V1).
The operator L of the asserted contents is forced and unique, uniform at radius one: (L u)_i = 2u_i - u_{i-1} - u_{i+1}.
The reading is the operator's law across stages, u_next + u_prior = 2u - L u (P1 Def 47.1), in closed form:
 (a) On a configuration chi with chi_{i-1} = chi_{i+1} the two directions of transfer give the same result; these are the
     configurations constant on each parity chain (the uniform one; for even M also the alternating one), the edges of
     the band of P1 Thm 47.1 (a = 1, lambda = 0; a = -1, tau^2 lambda = 4). Their part of the data is read from the
     chain means: m(k) = m0 + k(m1 - m0) and c(k) = (-1)^k (c0 - k(c0 + c1)).
 (b) The rest of the data has zero sum on each parity chain. On it, the count at each content is R + L, transferred
     across one adjacency per stage in the asserted direction (R) and in the reversed direction (L). With
     Delta = R - L, stages 0 and 1 give
         Delta_{i+1} - Delta_{i-1} = (V_{i+1} - 2V_i + V_{i-1}) - 2(V1_i - V_i),
     and R = (V + Delta)/2, L = (V - Delta)/2, unique on the ring with zero sum on each parity chain.
The count at content i, stage k, is R_{i-k} + L_{i+k} + m(k) + (-1)^i c(k)."""
from fractions import Fraction


def advect_read(P, V, C, Q, k):
    """Returns [(address, count)] for every content at stage k, and the RAM operations charged."""
    M = len(P); d = Fraction(C, Q) * k; ops = 2
    if len(V) != M:
        raise ValueError('one count per content')
    out = []
    for i in range(M):
        out.append(((P[i] + d) % (2 * M), V[i])); ops += 2
    return out, ops


def _chain_means(V):
    """The mean on each parity chain (even, odd), and the operations charged (M - 1 additions and at most 2 divisions,
    charged as M + 1). For odd M the two chains are one, and both means are the mean."""
    M = len(V)
    if M % 2:
        m = Fraction(sum(V)) / M
        return m, m, M + 1
    return Fraction(sum(V[0::2])) / (M // 2), Fraction(sum(V[1::2])) / (M // 2), M + 1


def wave_split(V, V1):
    """One pass over the asserted counts. Returns (R, L, (m0, m1, c0, c1), ops)."""
    M = len(V); ops = 0
    if len(V1) != M:
        raise ValueError('one count at stage 1 per content')
    a0, b0, o = _chain_means(V); ops += o
    a1, b1, o = _chain_means(V1); ops += o
    m0, m1, c0, c1 = (a0 + b0) / 2, (a1 + b1) / 2, (a0 - b0) / 2, (a1 - b1) / 2; ops += 8
    v = [V[i] - (a0 if i % 2 == 0 else b0) for i in range(M)]
    v1 = [V1[i] - (a1 if i % 2 == 0 else b1) for i in range(M)]; ops += 2 * M
    Delta = [Fraction(0)] * (M + 1)
    for i in range(1, M):
        term = v[(i + 1) % M] - 2 * v[i] + v[i - 1] - 2 * (v1[i] - v[i])
        Delta[i + 1] = Delta[i - 1] + term; ops += 7
    if M % 2:                                    # one chain: tie its two halves so that Delta closes on the ring
        d = Delta[M] - Delta[0]; ops += 1
        Delta = [Delta[j] - d if j % 2 else Delta[j] for j in range(M)]; ops += M // 2
    else:
        Delta = Delta[:M]
    e, o_, o = _chain_means(Delta); ops += o
    Delta = [Delta[i] - (e if i % 2 == 0 else o_) for i in range(M)]; ops += M
    R = [(v[i] + Delta[i]) / 2 for i in range(M)]
    L = [(v[i] - Delta[i]) / 2 for i in range(M)]; ops += 4 * M
    return R, L, (m0, m1, c0, c1), ops


def _edge(edge, k):
    m0, m1, c0, c1 = edge
    return m0 + k * (m1 - m0), (c0 - k * (c0 + c1)) * (1 if k % 2 == 0 else -1)


def wave_directions(split, k):
    """The two counts arriving at every content at stage k, one in each direction of transfer: R_{i-k} and L_{i+k}."""
    R, L, _, _ = split; M = len(R)
    return [R[(i - k) % M] for i in range(M)], [L[(i + k) % M] for i in range(M)]


def wave_read(split, k):
    """The count at every content at stage k, and the RAM operations charged for reading it."""
    R, L, edge, _ = split; M = len(R)
    m, c = _edge(edge, k); ops = 7
    out = []
    for i in range(M):
        out.append(R[(i - k) % M] + L[(i + k) % M] + m + (c if i % 2 == 0 else -c)); ops += 7
    return out, ops


def wave_capacity(split, k):
    """The capacity bound at stage k, fixed by the asserted counts: max|R| + max|L| + |m0| + k|m1 - m0| + |c0| + k|c0 + c1|."""
    R, L, (m0, m1, c0, c1), _ = split
    return max(abs(x) for x in R) + max(abs(x) for x in L) + abs(m0) + k * abs(m1 - m0) + abs(c0) + k * abs(c0 + c1)


def brackets(order=60):
    """P1 Thm 25.3: the ratio c_j : c_{j+1} of consecutive Fibonacci counts misses s^2 + s = 1 by exactly one count, with
    alternating sign, which places it below or above s. Returns the tightest lower and upper ratios."""
    c = [1, 1]
    while len(c) < order + 2:
        c.append(c[-1] + c[-2])
    lo = hi = None
    for j in range(order):
        r = Fraction(c[j], c[j + 1])
        if c[j] ** 2 + c[j] * c[j + 1] - c[j + 1] ** 2 < 0:
            lo = r
        else:
            hi = r
    return lo, hi


def within_substrate(adjacencies_per_stage, lo):
    """Transfer per stage stands within the substrate speed sqrt(2s) (P1 Thm 47.2): d^2 <= 2 s_lo implies d <= sqrt(2s)."""
    d = Fraction(adjacencies_per_stage)
    return d * d <= 2 * lo


def exceeds_substrate(adjacencies_per_stage, hi):
    """d^2 > 2 s_hi implies d > sqrt(2s)."""
    d = Fraction(adjacencies_per_stage)
    return d * d > 2 * hi

"""Step 3 core: the heat equation on a ring, read from the boundary. Counts and ratios only.
No float, no math module, no limit. The answer at any stage is read from the boundary; no stage is stepped.

The boundary asserts M contents at fixed positions on a ring and their counts V at stage 0, at resolution Q, with the
stage k asserted with it. The operator L of the asserted contents is forced and unique, uniform at radius one:
(L u)_i = 2u_i - u_{i-1} - u_{i+1}. The reading is the operator's law across stages, u_next = u - (1/2) L u (P1 Thm 63.2):
exchange across each adjacency. In closed form the count at content i, stage k, is
    u_i(k) = sum_d w_d V_{i+d},   w_d = (number of paths of k transfers displacing by d around the ring) / 2^k.
The path counts are binomial: C(k, j) paths displace by 2j - k. They are symmetric in d."""
from fractions import Fraction


def path_weights(M, k):
    """w_d for d = 0 .. M-1 (displacement d around the ring), and the operations charged to form them."""
    if k < 0:
        raise ValueError('the stage is a count: k >= 0')
    c = [0] * M; b = 1; ops = 0
    for j in range(k // 2 + 1):
        c[(2 * j - k) % M] += b; ops += 1
        if j != k - j:
            c[(k - 2 * j) % M] += b; ops += 1
        if j < k // 2:
            b = b * (k - j) // (j + 1); ops += 3
    den = 2 ** k; ops += max(k.bit_length(), 1)
    w = [Fraction(x, den) if x else Fraction(0) for x in c]; ops += sum(1 for x in c if x)
    return w, ops


def heat_read(V, k):
    """The count at every content at stage k, and the RAM operations charged (path weights included)."""
    M = len(V); w, ops = path_weights(M, k)
    pairs = [d for d in range(1, (M + 1) // 2) if w[d]]                # w[d] = w[M - d]
    singles = [d for d in ([0] + ([M // 2] if M % 2 == 0 else [])) if w[d]]
    terms = len(pairs) + len(singles)
    out = []
    for i in range(M):
        s = Fraction(0)
        for d in singles:
            s += w[d] * V[(i + d) % M]
        for d in pairs:
            s += w[d] * (V[(i + d) % M] + V[(i - d) % M])
        out.append(s)
    ops += M * (len(singles) + 2 * len(pairs) + terms - 1)
    return out, ops


def viscous_read(phi0, k):
    """Step 4, viscous Burgers. The boundary asserts positive counts phi0 on the ring (withdrawn from the continuum's
    Hopf-Cole resolution) and the stage k. The counts follow the operator's law of heat_read; the content read at
    content i is the ratio sigma_i(k) = phi_{i+1}(k) / phi_{i-1}(k), on one parity chain. It satisfies, at every content
    and stage, sigma_i(k+1) = sigma_{i-1}(k) (1 + sigma_{i+1}(k)) / (1 + sigma_{i-1}(k)). The velocity is its rendering (R1).
    Returns the ratios and the RAM operations charged."""
    if any(p <= 0 for p in phi0):
        raise ValueError('the asserted counts must be positive')
    phi, ops = heat_read(phi0, k); M = len(phi)
    return [phi[(i + 1) % M] / phi[(i - 1) % M] for i in range(M)], ops + M

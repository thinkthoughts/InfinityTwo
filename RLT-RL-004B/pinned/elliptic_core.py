"""Step 2 core: Laplace's and Poisson's equations in one dimension with held ends. Counts and ratios only.
No float, no math module, no limit, no stage.

The boundary asserts N interior contents at fixed positions between two held contents, the held counts A and B, and,
for Poisson's equation, a source count G_i at each interior content, at resolution Q. No stage is asserted.
The operator L of the asserted contents is forced and unique, uniform at radius one: (L u)_i = 2u_i - u_{i-1} - u_{i+1}.
The reading is the operator's law with no stage: its action equals the source (P1 Thm 59.2),
    2 u_i - u_{i+1} - u_{i-1} = G_i,        u_0 = A,  u_{N+1} = B,
and vanishes for Laplace's equation.
With d_i = u_i - u_{i-1}, this is d_{i+1} = d_i - G_i. The held end B fixes the first step,
    d_1 = (B - A + T) / (N + 1),   T = sum_j (N + 1 - j) G_j,
and the count at every content follows in one pass. With no source the steps are equal: u_i = (A (N + 1 - i) + B i) / (N + 1)."""
from fractions import Fraction


def held_read(N, A, B, G=None):
    """The counts u_0 .. u_{N+1}, and the RAM operations charged. G is None for Laplace's equation."""
    if G is not None and len(G) != N:
        raise ValueError('one source count per interior content')
    if G is None:
        d = Fraction(B - A) / (N + 1); ops = 2
        u = [Fraction(A)]
        for _ in range(N):
            u.append(u[-1] + d); ops += 1
        u.append(Fraction(B))
        return u, ops
    S = T = Fraction(0); ops = 0
    for g in G:
        S += g; T += S; ops += 2
    d = (B - A + T) / (N + 1); ops += 3
    u = [Fraction(A)]
    for g in G:
        u.append(u[-1] + d); d -= g; ops += 2
    u.append(Fraction(B))
    return u, ops


def held_capacity(N, A, B, G=None):
    """The capacity bound fixed by the asserted counts: max(|A|, |B|) + max|G| (N + 1)^2 / 8."""
    g = max((abs(x) for x in G), default=0) if G is not None else 0
    return max(abs(A), abs(B)) + Fraction(g) * (N + 1) ** 2 / 8

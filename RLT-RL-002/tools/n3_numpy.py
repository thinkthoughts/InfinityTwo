"""Primitive Appendix N, check N.3: the residual it prints, under the running numpy, beside an explicit SVD pseudo-inverse and
an exact rank test in rational arithmetic. Usage: python n3_numpy.py "PATH/Appendix N.py" [--exact]"""
import importlib.util, sys, numpy as np
s = importlib.util.spec_from_file_location("N", sys.argv[1]); N = importlib.util.module_from_spec(s); s.loader.exec_module(N)
G, configs = N.beat_generator(7, 3); D, P = N.observable_matrices(7, 3, configs); DP = np.vstack([D, P])
res = lambda Pi: np.linalg.norm(DP @ G - ((DP @ G) @ Pi) @ DP) / np.linalg.norm(DP @ G)
U, sv, Vt = np.linalg.svd(DP, full_matrices=False); k = int((sv > 1e-9 * sv.max()).sum())
print(f"numpy {np.__version__}: archive's pinv residual {res(np.linalg.pinv(DP)):.2e}; explicit SVD pseudo-inverse {res((Vt[:k].T / sv[:k]) @ U[:, :k].T):.2e}; "
      f"rank {k}; smallest nonzero singular value {sv[k - 1]:.2f}; largest zero-class singular value {sv[k:].max():.1e}")
if "--exact" in sys.argv:
    import sympy as sp
    Gq = sp.Matrix([[sp.nsimplify(x) for x in r] for r in G.tolist()]); Dq = sp.Matrix(DP.astype(int).tolist())
    print(f"exact: rank [D;P] = {Dq.rank()}, rank [[D;P]; [D;P]G] = {sp.Matrix.vstack(Dq, Dq * Gq).rank()}  (equal ranks = exact closure)")

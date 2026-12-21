"""Registered probes H-1 to H-8 against a copy of the archive's Scripts directory (RLT-RL-001A).

    python3 -I probes.py SCRIPTS_DIR OUT.json

Each probe states what it observed; `reproduced` says whether the registered defect or premise is present in that tree.
The tree is copied to a temporary directory first and never written to. Exit 0 when every probe ran."""
import inspect, json, math, re, shutil, subprocess, sys, tempfile
from fractions import Fraction as F
from pathlib import Path

SRC = Path(sys.argv[1]).resolve(); OUT = Path(sys.argv[2]); sys.dont_write_bytecode = True
TMP = Path(tempfile.mkdtemp(prefix="rl001a_probe_"))
for f in SRC.glob("*.py"): shutil.copy(f, TMP)
sys.path.insert(0, str(TMP))
import exchange_core as X, wave_core as W, elliptic_core as E, A_withdrawal as A, C_wave as CW, G_challenge as G, classical as Cl  # noqa: E402

res = {}
def rec(i, reproduced, **obs): res[i] = {"reproduced": bool(reproduced), **obs}; print(i, "reproduced" if reproduced else "absent", obs)

def refuses(fn):
    try: return None, fn()
    except (ValueError, TypeError) as e: return f"{type(e).__name__}: {e}", None

def run(script, edits=()):
    d = Path(tempfile.mkdtemp(prefix="rl001a_probe_"))
    for f in SRC.glob("*.py"): shutil.copy(f, d)
    for name, old, new in edits:
        s = (d / name).read_text(); assert s.count(old) == 1, (name, old); (d / name).write_text(s.replace(old, new))
    p = subprocess.run([sys.executable, "-I", "-B", script], cwd=d, capture_output=True, text=True); shutil.rmtree(d)
    return p.returncode, re.findall(r"^  \[FAIL\] (.*)$", p.stdout, re.M)

# H-1 negative stage
V = [F(8), F(0), F(0), F(0), F(0), F(0)]
got = {k: refuses(lambda: [str(x) for x in X.heat_read(V, k)[0]]) for k in (-1, -2, -3)}
rec("H-1", any(g[0] is None for g in got.values()), returned={str(k): g[1] for k, g in got.items()}, refused={str(k): g[0] for k, g in got.items()},
    note="the asserted total is 8; an all-zero configuration loses it")

# H-2 unequal lengths
V0, V1 = [F(6), 0, 0, 0, 0, 0], [0, F(3), 0, 0, 0, F(3)]
r, val = refuses(lambda: W.wave_read(W.wave_split(V0, V1 + [F(60)]), 1)[0])
right = W.wave_read(W.wave_split(V0, V1), 1)[0]
rec("H-2", r is None and val != V1, refused=r, stage1_with_one_extra_count=[str(x) for x in val] if val else None, asserted_stage1=[str(x) for x in V1], equal_lengths_ok=right == V1)

# H-3 the independence certificate
d = Path(tempfile.mkdtemp()); cert = {}
for label, src in (("import math", "import math\n"), ("import math, wave_core", "import math, wave_core\n"), ("import wave_core", "import wave_core\n"),
                   ("from wave_core import wave_read", "from wave_core import wave_read\n")):
    (d / "c.py").write_text(src); cert[label] = bool(CW.certify_classical(str(d / "c.py")))
rec("H-3", cert["import math, wave_core"], certified=cert)

# H-4 path-weight charge
edit = [("exchange_core.py", "    return w, ops\n", "    return w, 0\n")]
runs = {p: run(p, edit) for p in ("A_withdrawal.py", "E_heat.py", "F_viscous.py", "J_worked_examples.py")}
rec("H-4", all(rc == 0 for rc, _ in runs.values()), fault="path_weights returns 0 operations", exits={p: r[0] for p, r in runs.items()}, failed={p: r[1] for p, r in runs.items() if r[1]})

# H-5 what the heat reading needs
B = A.boundary_heat(); ref = A.read_heat(B)
direct = [v / B["Q"] for v in X.heat_read(dict.__getitem__(B, "V"), dict.__getitem__(B, "k"))[0]]
Bp = A.boundary_heat(); Bp["P"] = [None] * len(Bp["P"])
rec("H-5", direct == ref and A.read_heat(Bp) == ref, core_arguments=list(inspect.signature(X.heat_read).parameters), identical_from_V_and_k_alone=direct == ref,
    identical_with_positions_replaced_by_None=A.read_heat(Bp) == ref, note="Q rescales the answer; M = len(V); P is only counted")

# H-6 guards: the same resolutions without their self-check, and Laplace in exact ratios
def strip_check(fn):
    """Remove the 'solution satisfies its own equation' lines; the returned values are computed by the untouched code."""
    lines = inspect.getsource(fn).splitlines(); i = 0; keep = []
    while i < len(lines):
        l = lines[i]
        if re.search(r"#.*(satisfies|the potential satisfies)", l):
            ind = len(l) - len(l.lstrip())
            if l.lstrip().startswith("x = "): keep.append(l); i += 1; l = lines[i]
            i += 1
            while i < len(lines) and len(lines[i]) - len(lines[i].lstrip()) > ind: i += 1
            continue
        keep.append(l); i += 1
    ns = dict(A.__dict__); exec("\n".join(keep), ns); return ns[fn.__name__]
table = {}
for eq in ("advection", "wave", "laplace", "poisson", "heat", "viscous"):
    fn = getattr(A, f"classical_{eq}"); g = strip_check(fn); full = fn(A.Continuum())
    row = {"same_answer": g(A.Continuum()) == full, "needed_with_self_check": [], "needed_without_self_check": []}
    for o in A.OBJECTS:
        for f, key in ((fn, "needed_with_self_check"), (g, "needed_without_self_check")):
            try: f(A.Continuum([o]))
            except A.Withdrawn: row[key].append(o)
    table[eq] = row
Bl = A.boundary_laplace(); N, a, b, Q = (dict.__getitem__(Bl, k) for k in ("N", "A", "B", "Q"))
exact = [F(a, Q) + (F(b, Q) - F(a, Q)) * F(i, N + 1) for i in range(1, N + 1)]
less = [e for e, r_ in table.items() if len(r_["needed_without_self_check"]) < 4]
rec("H-6", exact == A.read_laplace(Bl) and bool(less) and all(r_["same_answer"] for r_ in table.values()), laplace_formula_in_exact_ratios_equals_reading=exact == A.read_laplace(Bl), objects=table,
    not_needed_once_the_self_check_is_removed=less)

# H-7 where the integral is evaluated
def wave_err(M, how):
    h = 2 * math.pi / M; xs = [(2 * i + 1) * h / 2 for i in range(M)]; k = 3 * M // 8; u0 = [A.W0(x) for x in xs]; r = [A.W1(x) for x in xs]
    if how == "archive": v1 = [A.FF(x - h) + A.GG(x + h) for x in xs]
    elif how == "first difference": v1 = [u0[i] + h * r[i] for i in range(M)]
    else: v1 = [(u0[i - 1] + u0[(i + 1) % M]) / 2 + h * r[i] for i in range(M)]
    u = W.wave_read(W.wave_split([F(v) for v in u0], [F(v) for v in v1]), k)[0]
    return max(abs(float(u[i]) - (A.FF(xs[i] - k * h) + A.GG(xs[i] + k * h))) for i in range(M))
def poisson_err(N, how):
    h = math.pi / (N + 1); xs = [i * h for i in range(1, N + 1)]
    g = [F(Cl.held_source(x, h)) if how == "archive" else F(h * h * Cl.src(x)) for x in xs]
    u = E.held_read(N, F(Cl.ALPHA), F(Cl.BETA), g)[0]
    return max(abs(float(u[i + 1]) - Cl.poisson_exact(x)) for i, x in enumerate(xs))
def viscous_dev(M, how):
    nu = .1; h = 2 * math.pi / M; xs = [(2 * i + 1) * h / 2 for i in range(M)]
    if how == "archive": ph = [Cl.Phi0(x) for x in xs]
    else:
        ph = [0.0]
        for i in range(1, M): ph.append(ph[-1] + h * (Cl.u0(xs[i - 1]) + Cl.u0(xs[i])) / 2)
    f = [math.exp(-p / (2 * nu)) for p in ph]; q = [math.exp(-Cl.Phi0(x) / (2 * nu)) for x in xs]
    r1 = X.viscous_read([F(v) for v in f], 16)[0]; r2 = X.viscous_read([F(v) for v in q], 16)[0]
    return max(abs(nu / h * (math.log(float(p)) - math.log(float(s)))) for p, s in zip(r1, r2))
prep = {"wave": {how: {M: wave_err(M, how) for M in (64, 128)} for how in ("archive", "first difference", "second-order start")},
        "poisson": {how: {N: poisson_err(N, how) for N in (63, 127)} for how in ("archive", "h^2 f(x)")},
        "viscous (change of rendered velocity against the closed-form potential)": {how: {M: viscous_dev(M, how) for M in (64, 128)} for how in ("archive", "trapezoid sum of u0")}}
rec("H-7", prep["wave"]["archive"][64] < 1e-12 < prep["wave"]["first difference"][64] and prep["poisson"]["archive"][63] < 1e-12 < prep["poisson"]["h^2 f(x)"][63] and
    prep["viscous (change of rendered velocity against the closed-form potential)"]["trapezoid sum of u0"][64] > 1e-6, departure_from_the_classical_solution=prep,
    note="stage 1 is built from the two d'Alembert families, G from the closed-form hat integral of the source, phi0 from exp of the closed-form integral of u0")

# H-8 a method G's classifier places in outcome 0
V = [F(x) for x in (3, -1, 4, 1, -5, 9, 2, -6, 5, 3)]; k = 4; reading = X.heat_read(V, k)[0]
P = [[F(1, 2) if j in ((i - 1) % 10, (i + 1) % 10) else F(0) for j in range(10)] for i in range(10)]
def split_power(a_): return [c[0] for c in G.matmul(G.matpow(P, k - a_), G.matmul(G.matpow(P, a_), [[v] for v in V]))]
oc, det = G.classify(reading, split_power, [1, 2, 3], None)
rec("H-8", oc == 0, method="T^(k-a) T^a V with a = 1, 2, 3", outcome=oc, detail=det, equals_reading=[split_power(a_) == reading for a_ in (1, 2, 3)])

shutil.rmtree(TMP)
OUT.write_text(json.dumps({"format": "rlt-rl-001a/probes/1", "probes": res}, indent=1, default=str) + "\n")

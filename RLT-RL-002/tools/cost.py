"""002B instrument. Imports the archive's composition.py unmodified and measures, separately:
descent calls, barred and at_residual calls, returned regions, stored-family size (information and measured bytes),
the archive's `held`, and wall time. Profiling counts calls by code object and changes no source.

    python3 -I cost.py COMPOSITION_DIR FAMILY ORDER m [--no-profile]
FAMILY: disjoint | signed | chain | random:<density>:<seed> | tseitin:<graph>:<V>:<seed>
ORDER: natural | closing | reversed | interleaved | perm:<seed>"""
import ast, gc, importlib.util, json, random, sys, time, tracemalloc
from collections import Counter
from pathlib import Path


def load(d):
    s = importlib.util.spec_from_file_location("composition", Path(d) / "composition.py"); c = importlib.util.module_from_spec(s); s.loader.exec_module(c); return c


def per_call_ops(c, name):
    """Static count of elementary operations in a function body: binary, boolean and unary operators, comparisons, subscripts."""
    fn = next(x for x in ast.walk(ast.parse(Path(c.__file__).read_text())) if isinstance(x, ast.FunctionDef) and x.name == name)
    return sum(isinstance(x, (ast.BinOp, ast.UnaryOp, ast.Subscript)) or (isinstance(x, ast.Compare) and len(x.ops)) or isinstance(x, ast.BoolOp) for x in ast.walk(fn))


# ---------------------------------------------------------------- families (clauses: lists of (var 1-based, polarity))
def disjoint(m): return 3 * m, [[(3 * j + 1, 1), (3 * j + 2, 1), (3 * j + 3, 1)] for j in range(m)]
def signed(m, seed=0):
    r = random.Random(seed); n = 3 * m; lab = list(range(1, n + 1)); r.shuffle(lab)
    return n, [[(lab[3 * j + i], r.choice((1, -1))) for i in range(3)] for j in range(m)]
def chain(m): return 2 * m + 1, [[(2 * j + 1, 1), (2 * j + 2, 1), (2 * j + 3, 1)] for j in range(m)]
def rand3(n, density, seed):
    r = random.Random(seed); return n, [[(v, r.choice((1, -1))) for v in r.sample(range(1, n + 1), 3)] for _ in range(round(density * n))]


def graph(kind, V, seed):
    if kind == "mobius": E = {tuple(sorted((i, (i + 1) % V))) for i in range(V)} | {(i, i + V // 2) for i in range(V // 2)}
    elif kind == "prism":
        h = V // 2; E = {tuple(sorted((i, (i + 1) % h))) for i in range(h)} | {tuple(sorted((h + i, h + (i + 1) % h))) for i in range(h)} | {(i, h + i) for i in range(h)}
    elif kind == "random":                                      # random 3-regular by the configuration model, simple graphs only
        r = random.Random(seed)
        while True:
            pts = [v for v in range(V) for _ in range(3)]; r.shuffle(pts); E = {tuple(sorted(pts[i:i + 2])) for i in range(0, len(pts), 2)}
            if len(E) == 3 * V // 2 and all(a != b for a, b in E):
                deg = Counter(v for e in E for v in e)
                if all(deg[v] == 3 for v in range(V)) and connected(V, E): break
    return sorted(E)


def connected(V, E):
    adj = {v: [] for v in range(V)}
    for a, b in E: adj[a].append(b); adj[b].append(a)
    seen, st = {0}, [0]
    while st:
        for w in adj[st.pop()]:
            if w not in seen: seen.add(w); st.append(w)
    return len(seen) == V


def tseitin(E, V, charge=0):
    """Variables are edges; each vertex: XOR of its edges = charge(v); one odd charge, so unsatisfiable. Clauses forbid wrong parity."""
    eid = {e: i + 1 for i, e in enumerate(E)}; cls = []
    for v in range(V):
        inc = [eid[e] for e in E if v in e]; c = 1 if v == charge else 0
        for bits in range(1 << len(inc)):
            if bin(bits).count("1") % 2 != c:                # this assignment violates v: forbid it
                cls.append([(x, -1 if (bits >> i) & 1 else 1) for i, x in enumerate(inc)])
    return len(E), cls


def edge_expansion(V, E):
    """e(G): least number of edges leaving a vertex set S with |V|/3 <= |S| <= 2|V|/3. Exhaustive."""
    best = None; lo, hi = -(-V // 3), (2 * V) // 3
    for s in range(1, 1 << V):
        k = bin(s).count("1")
        if lo <= k <= hi:
            cut = sum(((s >> a) & 1) != ((s >> b) & 1) for a, b in E)
            best = cut if best is None else min(best, cut)
    return best


def family(spec, m):
    k = spec.split(":")
    if k[0] == "disjoint": return disjoint(m)
    if k[0] == "signed": return signed(m, int(k[1]) if len(k) > 1 else 0)
    if k[0] == "chain": return chain(m)
    if k[0] == "random": return rand3(m, float(k[1]), int(k[2]))
    if k[0] == "tseitin":
        E = graph(k[1], m, int(k[2]) if len(k) > 2 else 0); return tseitin(E, m)
    raise ValueError(spec)


def order_of(c, spec, n, termini):
    if spec == "natural": return c.order_given(n, termini)
    if spec == "closing": return c.order_closing(n, termini)
    if spec == "reversed": return list(range(n))[::-1]
    if spec == "interleaved": return [p for r in range(3) for p in range(r, n, 3)]
    if spec.startswith("perm:"): o = list(range(n)); random.Random(int(spec[5:])).shuffle(o); return o
    raise ValueError(spec)


def measure(cdir, fam, ordspec, m, profile=True, limit_s=600):
    c = load(cdir); n, cls = family(fam, m); termini = [c.residual_terminus(cl, n) for cl in cls]; order = order_of(c, ordspec, n, termini)
    calls = Counter(); t0 = time.process_time()
    def prof(frame, event, arg):
        if event == "call":
            calls[frame.f_code.co_name] += 1
            if time.process_time() - t0 > limit_s: raise TimeoutError
    sys.setrecursionlimit(10000); gc.collect(); tracemalloc.start()
    if profile: sys.setprofile(prof)
    status = "completed"
    try: fam_out, held = c.compose(n, termini, order)
    except TimeoutError: fam_out, held, status = None, None, "TIMEOUT"
    finally: sys.setprofile(None)
    cpu = round(time.process_time() - t0, 3); cur, peak = tracemalloc.get_traced_memory(); tracemalloc.stop()
    out = dict(family=fam, order=ordspec, m=m, n=n, clauses=len(cls), status=status, cpu_s=cpu, profiled=profile,
               assertion_acts=n + 1 + sum(len(x) for x in cls), order_used=order if n <= 30 else None)
    if status == "completed":
        R = len(fam_out); out.update(regions=R, held=held, stored_bits=R * 2 * n, stored_bytes_retained=cur, peak_bytes=peak)
        if profile:
            ob, oa = per_call_ops(c, "barred"), per_call_ops(c, "at_residual")
            out.update(descent_calls=calls["go"], barred_calls=calls["barred"], at_residual_calls=calls["at_residual"],
                       ops_per_call=dict(barred=ob, at_residual=oa),
                       unit_ops=calls["barred"] * ob + calls["at_residual"] * oa + calls["go"],
                       bit_ops=(calls["barred"] * ob + calls["at_residual"] * oa) * n + calls["go"] * n)
        if n <= 24:                                         # every region checked against exhaustion: all clauses hold on it, and the regions cover the models exactly
            sat = lambda a: all(any(((a >> (v - 1)) & 1) == (p > 0) for v, p in cl) for cl in cls)
            pts = [a for r in fam_out for a in c.read_region(r, n)]
            models = [a for a in range(1 << n) if sat(a)]
            out.update(models=len(models), exact_disjoint_cover=sorted(pts) == models)
        else: out["models"] = None
    elif fam.startswith("tseitin"): pass
    return out


if __name__ == "__main__":
    a = sys.argv[1:]; prof = "--no-profile" not in a; a = [x for x in a if x != "--no-profile"]
    print(json.dumps(measure(a[0], a[1], a[2], int(a[3]), prof)))

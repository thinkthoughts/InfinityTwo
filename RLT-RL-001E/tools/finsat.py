"""001E mechanical checks of the corrected FIN-SAT(t) (Amendment 001). Structures are finite tables; every axiom is checked by
exhaustion over the structure's elements. Writes JSON to stdout. These are checks, not the Lean proofs."""
import itertools, json, random, sys


def sat(t, extra=0):
    """Saturating arithmetic on {0..t}, optionally with `extra` further fixed points of S above it (EC-5)."""
    n = t + 1 + extra; W = list(range(t + 1, n)); D = range(n)
    S = [min(x + 1, t) if x <= t else x for x in D]
    A = [[(min(x + y, t) if x <= t and y <= t else (y if y in W else x)) for y in D] for x in D]
    M = [[(min(x * y, t) if x <= t and y <= t else 0 if 0 in (x, y) and not (x in W and y in W) else (x if (x in W and y in W) else (y if y in W else x))) for y in D] for x in D]
    return dict(n=n, z=0, S=S, A=A, M=M)


def numerals(s, t):
    v = [s["z"]]
    for _ in range(t): v.append(s["S"][v[-1]])
    return v


def axioms(s, t, f3="F3p"):
    D, S, A, M, z = range(s["n"]), s["S"], s["A"], s["M"], s["z"]; num = numerals(s, t); T = num[t]
    inj = (lambda x, y: S[x] != S[y] or x == y) if f3 == "inj" else (lambda x, y: S[x] != S[y] or x == y or S[x] == T)
    return {"N": len(set(num)) == t + 1, "F1": set(num) == set(D), "F2": S[T] == T, "F3": all(inj(x, y) for x in D for y in D),
            "Q2": all(S[x] != z for x in D), "add_zero": all(A[x][z] == x for x in D), "add_succ": all(A[x][S[y]] == S[A[x][y]] for x in D for y in D),
            "mul_zero": all(M[x][z] == z for x in D), "mul_succ": all(M[x][S[y]] == A[M[x][y]][x] for x in D for y in D)}


def derived(z, S, n, t):
    """+ and × forced by the recursion equations when every element is a numeral (F1): computed along the numerals."""
    num = [z]
    for _ in range(t): num.append(S[num[-1]])
    if set(num) != set(range(n)): return None
    A = [[None] * n for _ in range(n)]; M = [[None] * n for _ in range(n)]
    for x in range(n):
        A[x][z] = x; M[x][z] = z
        for k in range(t): A[x][num[k + 1]] = S[A[x][num[k]]]
    for x in range(n):
        for k in range(t): M[x][num[k + 1]] = A[M[x][num[k]]][x]
    return dict(n=n, z=z, S=S, A=A, M=M)


def models(t, n, need, f3="F3p"):
    out = []
    for z in range(n):
        for S in itertools.product(range(n), repeat=n):
            s = derived(z, list(S), n, t) if "F1" in need else None
            if s is None:
                if "F1" in need: continue
                s = dict(n=n, z=z, S=list(S), A=None, M=None)
                a = {k: v for k, v in axioms_s(s, t, f3).items()}
            else: a = axioms(s, t, f3)
            if all(a.get(k, True) for k in need): out.append(s)
    return out


def axioms_s(s, t, f3):
    D, S, z = range(s["n"]), s["S"], s["z"]; num = numerals(s, t); T = num[t]
    inj = (lambda x, y: S[x] != S[y] or x == y) if f3 == "inj" else (lambda x, y: S[x] != S[y] or x == y or S[x] == T)
    return {"N": len(set(num)) == t + 1, "F2": S[T] == T, "F3": all(inj(x, y) for x in D for y in D), "Q2": all(S[x] != z for x in D)}


def iso_classes(ms, t):
    """Models up to isomorphism: with F1, an isomorphism must send numeral k to numeral k, so relabel by numerals."""
    keys = set()
    for s in ms:
        num = numerals(s, t); idx = {v: i for i, v in enumerate(num)}
        keys.add((tuple(idx[s["S"][v]] for v in num), tuple(tuple(idx[s["A"][a][b]] for b in num) for a in num), tuple(tuple(idx[s["M"][a][b]] for b in num) for a in num)))
    return len(keys)


ALL = ["N", "F1", "F2", "F3", "Q2", "add_zero", "add_succ", "mul_zero", "mul_succ"]
out = {}
out["ET-1'"] = {t: all(axioms(sat(t), t).values()) for t in range(1, 9)}
out["ET-2' finite part"] = {t: dict(models_up_to_size=t + 2, labelled=sum(len(models(t, n, ALL)) for n in range(1, t + 3)), classes=iso_classes([s for n in range(1, t + 3) for s in models(t, n, ALL)], t)) for t in range(1, 5)}
out["ET-2a / EC-10, t = 0"] = sum(len(models(0, n, ALL)) for n in range(1, 4))
out["ET-2b / EC-9, N independent"] = {t: dict(satisfies_all_but_N=[k for k, v in axioms(sat(t - 1), t).items() if not v] == ["N"]) for t in range(2, 9)}
out["ET-2c / EC-6b, F1 N F2 alone"] = {t: dict(labelled=sum(len(models(t, n, ["N", "F1", "F2", "add_zero", "add_succ", "mul_zero", "mul_succ"])) for n in range(1, t + 3)), with_all=sum(len(models(t, n, ALL)) for n in range(1, t + 3))) for t in range(1, 5)}
out["EC-5, F1 dropped"] = {t: {e: [k for k, v in axioms(sat(t, e), t).items() if not v] for e in (1, 2, 3)} for t in range(1, 6)}
out["EC-6, full injectivity"] = {t: sum(len(models(t, n, ALL, f3="inj")) for n in range(1, t + 3)) for t in range(1, 5)}


# ET-3a test: random bounded sentences; agreement of N and Sat_t on those without overflow
def term(r, vs, d):
    if d == 0 or r.random() < .3: return ("v", r.choice(vs)) if vs and r.random() < .6 else ("n", r.randrange(0, 5))
    return (r.choice("+*S"), term(r, vs, d - 1), term(r, vs, d - 1))
def form(r, vs, d):
    k = r.random()
    if d == 0 or k < .3: return ("=", term(r, vs, 2), term(r, vs, 2))
    if k < .5: return ("not", form(r, vs, d - 1))
    if k < .7: return (r.choice(("and", "or", "imp")), form(r, vs, d - 1), form(r, vs, d - 1))
    v = f"x{len(vs)}"; return (r.choice(("all", "ex")), v, r.randrange(0, 6), form(r, vs + [v], d - 1))
def ev_t(e, env, op, top):
    k = e[0]
    if k == "v": return env[e[1]]
    if k == "n": return op(e[1], None, "n")
    if k == "S": return op(ev_t(e[1], env, op, top), None, "S")
    return op(ev_t(e[1], env, op, top), ev_t(e[2], env, op, top), k)
def ev(f, env, op, top, rng):
    k = f[0]
    if k == "=": return ev_t(f[1], env, op, top) == ev_t(f[2], env, op, top)
    if k == "not": return not ev(f[1], env, op, top, rng)
    if k in ("and", "or", "imp"):
        a, b = ev(f[1], env, op, top, rng), ev(f[2], env, op, top, rng); return a and b if k == "and" else a or b if k == "or" else (not a) or b
    vals = rng(f[2]); g = (ev(f[3], {**env, f[1]: v}, op, top, rng) for v in vals); return all(g) if k == "all" else any(g)
def overflow(f, t):
    """Some quantifier bound exceeds t, or some subterm exceeds t in N under some choice of bound variables."""
    big = [False]
    def opN(a, b, k):
        v = a if k == "n" else a + 1 if k == "S" else a + b if k == "+" else a * b
        if v > t: big[0] = True
        return v
    def bounds(f):
        k = f[0]
        if k in ("all", "ex"): return max(f[2], bounds(f[3]))
        if k == "not": return bounds(f[1])
        if k in ("and", "or", "imp"): return max(bounds(f[1]), bounds(f[2]))
        return 0
    def walk(f, env):
        k = f[0]
        if k == "=": ev_t(f[1], env, opN, t); ev_t(f[2], env, opN, t)
        elif k == "not": walk(f[1], env)
        elif k in ("and", "or", "imp"): walk(f[1], env); walk(f[2], env)
        else:
            for v in range(f[2] + 1): walk(f[3], {**env, f[1]: v})
    walk(f, {}); return big[0] or bounds(f) > t
def opN(a, b, k): return a if k == "n" else a + 1 if k == "S" else a + b if k == "+" else a * b
def opS(t): return lambda a, b, k: min(a, t) if k == "n" else min(a + 1, t) if k == "S" else min(a + b, t) if k == "+" else min(a * b, t)
r = random.Random(20261222); res = {}
for t in (3, 5, 8):
    agree = dis = of_agree = of_dis = 0; example = None
    for _ in range(4000):
        f = form(r, [], 3); ofl = overflow(f, t)
        a = ev(f, {}, opN, t, lambda b: range(b + 1)); b = ev(f, {}, opS(t), t, lambda b: sorted({min(v, t) for v in range(b + 1)}))
        if ofl: of_agree += a == b; of_dis += a != b; example = example or (f if a != b else None)
        else: agree += a == b; dis += a != b
    res[t] = dict(no_overflow_agree=agree, no_overflow_disagree=dis, overflow_agree=of_agree, overflow_disagree=of_dis, overflow_counterexample=repr(example)[:200])
out["ET-3a test"] = res
json.dump(out, sys.stdout, indent=1, default=str); print()

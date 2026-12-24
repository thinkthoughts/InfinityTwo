#!/usr/bin/env python3
"""RLT-RL-003A instance generators, families F1-F12 (Registration Sec. 5.2, Amendment 001 Secs. 2, 8).

Archive generators are taken from the pinned 3SAT sources by AST extraction and run unmodified
in an isolated namespace; RLT-RL-002 generators from RLT-RL-002/tools/cost.py the same way.
Every clause is normalized (distinct variables, literals sorted by variable) and checked.

usage: gen.py UPSTREAM_DIR INFINITYTWO_DIR OUTDIR MC_BINARY
"""
import ast, hashlib, json, os, random, subprocess, sys
from collections import Counter
from pathlib import Path

UP, IT, OUT, MC = map(Path, sys.argv[1:5])
OUT.mkdir(parents=True, exist_ok=True)


def extract(path, names, extra=None):
    src = Path(path).read_text()
    tree = ast.parse(src)
    ns = {"random": random, "Counter": Counter}
    if extra:
        ns.update(extra)
    body = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
    assert {n.name for n in body} == set(names), (path, names)
    exec(compile(ast.Module(body=body, type_ignores=[]), str(path), "exec"), ns)
    return {k: ns[k] for k in names}


S = extract(UP / "3SAT/Scripts/S_lighthouse.py", ["planted", "tseitin"])
J = extract(UP / "3SAT/Scripts/J_adversarial.py", ["instance"])
C2 = extract(IT / "RLT-RL-002/tools/cost.py", ["disjoint", "signed", "chain", "rand3", "graph", "connected", "tseitin"])
COMMITTED = [UP / "3SAT/instances" / f"instance{i}.json" for i in (1, 2, 3)]


def normalize(clauses):
    """Sort each clause's literals by variable; reject repeated or complementary literals."""
    out, reordered = [], 0
    for c in clauses:
        c = [(int(v), 1 if int(s) > 0 else -1) for v, s in c]
        vs = [v for v, _ in c]
        if len(set(vs)) != len(vs):
            raise ValueError(f"not normalized: {c}")
        sc = sorted(c)
        reordered += sc != c
        out.append(sc)
    return out, reordered


INST = []


def emit(fam, params, n, clauses, orders=None, meta=None):
    cl, reordered = normalize(clauses)
    iid = fam + "-" + "-".join(f"{k}{v}" for k, v in params.items())
    d = {"id": iid, "family": fam, "params": params, "n": n, "m": len(cl), "clauses": cl,
         "normalization": {"checked": True, "clauses_reordered": reordered},
         "orders": orders or {}, "meta": meta or {}}
    canon = json.dumps({"n": n, "clauses": cl}, separators=(",", ":"))
    d["digest"] = hashlib.sha256(canon.encode()).hexdigest()
    INST.append(d)
    return d


def write_inst(d, path, order=None):
    with open(path, "w") as f:
        f.write(f"{d['n']} {d['m']}\n")
        for c in d["clauses"]:
            f.write(" ".join(str(v * s) for v, s in c) + " 0\n")
        if order is not None:
            f.write("order " + " ".join(str(v + 1) for v in order) + "\n")


def write_cnf(d, path):
    with open(path, "w") as f:
        f.write(f"p cnf {d['n']} {d['m']}\n")
        for c in d["clauses"]:
            f.write(" ".join(str(v * s) for v, s in c) + " 0\n")


def oracle_count(n, clauses):
    tmp = OUT / "_tmp.inst"
    write_inst({"n": n, "m": len(clauses), "clauses": clauses}, tmp)
    r = json.loads(subprocess.run([str(MC), "ex", str(tmp)], capture_output=True, text=True, check=True).stdout)
    return int(r["count"])


# ------------------------------------------------------------------ F1 disjoint positive
for m in list(range(1, 13)) + [16, 24, 32, 48, 64]:
    n, cl = C2["disjoint"](m)
    emit("F1", {"m": m}, n, cl)
# ------------------------------------------------------------------ F2 signed and relabelled
for seed in range(1, 21):
    for m in range(1, 9):
        n, cl = C2["signed"](m, seed)
        emit("F2", {"m": m, "seed": seed}, n, cl)
# ------------------------------------------------------------------ F3 overlapping chain
for m in range(1, 13):
    n, cl = C2["chain"](m)
    emit("F3", {"m": m}, n, cl)
# ------------------------------------------------------------------ F4 random, F5 density 10
NS = [10, 16, 20, 24, 30, 40]
for gen in ("archive", "independent"):
    for dens in (1, 2, 4, 4.26, 6, 8):
        for seed in (1, 2):
            for n in NS:
                if gen == "archive":
                    d = J["instance"](n, int(round(dens * n)), seed, False)
                    cl = d["clauses"]
                else:
                    _, cl = C2["rand3"](n, dens, seed)
                emit("F4", {"gen": gen, "d": dens, "seed": seed, "n": n}, n, cl)
for seed in (1, 2):
    for n in NS:
        _, cl = C2["rand3"](n, 10, seed)
        emit("F5", {"d": 10, "seed": seed, "n": n}, n, cl)
# ------------------------------------------------------------------ F6 planted (archive generator)
for dens in (2, 4.26):
    for n in (10, 16, 20, 24, 30):
        d = S["planted"](n, dens, 7)
        emit("F6", {"d": dens, "seed": 7, "n": n}, n, d["clauses"])
# ------------------------------------------------------------------ F7 committed instances
for p in COMMITTED:
    d = json.loads(p.read_text())
    emit("F7", {"name": p.stem}, d["n"], [[tuple(t) for t in c] for c in d["clauses"]],
         meta={"committed_solutions": len(d["solutions"])})
# ------------------------------------------------------------------ F8 Tseitin
for V in (6, 8, 10, 12, 16, 20, 30, 40):
    d = S["tseitin"](V)
    emit("F8", {"graph": "archive-mobius", "V": V}, d["n"], d["clauses"])
    for kind in ("prism", "random"):
        E = C2["graph"](kind, V, 1)
        n, cl = C2["tseitin"](E, V)
        emit("F8", {"graph": kind, "V": V}, n, cl)


# ------------------------------------------------------------------ F9 pigeonhole PHP(h+1, h), width <= 3
def php(h):
    var = lambda i, j: i * h + j + 1
    nv = (h + 1) * h
    cl = []
    for i in range(h + 1):
        lits = [(var(i, j), 1) for j in range(h)]
        if len(lits) <= 3:
            cl.append(lits)
        else:
            nv += 1; y = nv
            cl.append([lits[0], lits[1], (y, 1)])
            for t in range(2, len(lits) - 2):
                nv += 1
                cl.append([(y, -1), lits[t], (nv, 1)]); y = nv
            cl.append([(y, -1), lits[-2], lits[-1]])
    for j in range(h):
        for i in range(h + 1):
            for k in range(i + 1, h + 1):
                cl.append([(var(i, j), -1), (var(k, j), -1)])
    return nv, cl


for h in range(2, 8):
    n, cl = php(h)
    emit("F9", {"h": h}, n, cl, meta={"width_le": 3, "original_vars": (h + 1) * h})


# ------------------------------------------------------------------ F10 selector families (Amendment 001 Sec. 2)
def core2(k):
    return [[(1, 1), (k, 1)], [(1, 1), (k, -1)], [(1, -1), (k, -1)]] + [[(i, -1), (i + 1, 1)] for i in range(1, k)]


for k in (4, 6, 8, 10, 12, 14, 16, 18, 20):
    G = core2(k); s = k + 1
    cl = [c + [(s, 1)] for c in G]
    nat = list(range(k + 1))
    emit("F10a", {"k": k}, k + 1, cl,
         orders={"sel-first": [s - 1] + list(range(k)), "sel-last": nat},
         meta={"core": G, "core_vars": k, "selector": s, "projection": list(range(1, k + 2)), "aux": []})


def f10b(core_id, nG, G):
    s = nG + 1; nv = s; cl = []; aux = []
    for c in G:
        a, b, cc = c
        nv += 1; y = nv; aux.append(y)
        cl.append([a, b, (y, 1)]); cl.append([(y, -1), cc, (s, 1)])
    order_first = [s - 1] + list(range(nG)) + [y - 1 for y in aux]
    order_last = list(range(nG)) + [y - 1 for y in aux] + [s - 1]
    return emit("F10b", {"core": core_id}, nv, cl, orders={"sel-first": order_first, "sel-last": order_last},
                meta={"core": G, "core_vars": nG, "selector": s, "projection": list(range(1, nG + 2)), "aux": aux})


for V in (6, 8):
    d = S["tseitin"](V)
    f10b(f"tseitin{V}", d["n"], [[tuple(t) for t in c] for c in d["clauses"]])
for n0 in (10, 12):
    for seed in range(1, 50):
        _, G = C2["rand3"](n0, 10, seed)
        G, _ = normalize(G)
        if oracle_count(n0, G) == 0:
            f10b(f"rand{n0}s{seed}", n0, G)
            break


# ------------------------------------------------------------------ F11 unique model
def unique(n, seed):
    r = random.Random(seed)
    base = [r.choice((True, False)) for _ in range(n)]
    cl = []
    while True:
        for _ in range(4):
            vs = sorted(r.sample(range(1, n + 1), 3))
            lits = [(v, r.choice((1, -1))) for v in vs]
            if not any(base[v - 1] == (s > 0) for v, s in lits):
                j = r.randrange(3); v = lits[j][0]
                lits[j] = (v, 1 if base[v - 1] else -1)
            cl.append(lits)
        if oracle_count(n, cl) == 1:
            return cl, "".join("T" if b else "F" for b in base)


for n in (10, 14, 18, 22, 24):
    cl, w = unique(n, 11)
    emit("F11", {"n": n, "seed": 11}, n, cl, meta={"planted": w})
# ------------------------------------------------------------------ F12 order adversary: clause i on x_i, x_{i+m}, x_{i+2m}
for m in range(1, 9):
    emit("F12", {"m": m}, 3 * m, [[(i, 1), (i + m, 1), (i + 2 * m, 1)] for i in range(1, m + 1)])

# ------------------------------------------------------------------ registered extra orders (Amendment 002 Sec. 2)
for d in INST:
    n = d["n"]
    if d["family"] in ("F1", "F3", "F7", "F12") or (d["family"] == "F2" and d["params"]["seed"] <= 3):
        o = d["orders"]
        o.setdefault("natural", list(range(n)))
        o["reversed"] = list(range(n))[::-1]
        for rs in (1, 2, 3):
            p = list(range(n)); random.Random(rs).shuffle(p); o[f"random{rs}"] = p
        il = []
        for c in d["clauses"]:
            for v, _ in c:
                if v - 1 not in il:
                    il.append(v - 1)
        il += [v for v in range(n) if v not in il]
        o["clause-interleaved"] = il
    d["orders"].setdefault("natural", list(range(n)))
    d["orders"]["closing"] = "computed by composition.order_closing at run time"

OUT.mkdir(parents=True, exist_ok=True)
(OUT / "_tmp.inst").unlink(missing_ok=True)
with open(OUT / "instances.jsonl", "w") as f:
    for d in INST:
        f.write(json.dumps(d, separators=(",", ":")) + "\n")
for d in INST:
    write_cnf(d, OUT / f"{d['id']}.cnf")
print(json.dumps({"instances": len(INST), "by_family": Counter(d["family"] for d in INST)}))

"""Foundational commitment report, version 2 (RLT-RL-001E Amendment 002 §2). Version 1 (RLT-RL-001C/tools/rlt_report.py)
is imported and left unchanged. It judges no proof and changes nothing in RLT.

    python3 rlt_report2.py RLT_ROOT RLT_BINARY SCRATCH_DIR [FILE.rlt ...] > out.json   (no FILE: every library entry)

SCRATCH_DIR is a directory inside RLT_ROOT, relative to it, where generated refutations are written and checked.
Declared and used assumptions are reported separately, each with its own commitment."""
import json, re, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "RLT-RL-001C" / "tools"))
import rlt_report as v1
from rlt_report import parse, saturating, modulo, Q1, Q2, INJ, MISS, norm, numeral

# The registered axioms of RLT's arithmetic axiom sets, all true in the standard model.
TRUE_IN_N = {"q1_succ_inj", "q2_zero_ne_succ", "q3_zero_or_succ", "add_zero", "add_succ", "mul_zero", "mul_succ"}

# ---------------------------------------------------------------- surface syntax → fingerprint form
TOK = re.compile(r"\s*(∀|∃|¬|∧|∨|→|↔|=|\+|×|\*|\(|\)|\.|[A-Za-z_][A-Za-z0-9_]*|\d+)")


def tokens(s):
    out, i = [], 0
    while i < len(s):
        m = TOK.match(s, i)
        if not m: raise ValueError(f"cannot read {s[i:]!r}")
        out.append(m.group(1)); i = m.end()
        while i < len(s) and s[i].isspace(): i += 1
    return out


def num(n):
    e = ["0/0"]
    for _ in range(n): e = ["S/1", e]
    return e


class Surface:
    """RLT surface formulas: → right-associative and weakest, then ∨, ∧, ¬, =, +, ×; quantifier bodies extend right."""
    def __init__(self, s): self.t, self.i = tokens(s), 0
    def peek(self): return self.t[self.i] if self.i < len(self.t) else None
    def eat(self, x=None):
        v = self.peek()
        if x is not None and v != x: raise ValueError(f"expected {x}, found {v}")
        self.i += 1; return v
    def formula(self, env):
        if self.peek() in ("∀", "∃"):
            q = self.eat(); v = self.eat(); self.eat(".")
            return ["forall" if q == "∀" else "exists", self.formula([v] + env)]
        a = self.disj(env)
        if self.peek() == "→": self.eat(); return ["imp", a, self.formula(env)]
        return a
    def disj(self, env):
        a = self.conj(env)
        while self.peek() == "∨": self.eat(); a = ["or", a, self.conj(env)]
        return a
    def conj(self, env):
        a = self.unary(env)
        while self.peek() == "∧": self.eat(); a = ["and", a, self.unary(env)]
        return a
    def unary(self, env):
        if self.peek() == "¬": self.eat(); return ["imp", self.unary(env), "false"]
        if self.peek() in ("∀", "∃"): return self.formula(env)
        if self.peek() == "(":
            save = self.i
            try:
                self.eat("("); f = self.formula(env); self.eat(")")
                if self.peek() not in ("=", "+", "×", "*"): return f
            except ValueError: pass
            self.i = save
        a = self.term(env); self.eat("="); return ["=", a, self.term(env)]
    def term(self, env):
        a = self.factor(env)
        while self.peek() == "+": self.eat(); a = ["+/2", a, self.factor(env)]
        return a
    def factor(self, env):
        a = self.atom(env)
        while self.peek() in ("×", "*"): self.eat(); a = ["*/2", a, self.atom(env)]
        return a
    def atom(self, env):
        v = self.eat()
        if v == "(": a = self.term(env); self.eat(")"); return a
        if v.isdigit(): return num(int(v))
        if v in env: return f"#{env.index(v)}"
        raise ValueError(f"unknown symbol {v!r}")


def surface(s):
    p = Surface(s); f = p.formula([])
    if p.peek() is not None: raise ValueError(f"trailing {p.peek()!r}")
    return f


def declared(path):
    """(name, surface text) of every (assume ...) of a proof file."""
    return re.findall(r'\(assume\s+(\S+)\s+"((?:[^"\\]|\\.)*)"\)', Path(path).read_text())


# ---------------------------------------------------------------- truth in ℕ, for closed quantifier-free sentences
def closed(e):
    if isinstance(e, str): return not e.startswith("#")
    return all(closed(x) for x in e[1:])


def qfree(e): return isinstance(e, str) or (e[0] not in ("forall", "exists") and all(qfree(x) for x in e[1:]))


def nval(e):
    f = e[0].split("/")[0]; a = [nval(x) for x in e[1:]]
    return 0 if f == "0" else a[0] + 1 if f == "S" else a[0] + a[1] if f == "+" else a[0] * a[1]


def ntrue(e):
    if e == "false": return False
    k = e[0]
    if k == "=": return nval(e[1]) == nval(e[2])
    a, b = ntrue(e[1]), ntrue(e[2])
    return a and b if k == "and" else a or b if k == "or" else (not a) or b


def shown_true_in_N(e):
    if norm(e) in INJ or norm(e) in MISS: return "the form of Q1 or Q2"
    if closed(e) and qfree(e): return "closed, evaluated in ℕ" if ntrue(e) else None
    return None


# ---------------------------------------------------------------- refutation generator (kernel-checked)
def numeral_value(e):
    n = 0
    while isinstance(e, list) and e[0] == "S/1": n += 1; e = e[1]
    return n if e == ["0/0"] else None


def refutation(names, forms):
    """Steps refuting {injectivity of S as x+1, a false numeral equation, and Q2 or a distinct-numerals assumption}."""
    inj = next((n for n, f in zip(names, forms) if norm(f) == INJ[0]), None)
    miss = next((n for n, f in zip(names, forms) if norm(f) == MISS[0]), None)
    dist = {}
    for n, f in zip(names, forms):
        if isinstance(f, list) and f[0] == "imp" and f[2] == "false" and f[1][0] == "=":
            a, b = numeral_value(f[1][1]), numeral_value(f[1][2])
            if a is not None and b is not None and a != b: dist[(a, b)] = n
    eqn = None
    for n, f in zip(names, forms):
        if isinstance(f, list) and f[0] == "=":
            a, b = numeral_value(f[1]), numeral_value(f[2])
            if a is not None and b is not None and a != b: eqn = (n, a, b); break
    if not inj or not eqn: return None
    n0, p, q = eqn; S = []; lab = [0]
    def L(): lab[0] += 1; return f"r{lab[0]}"
    def plus_one(k):
        """a step proving (k + 1) = k+1, returns its label."""
        a, b, c, d = L(), L(), L(), L()
        S.extend([f"({a} (= (+ {k} 0) {k}) (inst add_zero (x {k})))", f"({b} (= (+ {k} 1) (S (+ {k} 0))) (inst add_succ (x {k}) (y 0)))",
                  f"({c} (= (S (+ {k} 0)) {k + 1}) (cong S {a}))", f"({d} (= (+ {k} 1) {k + 1}) (trans {b} {c}))"]); return d
    hi, lo = (p, q) if p > q else (q, p)
    cur = L(); S.append(f"({cur} (= {p} {q}) (hyp {n0}))")
    if p < q: nxt = L(); S.append(f"({nxt} (= {hi} {lo}) (symm {cur}))"); cur = nxt
    hq = L(); S.append(f"({hq} (forall x (forall y (imp (= (+ x 1) (+ y 1)) (= x y)))) (hyp {inj}))")
    while lo > 0:                                              # from hi = lo derive hi-1 = lo-1 by Q1
        a1, b1 = plus_one(hi - 1), plus_one(lo - 1)
        u, v, r, x, y, z = L(), L(), L(), L(), L(), L()
        S.extend([f"({u} (forall y (imp (= (+ {hi - 1} 1) (+ y 1)) (= {hi - 1} y))) (forall-elim {hq} {hi - 1}))",
                  f"({v} (imp (= (+ {hi - 1} 1) (+ {lo - 1} 1)) (= {hi - 1} {lo - 1})) (forall-elim {u} {lo - 1}))",
                  f"({r} (= {lo} (+ {lo - 1} 1)) (symm {b1}))", f"({x} (= (+ {hi - 1} 1) {lo}) (trans {a1} {cur}))",
                  f"({y} (= (+ {hi - 1} 1) (+ {lo - 1} 1)) (trans {x} {r}))", f"({z} (= {hi - 1} {lo - 1}) (imp-elim {v} {y}))"])
        cur, hi, lo = z, hi - 1, lo - 1
    zh = L(); S.append(f"({zh} (= 0 {hi}) (symm {cur}))")    # now hi = 0 with hi ≥ 1
    if miss:
        a1 = plus_one(hi - 1); m, w, r2, x2, f = L(), L(), L(), L(), L()
        S.extend([f"({m} (forall x (not (= 0 (+ x 1)))) (hyp {miss}))", f"({w} (not (= 0 (+ {hi - 1} 1))) (forall-elim {m} {hi - 1}))",
                  f"({r2} (= {hi} (+ {hi - 1} 1)) (symm {a1}))", f"({x2} (= 0 (+ {hi - 1} 1)) (trans {zh} {r2}))", f"({f} false (imp-elim {w} {x2}))"])
    elif (0, hi) in dist:
        m, f = L(), L(); S.extend([f"({m} (not (= 0 {hi})) (hyp {dist[(0, hi)]}))", f"({f} false (imp-elim {m} {zh}))"])
    elif (hi, 0) in dist:
        m, s2, f = L(), L(), L(); S.extend([f"({m} (not (= {hi} 0)) (hyp {dist[(hi, 0)]}))", f"({s2} (= {hi} 0) (symm {zh}))", f"({f} false (imp-elim {m} {s2}))"])
    else: return None
    g = L(); S.append(f"({g} (not (= 0 0)) (false-elim {f}))"); return S


def refute(root, exe, scratch, ident, pairs, forms):
    steps = refutation([n for n, _ in pairs], forms)
    if steps is None: return None
    rel = f"{scratch}/refute.{re.sub(r'[^A-Za-z0-9_.-]', '_', ident)}.{len(pairs)}.rlt"
    body = "\n".join(f'  (assume {n} "{t}")' for n, t in pairs)
    text = (f"; RLT-RL-001E reporter v2: generated refutation. Its authority is RLT's kernel replay alone.\n(rlt-proof\n  (id RL001E.refute)\n"
            f"  (convention NAT-DEF)\n  (goal \"¬(0 = 0)\")\n{body}\n  (mode conditional)\n  (axioms PEANO-ARITH)\n  (steps\n    " + "\n    ".join(steps) + "))\n")
    (Path(root) / rel).write_text(text)
    r = subprocess.run([exe, "deps", rel, "--format", "json"], cwd=root, capture_output=True, text=True)
    try: d = json.loads(r.stdout)["root"]
    except (json.JSONDecodeError, KeyError): return dict(path=rel, verdict="UNREADABLE")
    return dict(path=rel, verdict=d["verdict"], uses=[p["name"] for p in d["assumption_pairs"]], axioms_used=d["axioms_used"])


# ---------------------------------------------------------------- commitment of one set
_CACHE = {}


def structure(kind, n):
    """Candidate structures and their axiom table, built once."""
    if (kind, n) not in _CACHE:
        M = saturating(n) if kind == "sat" else modulo(n); _CACHE[(kind, n)] = (M, M.obeys())
    return _CACHE[(kind, n)]


def commitment(root, exe, scratch, ident, used_axioms, pairs, forms, top):
    """Saturating structures beyond those of version 1 are tried only when assumptions are present, since with none the
    used axioms alone decide, and version 1's list already covers that case."""
    hi = top + 2 if forms else 3
    cand = [structure("mod", 1)] + [structure("sat", t) for t in range(1, hi + 1)] + [structure("mod", n) for n in (2, 3)]
    size_ok = lambda M: M.n ** max([v1.depth(f) for f in forms] + [1]) <= v1.LIMIT
    for M, ob in cand:
        if size_ok(M) and all(ob[a] for a in used_axioms if a in ob) and all(M.true(f) for f in forms):
            out = dict(cls="finite model", model=M.name)
            if M.n == 1: out["note"] = "every equation holds in the one-element model"
            return out
    inj = Q1 in used_axioms or any(norm(f) in INJ for f in forms); miss = Q2 in used_axioms or any(norm(f) in MISS for f in forms)
    ref = refute(root, exe, scratch, ident, pairs, forms) if pairs else None
    if ref and ref.get("verdict") == "ACCEPT":
        return dict(cls="inconsistent", refutation=ref, basis="a conditional proof of ¬(0 = 0) under this set, accepted by RLT's kernel")
    if inj and miss:
        basis = [dict(axiom=a, basis="registered axiom, true in ℕ") for a in used_axioms if a in TRUE_IN_N]
        gaps = [a for a in used_axioms if a not in TRUE_IN_N]
        for (n, _), f in zip(pairs, forms):
            b = shown_true_in_N(f)
            if b: basis.append(dict(assumption=n, basis=b))
            else: gaps.append(n)
        if not gaps:
            return dict(cls="infinite models only", basis="no finite model: S is injective and misses 0 (Q1 and Q2); consistent: ℕ satisfies every formula", each=basis,
                        refutation_attempt=ref)
        return dict(cls="no finite model; consistency UNDETERMINED", not_shown_true_in_N=gaps, refutation_attempt=ref)
    return dict(cls="no small model found", refutation_attempt=ref)


def entry(root, exe, scratch, path, ident=None):
    r = subprocess.run([exe, "deps", path, "--format", "json"], cwd=root, capture_output=True, text=True)
    try: d = json.loads(r.stdout)["root"]
    except (json.JSONDecodeError, KeyError): return dict(id=ident, path=path, status="INCOMPLETE", reason=(r.stdout + r.stderr)[-200:])
    if d["verdict"] != "ACCEPT": return dict(id=ident, path=path, status="INCOMPLETE", reason=f"verdict {d['verdict']}")
    fp = d["fingerprint_text"]; goal = parse(re.search(r"^goal (.*)$", fp, re.M).group(1))
    used_fp = [parse(x) for x in re.findall(r"^assumption (.*)$", fp, re.M)]
    used_names = [p["name"] for p in d["assumption_pairs"]]
    decl = declared(Path(root) / path)
    try: decl_forms = {n: surface(t) for n, t in decl}
    except ValueError as exc: return dict(id=ident or d["proof_id"], path=path, status="INCOMPLETE", reason=f"surface parse: {exc}")
    mism = [n for n, f in zip(used_names, used_fp) if decl_forms.get(n) != f]
    if mism: return dict(id=ident or d["proof_id"], path=path, status="INCOMPLETE", reason=f"parser self-check failed for {mism}")
    used_ax = [a.strip() for a in d["axioms_used"].split(",") if a.strip() and "none" not in a]
    top = max([numeral(goal)] + [numeral(f) for f in decl_forms.values()])
    ident = ident or d["proof_id"]
    used_pairs = [(n, t) for n, t in decl if n in used_names]
    out = dict(id=ident, path=path, status="REPORTED", granted=d["axiom_set"], axioms_used=used_ax,
               declared=[n for n, _ in decl], used=used_names, unused=[n for n, _ in decl if n not in used_names],
               commitment_used=commitment(root, exe, scratch, ident, used_ax, used_pairs, [decl_forms[n] for n, _ in used_pairs], top),
               commitment_declared=commitment(root, exe, scratch, ident, used_ax, decl, [decl_forms[n] for n, _ in decl], top))
    return out


def main():
    root, exe, scratch, files = Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4:]
    (root / scratch).mkdir(parents=True, exist_ok=True)
    if files: rows = [entry(root, exe, scratch, f) for f in files]
    else:
        rows = []
        for y in sorted((root / "lib").rglob("*.yaml")):
            t = y.read_text(); rows.append(entry(root, exe, scratch, re.search(r"proof: \{path: ([^,]+),", t).group(1), re.search(r"^id: (\S+)", t, re.M).group(1)))
    json.dump(dict(format="rlt-rl-001c/rlt-report/2", entries=rows), sys.stdout, indent=1, ensure_ascii=False); print()


if __name__ == "__main__": main()

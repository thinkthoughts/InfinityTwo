"""Foundational dependency inventory of a lean4export file (format 3.1).

    python3 -I inventory.py EXPORT.ndjson NAME... > out.json

An independent reader: it shares no code with RLT-RV or the acceptance tools. It decides nothing about correctness.
Two closures per root (see REGISTRATION.md): `statement` follows types everywhere and values of definitions only;
`proof` follows everything. `statement_with_embedded_proofs` also follows theorems cited inside definitions."""
import hashlib, json, sys
from collections import defaultdict

PERMITTED = {"propext", "Quot.sound", "Classical.choice"}


class Export:
    def __init__(self, path):
        self.N = {0: ""}; self.L = {0: ("z",)}; self.E = {}; self.D = {}; self.records = 0; h = hashlib.sha256()
        with open(path, "rb") as f:
            for line in f:
                h.update(line); self.row(json.loads(line))
        self.sha256 = h.hexdigest(); self._c = {}; self._lit = {}

    def row(self, r):
        if "in" in r:
            k = "str" if "str" in r else "num"; v = r[k]; pre = self.N[v["pre"]]; t = str(v["str"] if k == "str" else v["i"])
            self.N[r["in"]] = f"{pre}.{t}" if pre else t
        elif "il" in r:
            i = r.pop("il"); (k, v), = r.items(); self.L[i] = ("p", self.N[v]) if k == "param" else ("s", v) if k == "succ" else (k, *v)
        elif "ie" in r:
            i = r.pop("ie"); (k, v), = r.items(); self.E[i] = (k, v)
        elif "meta" not in r:
            (k, v), = r.items(); self.records += 1; self.decl(k, v)

    def decl(self, k, v):
        if k == "inductive":
            names = [self.N[t["name"]] for t in v["types"]]; bundle = names + [self.N[c["name"]] for c in v["ctors"]] + [self.N[c["name"]] for c in v["recs"]]
            for t in v["types"]:
                n = self.N[t["name"]]
                self.D[n] = dict(kind="inductive", lp=t["levelParams"], type=t["type"], vals=[], bundle=bundle, ctors=[self.N[c] for c in t["ctors"]], fam=names, np=t["numParams"], flag=t["isRec"])
            for c in v["ctors"]: self.D[self.N[c["name"]]] = dict(kind="ctor", lp=c["levelParams"], type=c["type"], vals=[], bundle=names, np=c["numParams"])
            for c in v["recs"]: self.D[self.N[c["name"]]] = dict(kind="rec", lp=c["levelParams"], type=c["type"], vals=[x["rhs"] for x in c["rules"]], bundle=names)
        else:
            self.D[self.N[v["name"]]] = dict(kind=k, lp=v["levelParams"], type=v["type"], vals=[v["value"]] if "value" in v else [], bundle=[])

    def kids(self, i):
        k, v = self.E[i]
        return {"app": lambda: (v["fn"], v["arg"]), "lam": lambda: (v["type"], v["body"]), "forallE": lambda: (v["type"], v["body"]),
                "letE": lambda: (v["type"], v["value"], v["body"]), "proj": lambda: (v["struct"],), "mdata": lambda: (v["expr"],)}.get(k, lambda: ())()

    def consts(self, root):
        """{(name, level argument indices)} and {sort level indices} and largest Nat literal, by one walk of the shared term."""
        if root in self._c: return self._c[root]
        seen, st, cs, ss, big = {root}, [root], set(), set(), -1
        while st:
            i = st.pop(); k, v = self.E[i]
            if k == "const": cs.add((self.N[v["name"]], tuple(v["us"])))
            elif k == "sort": ss.add(v)
            elif k == "proj": cs.add((self.N[v["typeName"]], None))
            elif k == "natVal": cs.add(("Nat", ())); big = max(big, int(v))
            elif k == "strVal": cs.add(("String", ()))
            for j in self.kids(i):
                if j not in seen: seen.add(j); st.append(j)
        self._c[root] = (cs, ss, big); return self._c[root]

    def level(self, i, env):
        t = self.L[i]
        if t[0] == "z": return 0
        if t[0] == "s": return 1 + self.level(t[1], env)
        if t[0] == "p": return env[t[1]]
        a, b = self.level(t[1], env), self.level(t[2], env)
        return max(a, b) if t[0] == "max" or b else 0

    def closure(self, root, mode):
        """mode: statement | embedded | proof. Level arguments are carried from the root, which must have none."""
        d = self.D[root]; assert not d["lp"], "root is universe polymorphic"
        seen, st, top, big, missing = set(), [(root, ())], (0, root), -1, set()
        while st:
            n, us = st.pop()
            if (n, us) in seen: continue
            seen.add((n, us)); d = self.D.get(n)
            if d is None: missing.add(n); continue
            env = dict(zip((self.N[p] for p in d["lp"]), us)); parts = [d["type"]]
            if mode == "proof" or n != root and (d["kind"] != "thm" or mode == "embedded"): parts += d["vals"]
            for p in parts:
                cs, ss, b = self.consts(p); big = max(big, b)
                for s in ss:
                    x = self.level(s, env)
                    if x > top[0] or x == top[0] and n < top[1]: top = (x, n)  # ties: first name, whatever the hash seed
                for m, ls in cs:
                    if ls is None: st.append((m, us[-len(self.D[m]["lp"]):] if len(self.D[m]["lp"]) and len(us) >= len(self.D[m]["lp"]) else (0,) * len(self.D[m]["lp"])))
                    else: st.append((m, tuple(self.level(x, env) for x in ls)))
            for m in d["bundle"]:
                k = len(self.D[m]["lp"]); st.append((m, us[-k:] if k and k <= len(us) else (0,) * k))
        return {n for n, _ in seen} - missing, top, big, missing

    def recursive(self, n):
        """A constructor field of `n` mentions its own family; and whether the type lies outside Prop."""
        d = self.D[n]; rec = False
        for c in d["ctors"]:
            e = self.D[c]["type"]; pos = 0
            while self.E[e][0] == "forallE":
                v = self.E[e][1]
                if pos >= d["np"] and any(m in d["fam"] for m, _ in self.consts(v["type"])[0]): rec = True
                e = v["body"]; pos += 1
        e = d["type"]
        while self.E[e][0] == "forallE": e = self.E[e][1]["body"]
        return rec, not (self.E[e][0] == "sort" and self.L[self.E[e][1]][0] == "z")


def describe(x, names, top, big, missing):
    ind = [n for n in names if x.D[n]["kind"] == "inductive"]; ax = sorted(n for n in names if x.D[n]["kind"] == "axiom")
    rec = sorted(n for n in ind if x.recursive(n) == (True, True))
    kinds = defaultdict(int)
    for n in names: kinds[x.D[n]["kind"]] += 1
    return dict(declarations=len(names), kinds=dict(sorted(kinds.items())), recursive_types=rec, nat="Nat" in names, real="Real" in names,
                quotient=any(x.D[n]["kind"] == "quot" for n in names), axioms=ax, beyond_permitted=sorted(set(ax) - PERMITTED),
                max_sort=top[0], max_sort_at=top[1], largest_nat_literal=big, undeclared=sorted(missing))


def main():
    x = Export(sys.argv[1]); out = dict(format="rlt-rl-001b/inventory/1", export_sha256=x.sha256, records=x.records, theorems={})
    out["isRec_flag_disagreements"] = sorted(n for n, d in x.D.items() if d["kind"] == "inductive" and x.recursive(n)[0] != d["flag"])
    for r in sys.argv[2:]:
        t = {}
        for mode, key in (("statement", "statement"), ("embedded", "statement_with_embedded_proofs"), ("proof", "proof")):
            c = x.closure(r, mode); t[key] = describe(x, *c); t[key]["names_sha256"] = hashlib.sha256("\n".join(sorted(c[0])).encode()).hexdigest()
        out["theorems"][r] = t
    json.dump(out, sys.stdout, indent=1); print()


if __name__ == "__main__": main()

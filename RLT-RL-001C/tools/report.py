"""Foundational commitment report for Lean exports (RLT-RL-001C). It judges no proof.

    python3 -I report.py EXPORT.ndjson [--demonstrations FILE] NAME... > report.json

Layers: granted (by the theory), detected (in statement and proof), demonstrated (by a named witness in the same export).
Reads exports through the 001B reader, unchanged. Exit 2 with status INCOMPLETE or REFUSED when no report may be given."""
import importlib.util, json, sys
from pathlib import Path
_s = importlib.util.spec_from_file_location("inventory", Path(__file__).resolve().parents[2] / "RLT-RL-001B/tools/inventory.py")
inv = importlib.util.module_from_spec(_s); _s.loader.exec_module(inv)

GRANTED = ["infinite types, by inductive declaration (no axiom; `#print axioms` is silent)",
           "an unbounded hierarchy of universes, each larger than any type indexed by a member (no axiom)",
           "quantification over all propositions and predicates (impredicative Prop)", "function types over infinite domains", "quotient types"]
BLIND = ["infinity supplied as a hypothesis on a type variable", "whether a recursive type really is infinite (it is reported as a candidate)",
         "functions on infinite domains, beyond the domain itself being reported", "logical strength needed", "faithfulness of the export to its source"]
STATUS = ("NECESSARY", "REMOVABLE_BY_PROOF", "REMOVABLE_BY_RESTATEMENT")


class Refused(Exception): pass


class Reader(inv.Export):
    def target_sort(self, i, env):
        """n when expression i is `… → Sort n`, else None."""
        while self.E[i][0] == "forallE": i = self.E[i][1]["body"]
        return self.level(self.E[i][1], env) if self.E[i][0] == "sort" else None

    def ranges(self, root, env, strip=False):
        """Universe levels ranged over inside an expression: domains of ∀, and type-level arguments (as in `∃ α : Type`)."""
        if strip:
            while self.E[root][0] == "lam": root = self.E[root][1]["body"]
        out, seen, st = set(), {root}, [root]
        while st:
            i = st.pop(); k, v = self.E[i]; d = v["type"] if k == "forallE" else v["arg"] if k == "app" else None
            if d is not None: out.add(self.target_sort(d, env))
            for j in self.kids(i):
                if j not in seen: seen.add(j); st.append(j)
        return out - {None}

    def walk(self, root, mode):
        """As inventory.closure, keeping level arguments."""
        assert not self.D[root]["lp"]; seen, st, missing = set(), [(root, ())], set()
        while st:
            n, us = st.pop()
            if (n, us) in seen: continue
            d = self.D.get(n)
            if d is None: missing.add(n); continue
            seen.add((n, us)); env = dict(zip((self.N[p] for p in d["lp"]), us)); parts = [d["type"]]
            if mode == "proof" or n != root and d["kind"] != "thm": parts += d["vals"]
            for p in parts:
                for m, ls in self.consts(p)[0]:
                    k = len(self.D[m]["lp"]) if m in self.D else 0
                    st.append((m, (0,) * k if ls is None else tuple(self.level(x, env) for x in ls)))
            for m in d["bundle"]:
                k = len(self.D[m]["lp"]); st.append((m, us[-k:] if k and k <= len(us) else (0,) * k))
        return seen, missing

    def through(self, seen, root):
        """Definitions and stored fields, reached by the statement, that range over types."""
        out = set()
        for n, us in seen:
            d = self.D[n]; env = dict(zip((self.N[p] for p in d["lp"]), us))
            if n == root: continue
            if d["kind"] == "def" and any(x >= 1 for x in self.ranges(d["vals"][0], env, strip=True)): out.add(n)
            if d["kind"] == "ctor":
                e, pos = d["type"], 0
                while self.E[e][0] == "forallE":
                    s = self.target_sort(self.E[e][1]["type"], env)
                    if pos >= d["np"] and s: out.add(n)
                    e = self.E[e][1]["body"]; pos += 1
        return sorted(out)

    def detect(self, root):
        if root not in self.D or self.D[root]["kind"] != "thm": raise Refused(f"{root}: no such theorem in the export")
        out = {}
        for mode, key in (("statement", "statement"), ("proof", "proof")):
            names, top, big, m0 = self.closure(root, mode); seen, m1 = self.walk(root, mode)
            if m0 or m1: raise Refused(f"INCOMPLETE {root}: undeclared {sorted(m0 | m1)[:5]}")
            d = inv.describe(self, names, top, big, m0)
            out[key] = dict(recursive_types=d["recursive_types"], axioms=d["axioms"], beyond_permitted=d["beyond_permitted"], quotient=d["quotient"], max_sort=d["max_sort"])
            if mode == "statement":
                own = self.ranges(self.D[root]["type"], {}); th = self.through(seen, root)
                out[key] |= dict(universe_quantified=any(x >= 1 for x in own) or bool(th), universe_in_own_words=any(x >= 1 for x in own), universe_through=th, predicate_quantified=0 in own)
        return out


def demonstrate(x, demos, target):
    """Accept a demonstration only when its witness is a proved theorem here and shows what it is cited for."""
    out = []
    for d in demos:
        if d["target"] != target: continue
        if d["status"] not in STATUS: raise Refused(f"unknown status {d['status']}")
        for w in [d["witness"], *d.get("link", [])]:
            w_det = x.detect(w)
            if w_det["proof"]["beyond_permitted"]: raise Refused(f"witness {w} rests on {w_det['proof']['beyond_permitted']}")
        if d["status"].startswith("REMOVABLE"):
            det = x.detect(d["witness"])
            if d["commitment"] == "recursive_types" and (det["statement"]["recursive_types"] or det["proof"]["recursive_types"]): raise Refused(f"witness {d['witness']} still reaches a recursive type")
            if d["commitment"] == "axioms" and det["proof"]["axioms"]: raise Refused(f"witness {d['witness']} still reaches an axiom")
            if d["status"] == "REMOVABLE_BY_PROOF" and x.D[d["witness"]]["type"] != x.D[target]["type"]: raise Refused("the witness has another statement")
            if d["status"] == "REMOVABLE_BY_RESTATEMENT" and not d.get("link"): raise Refused("a restatement needs a proved link")
        out.append(d)
    return out


def report(x, target, demos=()):
    det = x.detect(target); s, p = det["statement"], det["proof"]; shown = demonstrate(x, demos, target)
    seen = [k for k in ("recursive_types", "axioms") if p[k]] + (["universe_quantified"] if s["universe_quantified"] else []) + (["predicate_quantified"] if s["predicate_quantified"] else []) + (["quotient"] if p["quotient"] else [])
    return dict(target=target, granted=GRANTED, detected=det, demonstrated={k: next(([d for d in shown if d["commitment"] == k] for _ in [0] if any(d["commitment"] == k for d in shown)), "UNDETERMINED") for k in seen},
                summary=("detected: " + ", ".join(seen) if seen else "no registered commitment detected") + "; the theory grants the listed items whether or not they are used", blind_spots=BLIND)


def main():
    a = sys.argv[1:]; demos = []
    if "--demonstrations" in a: i = a.index("--demonstrations"); demos = json.loads(Path(a[i + 1]).read_text()); del a[i:i + 2]
    x = Reader(a[0])
    try: r = [report(x, n, demos) for n in a[1:]]
    except Refused as e: print(json.dumps(dict(status="INCOMPLETE" if str(e).startswith("INCOMPLETE") else "REFUSED", reason=str(e)))); return 2
    print(json.dumps(dict(format="rlt-rl-001c/report/1", theory="Lean 4.37.0-rc1", export_sha256=x.sha256, granted=GRANTED, blind_spots=BLIND, reports=[{k: v for k, v in t.items() if k not in ("granted", "blind_spots")} for t in r]), indent=1)); return 0


if __name__ == "__main__": sys.exit(main())

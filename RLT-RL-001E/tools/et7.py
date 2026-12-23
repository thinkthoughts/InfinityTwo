"""RLT-RL-001E ET-7 (Amendment 002 §3): the 118 library goals of 001C that use Q1 and Q2, under FIN-SAT(t_g).
    python3 et7.py RLT_ROOT RLT_BINARY LIBRARY_REPORT.json SCRATCH_DIR > et7.json
SCRATCH_DIR is relative to RLT_ROOT; goal files and certificates are written there."""
import json, os, re, resource, signal, subprocess, sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "RLT-RL-001C" / "tools"))
from rlt_report import parse, saturating, depth, LIMIT
PER_GOAL, BUDGET, CAP = 60, 1800, 4 * 1024 ** 3


def gamma(t):
    g = [(f"n{i}_{j}", f"¬({i} = {j})") for i in range(t + 1) for j in range(i + 1, t + 1)]
    s = f"x = {t}"
    for k in range(t - 1, -1, -1): s = f"(x = {k} ∨ {s})" if k else f"x = 0 ∨ {s}"
    return g + [("f1", "∀x. (" + s + ")"), ("f2", f"{t + 1} = {t}"), ("f3", f"∀x. ∀y. (x + 1 = y + 1 → (x = y ∨ x + 1 = {t}))"),
                ("q2", "∀x. ¬(0 = x + 1)")]


def numval(e):
    n = 0
    while isinstance(e, list) and e[0] == "S/1": n += 1; e = e[1]
    return n if e == ["0/0"] else None


def bound_of(e):
    """b if e is (= #0 0) ∨ … ∨ (= #0 b) in order, else None."""
    ks = []
    while isinstance(e, list) and e[0] == "or": ks.append(e[1]); e = e[2]
    ks.append(e); vals = []
    for k in ks:
        if not (isinstance(k, list) and k[0] == "=" and k[1] == "#0" and numval(k[2]) is not None): return None
        vals.append(numval(k[2]))
    return vals[-1] if vals == list(range(len(vals))) else None


def bounded(e):
    if isinstance(e, str): return True
    if e[0] in ("forall", "exists"):
        b = e[1]; want = "imp" if e[0] == "forall" else "and"
        return isinstance(b, list) and b[0] == want and bound_of(b[1]) is not None and bounded(b[2])
    return all(bounded(x) for x in e[1:])


def overflow(e, t, env=()):
    """True if a bound exceeds t or some subterm exceeds t in ℕ for some choice of the bound variables."""
    def val(x):
        if isinstance(x, str): return env[int(x[1:])]
        f = x[0].split("/")[0]; a = [val(y) for y in x[1:]]
        return 0 if f == "0" else a[0] + 1 if f == "S" else a[0] + a[1] if f == "+" else a[0] * a[1]
    def sub(x):
        if isinstance(x, list) and x[0].split("/")[0] in ("S", "+", "*"):
            return val(x) > t or any(sub(y) for y in x[1:])
        return isinstance(x, str) and val(x) > t
    if isinstance(e, str): return False
    if e[0] == "=": return sub(e[1]) or sub(e[2])
    if e[0] in ("forall", "exists"):
        b = bound_of(e[1][1])
        return b > t or any(overflow(e[1][2], t, (k,) + tuple(env)) for k in range(b + 1))
    return any(overflow(x, t, env) for x in e[1:])


def limit(): resource.setrlimit(resource.RLIMIT_AS, (CAP, CAP)); os.setsid()


def prove(root, exe, goal_rel, cert_rel):
    t0 = time.time()
    p = subprocess.Popen([exe, "prove", goal_rel, "--out", cert_rel], cwd=root, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, preexec_fn=limit)
    try: out, err = p.communicate(timeout=PER_GOAL)
    except subprocess.TimeoutExpired:
        os.killpg(p.pid, signal.SIGKILL); p.communicate(); return dict(outcome="TIMEOUT", wall_s=round(time.time() - t0, 1))
    w = round(time.time() - t0, 1); txt = out + err
    if p.returncode < 0 or "memory allocation" in txt or "MemoryError" in txt: return dict(outcome="OOM", wall_s=w, exit=p.returncode)
    if p.returncode == 0:
        c = subprocess.run([exe, "check", cert_rel], cwd=root, capture_output=True, text=True)
        v = re.search(r"^verdict\s+(\S+)", c.stdout, re.M)
        return dict(outcome="PROVED" if v and v.group(1) == "ACCEPT" else "ERROR", wall_s=w, replay=v.group(1) if v else c.stdout[-200:],
                    assumptions_used=(re.search(r"^assumptions\s+(.*)$", c.stdout, re.M) or [None, None])[1])
    if p.returncode == 1: return dict(outcome="NOT_FOUND_WITHIN_BOUNDS", wall_s=w, note=" ".join(l for l in txt.splitlines() if "budget" in l or "limit" in l)[:200])
    return dict(outcome="ERROR", wall_s=w, exit=p.returncode, message=txt.strip()[-300:])


def main():
    root, exe, rep, scratch = Path(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
    (root / scratch).mkdir(parents=True, exist_ok=True)
    rows = [e for e in json.load(open(rep))["entries"] if e.get("commitment") == "infinite models only"]
    goals = []
    for e in rows:
        src = (root / e["path"]).read_text()
        gs = re.search(r'\(goal "((?:[^"\\]|\\.)*)"\)', src).group(1); conv = re.search(r"\(convention (\S+)\)", src).group(1)
        d = json.loads(subprocess.run([exe, "deps", e["path"], "--format", "json"], cwd=root, capture_output=True, text=True).stdout)["root"]
        g = parse(re.search(r"^goal (.*)$", d["fingerprint_text"], re.M).group(1)); k = depth(g); tg = None; skipped = []
        for t in range(1, 215):
            if (t + 1) ** max(k, 1) > LIMIT: skipped.append(t); continue
            if saturating(t).true(g): tg = t; break
        goals.append(dict(id=e["id"], path=e["path"], convention=conv, goal=gs, quantifier_depth=k, t_g=tg, t_not_evaluated=skipped[:3],
                          bounded=bounded(g), overflow_at_t_g=(overflow(g, tg) if bounded(g) and tg else None)))
    goals.sort(key=lambda r: (r["t_g"] if r["t_g"] is not None else 10 ** 6, r["id"])); spent = 0.0
    for r in goals:
        t = r["t_g"]
        if t is None: r["rlt"] = dict(outcome="NOT_RUN", reason="no t ≤ 214 found"); continue
        r["fol"] = dict(provable_from_FIN_SAT_t_g=True, basis="ET-3b (Lean), since Sat_t_g satisfies the goal",
                        et3a_class="bounded, no overflow at t_g" if r["bounded"] and not r["overflow_at_t_g"] else
                        "bounded, overflows at t_g" if r["bounded"] else "outside ET-3a's class: agreement with ℕ not certified by ET-3a; true in ℕ by its Q proof")
        if spent + PER_GOAL > BUDGET: r["rlt"] = dict(outcome="NOT_RUN", reason="budget"); continue
        name = re.sub(r"[^A-Za-z0-9_.-]", "_", r["id"]); gr, cr = f"{scratch}/{name}.goal", f"{scratch}/{name}.rlt"
        body = "\n".join(f'  (assume {n} "{s}")' for n, s in gamma(t))
        (root / gr).write_text(f'; RLT-RL-001E ET-7: library goal {r["id"]} under Γ = FIN-SAT({t}).\n(rlt-goal\n  (id RL001E.ET7.{name})\n  (convention {r["convention"]})\n'
                               f'  (goal "{r["goal"]}")\n  (mode conditional)\n{body}\n  (axioms PEANO-ARITH))\n')
        (root / cr).unlink(missing_ok=True)
        r["rlt"] = prove(root, exe, gr, cr); r["rlt"]["declared_assumptions"] = len(gamma(t)); spent += r["rlt"]["wall_s"]
        print(r["id"], t, r["rlt"]["outcome"], r["rlt"]["wall_s"], file=sys.stderr, flush=True)
    json.dump(dict(format="rlt-rl-001e/et7/1", per_goal_s=PER_GOAL, budget_s=BUDGET, cap_bytes=CAP, spent_s=round(spent, 1), goals=goals),
              sys.stdout, indent=1, ensure_ascii=False); print()


if __name__ == "__main__": main()

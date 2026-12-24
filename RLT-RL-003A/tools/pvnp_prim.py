#!/usr/bin/env python3
"""RLT-RL-003A: pvnp magnitudes (H-13, H-14, F13) and the primitive chain (H-12).

usage: pvnp_prim.py WORK RL3                 driver: writes WORK/out/pvnp.jsonl, WORK/out/prim.jsonl
       pvnp_prim.py child UP KIND ARG MODE   one measurement, printed as JSON
Upstream modules are imported from the pinned scratch clones, unmodified.
"""
import json, os, subprocess, sys, time


# ------------------------------------------------------------------ CInt: MODEL-UNIT and MODEL-LOG charges (Amendment 001 Sec. 3.1)
class CH:
    unit = 0
    log = 0


def _l(x):
    x = int.__abs__(x)
    return max(1, int.bit_length(x))


def _wrap(name, reflected=False):
    base = getattr(int, name)
    def f(a, b):
        if not isinstance(b, int) or isinstance(b, bool):
            return NotImplemented
        CH.unit += 1; CH.log += _l(a) + _l(b)
        r = base(a, b)
        return CInt(r) if isinstance(r, int) and not isinstance(r, bool) else r
    return f


def _wrapc(name):
    base = getattr(int, name)
    def f(a, b):
        if not isinstance(b, int):
            return NotImplemented
        CH.unit += 1; CH.log += _l(a) + _l(b)
        return base(a, b)
    return f


class CInt(int):
    __hash__ = int.__hash__
    def __neg__(a): CH.unit += 1; CH.log += _l(a); return CInt(int.__neg__(a))
    def __abs__(a): CH.unit += 1; CH.log += _l(a); return CInt(int.__abs__(a))
    def __pos__(a): return a


for _n in ("__add__", "__radd__", "__sub__", "__rsub__", "__mul__", "__rmul__", "__floordiv__", "__rfloordiv__", "__mod__", "__rmod__"):
    setattr(CInt, _n, _wrap(_n))
for _n in ("__lt__", "__le__", "__gt__", "__ge__", "__eq__", "__ne__"):
    setattr(CInt, _n, _wrapc(_n))

WORKED = [-7, -3, -2, 5, 8]


def child(UP, kind, arg, mode):
    sys.path.insert(0, os.path.join(UP, "pvnp", "Scripts"))
    if mode == "tracemalloc":
        import tracemalloc; tracemalloc.start()
    out = {"kind": kind, "arg": arg, "mode": mode}
    if kind == "h13":                      # E_surplus.resolve on C_reading.assertion(n)
        import C_reading as CR, E_surplus as E
        n = int(arg); X = CR.assertion(n, 1, seed=1000 * n)
        t0 = time.process_time(); occ, work = E.resolve(X); t = time.process_time() - t0
        out.update({"X": X, "n": n, "occupancy_keys": len(occ), "occupancy_entries": sum(len(v) for v in occ.values()),
                    "work": work, "cpu_s": t, "predicted_entries": 2 ** n})
    elif kind in ("h14-read", "h14-ceil"):  # C_reading.resolve on scaled assertions, int and CInt
        import C_reading as CR
        b, base = arg.split(":", 1); b = int(b); base = json.loads(base)
        X = [v * (1 << b) for v in base]
        t0 = time.process_time(); r = CR.resolve(X); t = time.process_time() - t0
        CH.unit = CH.log = 0
        Xc = [CInt(v) for v in X]
        rc = CR.resolve(Xc)
        same = json.dumps(r, sort_keys=True, default=int) == json.dumps(rc, sort_keys=True, default=int)
        out.update({"b": b, "base": base, "decision": r["decision"], "ceiling": r["ceiling"], "archive_ram": r["ram"], "archive_acts": r["acts"],
                    "cpu_s": t, "model_unit": CH.unit, "model_log": CH.log, "K8_same_output": same,
                    "max_bits": max(int.bit_length(abs(v)) for v in X)})
    elif kind == "h14-unary":              # E_surplus.resolve: unary constitution on scaled WORKED
        import E_surplus as E
        b = int(arg); X = [v * (1 << b) for v in WORKED]
        t0 = time.process_time(); occ, work = E.resolve(X); t = time.process_time() - t0
        out.update({"b": b, "work": work, "cpu_s": t, "occupancy_keys": len(occ)})
    elif kind == "h12":
        import importlib.util
        p = os.path.join(UP, "relational-lysis-primitive", "Scripts", "Appendix A.py")
        s = importlib.util.spec_from_file_location("appA", p); A = importlib.util.module_from_spec(s); s.loader.exec_module(A)
        rows = []
        for N in (1, 2, 3, 4, 5, 8, 16, 64):
            S = A.build_solved_state(N)
            strata, conj, cur = [], [], S
            while isinstance(cur, A.Between):
                strata.append(cur); conj.append(cur.conjugate); cur = cur.prevailing
            # docstring: the conjugate is "held by reference" to the reflected prior sector; test object identity
            ref_prior = sum(1 for i in range(len(strata) - 1) if conj[i] is strata[i + 1])
            fresh_terms = sum(1 for c in conj[:-1] if isinstance(c, A.Term))
            raw = len({id(x) for x in strata} | {id(x) for x in conj} | {id(cur)})
            rows.append({"N": N, "strata": len(strata), "conjugates_identical_to_prior_stratum": ref_prior,
                         "conjugates_fresh_terms": fresh_terms, "distinct_conjugate_objects": len({id(c) for c in conj}),
                         "raw_identities": raw, "constituents_reported": A.constituents(S), "expected_2N_plus_1": 2 * N + 1,
                         "fields": sorted(vars(strata[0]).keys())})
        out["rows"] = rows
    if mode == "tracemalloc":
        out["tracemalloc_peak_live_bytes"] = tracemalloc.get_traced_memory()[1]
    print(json.dumps(out, separators=(",", ":"), default=int))


def driver(WORK, RL3):
    WORK, RL3 = os.path.abspath(WORK), os.path.abspath(RL3)
    OUT = os.path.join(WORK, "out"); os.makedirs(OUT, exist_ok=True)
    RUNNER = os.path.join(RL3, "c", "runner"); UP = os.path.join(WORK, "up")
    me = os.path.abspath(__file__)
    def run(kind, arg, mode="plain", tmo=300):
        rj = os.path.join(WORK, "tmp", f"pv-{time.monotonic_ns()}.json")
        p = subprocess.run([RUNNER, str(tmo), "4096", rj, "--", "python3", "-I", me, "child", UP, kind, str(arg), mode], capture_output=True, text=True)
        meas = json.load(open(rj)); os.unlink(rj)
        if meas["class"] == "EXIT_N" and "MemoryError" in p.stderr:
            meas["class"] = "OOM"
        res = json.loads(p.stdout) if meas["class"] == "EXIT_0" else None
        rec = {"kind": kind, "arg": arg, "mode": mode, "measured": meas, "result": res}
        if not res: rec["stderr"] = p.stderr[-1500:]
        with open(os.path.join(OUT, "pvnp.jsonl" if kind != "h12" else "prim.jsonl"), "a") as f:
            f.write(json.dumps(rec, separators=(",", ":"), default=int) + "\n")
        return meas["class"], res
    run("h12", "0")
    # H-13: n = 4 ... until the first limit
    for n in range(4, 25):
        c, _ = run("h13", n)
        run("h13", n, "tracemalloc") if c == "EXIT_0" else None
        if c != "EXIT_0": break
    # H-14: worked assertion and SECOND, b = 0 ... 256 step 8
    sys.path.insert(0, os.path.join(UP, "pvnp", "Scripts"))
    import C_reading as CR
    for base in (WORKED, CR.SECOND):
        for b in range(0, 257, 8):
            c, _ = run("h14-read", f"{b}:{json.dumps(base)}")
            if c != "EXIT_0": break
    # ceiling-reaching assertions: the first three of families() whose reading reaches the ceiling
    ceil = []
    for fam, n, g, X in CR.families():
        if CR.resolve(X)["ceiling"]:
            ceil.append(X)
        if len(ceil) == 3: break
    for X in ceil:
        for b in range(0, 257, 8):
            c, _ = run("h14-ceil", f"{b}:{json.dumps(X)}")
            if c != "EXIT_0": break
    # unary constitution
    for b in range(0, 257, 4):
        c, _ = run("h14-unary", b)
        if c != "EXIT_0": break


if __name__ == "__main__":
    if sys.argv[1] == "child":
        child(*sys.argv[2:6])
    else:
        driver(sys.argv[1], sys.argv[2])

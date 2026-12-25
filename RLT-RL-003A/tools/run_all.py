#!/usr/bin/env python3
"""RLT-RL-003A developer run: SAT families F1-F12, every method, every task, under Amendment 001 and 002.

usage: run_all.py WORK RL3 [STAGES]
  WORK  directory holding up/ (pinned scratch clones), inst/ (gen.py output), ext/ (cadical, drat-trim)
  RL3   the RLT-RL-003A folder (tools/, c/)
  STAGES comma list of: oracle,sat,closing,c,py,trace   (default: all)
Writes WORK/out/*.jsonl. Every process runs under c/runner (300 s, 4096 MiB).
"""
import json, os, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

WORK, RL3 = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
STAGES = set((sys.argv[3] if len(sys.argv) > 3 else "oracle,sat,closing,c,py,trace").split(","))
OUT = WORK / "out"; OUT.mkdir(exist_ok=True); TMP = WORK / "tmp"; TMP.mkdir(exist_ok=True)
MC, RUNNER, CHECK, SHIM = RL3 / "c/mc", RL3 / "c/runner", RL3 / "c/check_model", RL3 / "c/shim.so"
CHILD = RL3 / "tools/mpy_child.py"
CADICAL, DRAT = WORK / "ext/cadical/build/cadical", WORK / "ext/drat-trim/drat-trim"
INSTF = WORK / "inst/instances.jsonl"
TIMEOUT, MEMCAP = 300, 4096
# Amendment 002 Sec. 3: thresholds of the skip rule
PY_COMP_MAX_CALLS = 1_000_000
PY_PROD_MAX_NODES = 1_000_000
PY_ENUM_MAX_MODELS = 1_000_000
CL_ENUMALL_MAX = 30_000_000
CL_BT_MAX_MODELS = 300_000
C_ENUM_MAX_MODELS = 50_000_000
TRACE_PLAIN_MAX_S = 60

I = [json.loads(l) for l in open(INSTF)]
DONE = {}
for _n in ("c", "py"):
    _p = OUT / f"{_n}.jsonl"
    if _p.exists():
        for _l in open(_p):
            _r = json.loads(_l); DONE[(_n, _r["id"], _r["method"], _r.get("mode", "c"))] = _r
BYID = {d["id"]: d for d in I}


def series_key(d):
    p = dict(d["params"])
    for k in ("m", "n", "V", "h", "k"):
        p.pop(k, None)
    return d["family"] + ":" + json.dumps(p, sort_keys=True)


def size_of(d):
    return (d["n"], d["m"])


def run(cmd, env=None, tag="r"):
    rj = TMP / f"{tag}-{os.getpid()}-{time.monotonic_ns()}.json"
    e = dict(os.environ); e.update(env or {})
    p = subprocess.run([str(RUNNER), str(TIMEOUT), str(MEMCAP), str(rj), "--"] + [str(c) for c in cmd],
                       capture_output=True, text=True, env=e)
    meas = json.loads(rj.read_text()); rj.unlink()
    if meas["class"] == "EXIT_N" and "MemoryError" in p.stderr:
        meas["class"] = "OOM"
    res = None
    if meas["class"] == "EXIT_0":
        try:
            res = json.loads(p.stdout.strip().splitlines()[-1])
        except Exception:
            meas["class"] = "OTHER"
    if res and res.get("error") == "OOM":
        meas["class"] = "OOM"
    return meas, res, p.stderr[-2000:]


def log(name, rec):
    k = (name, rec["id"], rec.get("method", name), rec.get("mode", "c"))
    if k in DONE:
        return
    DONE[k] = rec
    with open(OUT / f"{name}.jsonl", "a") as f:
        f.write(json.dumps(rec, separators=(",", ":")) + "\n")


def inst_file(d, order_key, order):
    p = TMP / f"{d['id']}.{order_key}.inst"
    with open(p, "w") as f:
        f.write(f"{d['n']} {d['m']}\n")
        for c in d["clauses"]:
            f.write(" ".join(str(v * s) for v, s in c) + " 0\n")
        f.write("order " + " ".join(str(v + 1) for v in order) + "\n")
    return p


def cnf(d):
    return WORK / "inst" / f"{d['id']}.cnf"


def load(name):
    p = OUT / f"{name}.jsonl"
    return [json.loads(l) for l in open(p)] if p.exists() else []


# ------------------------------------------------------------------ oracle (O-EX), n <= 24
def st_oracle():
    def one(d):
        if d["n"] > 24:
            log("oracle", {"id": d["id"], "class": "NOT_APPLICABLE", "reason": "n > 24"}); return
        args = [MC, "ex", inst_file(d, "natural", list(range(d["n"])))]
        if "projection" in d["meta"]:
            args += d["meta"]["projection"]
        meas, res, err = run(args, tag="ex")
        log("oracle", {"id": d["id"], "measured": meas, "result": res})
    with ThreadPoolExecutor(2) as ex:
        list(ex.map(one, I))


# ------------------------------------------------------------------ O-SAT with DRAT; certificates
def st_sat():
    def one(d):
        proof = TMP / f"{d['id']}.drat"
        e = dict(os.environ)
        rj = TMP / f"sat-{d['id']}.json"
        p = subprocess.run([str(RUNNER), str(TIMEOUT), str(MEMCAP), str(rj), "--", str(CADICAL), "-q", "--no-binary", str(cnf(d)), str(proof)],
                           capture_output=True, text=True)
        meas = json.loads(rj.read_text()); rj.unlink()
        code = meas["exit"]
        verdict = {10: "SAT", 20: "UNSAT"}.get(code, "UNKNOWN")
        if meas["class"] == "EXIT_N" and code in (10, 20):
            meas["class"] = "EXIT_0"
        rec = {"id": d["id"], "method": "O-SAT", "measured": meas, "verdict": verdict}
        if verdict == "SAT":
            p2 = subprocess.run([str(CADICAL), "-q", "--no-binary", str(cnf(d))], capture_output=True, text=True)
            vals = [int(x) for l in p2.stdout.splitlines() if l.startswith("v") for x in l.split()[1:]]
            w = "".join("T" if v > 0 else "F" for v in sorted([v for v in vals if v != 0], key=abs))
            rec["witness"] = w
            c = subprocess.run([str(CHECK), str(cnf(d)), w], capture_output=True, text=True)
            rec["witness_check"] = c.stdout.strip()
        if verdict == "UNSAT":
            rj2 = TMP / f"drat-{d['id']}.json"
            q = subprocess.run([str(RUNNER), str(TIMEOUT), str(MEMCAP), str(rj2), "--", str(DRAT), str(cnf(d)), str(proof)], capture_output=True, text=True)
            m2 = json.loads(rj2.read_text()); rj2.unlink()
            rec["drat"] = {"measured": m2, "verified": "s VERIFIED" in q.stdout, "proof_bytes": proof.stat().st_size, "proof_lines": sum(1 for _ in open(proof))}
            rec["drat"]["tail"] = [l for l in q.stdout.splitlines() if l.startswith("s ")]
        stats = subprocess.run([str(CADICAL), "-v", "--no-binary", str(cnf(d))], capture_output=True, text=True).stdout
        for key in ("decisions", "conflicts", "propagations"):
            for l in stats.splitlines():
                if l.startswith(f"c {key}:"):
                    rec[key] = int(l.split()[2]); break
        proof.unlink(missing_ok=True)
        log("sat", rec)
    with ThreadPoolExecutor(2) as ex:
        list(ex.map(one, I))


# ------------------------------------------------------------------ order_closing for every instance (M-PY)
def st_closing():
    def one(d):
        meas, res, err = run(["python3", "-I", CHILD, WORK / "up", INSTF, d["id"], "closing", "plain"], tag="cl")
        log("closing", {"id": d["id"], "measured": meas, "result": res, "stderr": err if not res else ""})
    with ThreadPoolExecutor(2) as ex:
        list(ex.map(one, I))


def closing_order(d):
    for r in CLOSING:
        if r["id"] == d["id"] and r["result"]:
            return r["result"]["order_value"]
    return None


def orders_of(d):
    o = {k: v for k, v in d["orders"].items() if isinstance(v, list)}
    co = closing_order(d)
    if co is not None:
        o["closing"] = co
    return o


def comp_allowed(d):
    """Registration Sec. 8: A-COMP m <= 8 on F1/F2, n <= 30 elsewhere."""
    if d["family"] in ("F1", "F2"):
        return d["params"]["m"] <= 8
    return d["n"] <= 30


# ------------------------------------------------------------------ C methods
def st_c():
    oracle = {r["id"]: r for r in load("oracle")}
    jobs = {}
    for d in I:
        jobs.setdefault(series_key(d), []).append(d)
    def series(ds):
        ds = sorted(ds, key=size_of)
        stopped = {}
        for d in ds:
            ok = oracle.get(d["id"], {}).get("result")
            # O-CNT first: gives the count that gates enumeration
            def go(method, args, env=None, key=None):
                key = key or method
                prior = DONE.get(("c", d["id"], method, "c"))
                if prior is not None:
                    if prior.get("measured", {}).get("class") in ("TIMEOUT", "OOM"):
                        stopped[key] = d["id"]
                    elif prior.get("class") == "BOUNDED" and "series stopped" in prior.get("reason", ""):
                        stopped[key] = prior["reason"]
                    return prior.get("result")
                if stopped.get(key):
                    log("c", {"id": d["id"], "method": method, "class": "BOUNDED", "reason": f"series stopped at {stopped[key]}"}); return None
                meas, res, err = run(args, env, tag="c")
                rec = {"id": d["id"], "method": method, "measured": meas, "result": res}
                if meas["class"] in ("TIMEOUT", "OOM"):
                    stopped[key] = d["id"]
                if not res and meas["class"] not in ("TIMEOUT", "OOM"):
                    rec["stderr"] = err
                log("c", rec)
                return res
            nat = inst_file(d, "natural", list(range(d["n"])))
            cn = go("O-CNT", [MC, "cnt", nat])
            count = int(cn["count"]) if cn else None
            enum_ok = count is not None and count <= C_ENUM_MAX_MODELS
            for ok_, ov in orders_of(d).items():
                f = inst_file(d, ok_, ov)
                if comp_allowed(d):
                    go(f"A-COMP@{ok_}", [MC, "compose", f], {"MC_ENUM": "1"} if enum_ok else {}, key=f"comp@{ok_}")
                else:
                    log("c", {"id": d["id"], "method": f"A-COMP@{ok_}", "class": "BOUNDED", "reason": "registered size limit (Registration Sec. 8)"})
                if ok_ in ("natural", "closing"):
                    go(f"O-BDD@{ok_}", [MC, "bdd", f], {"MC_ENUM": "1"} if enum_ok else {}, key=f"bdd@{ok_}")
            go("O-DPLL:first", [MC, "dpll", nat], {"MC_STOP": "first"})
            if enum_ok:
                ranks = f"0,{count // 2},{max(count - 1, 0)}" if count else ""
                go("O-DPLL:all", [MC, "dpll", nat], {"MC_NTH": ranks} if ranks else {})
            else:
                log("c", {"id": d["id"], "method": "O-DPLL:all", "class": "NOT_RUN_PREDICTED", "predictor": {"count": cn["count"] if cn else None}})
            go("O-CE1", [MC, "ce1", nat], {"MC_ENUM": "1"} if enum_ok else {})
    with ThreadPoolExecutor(2) as ex:
        list(ex.map(series, jobs.values()))


# ------------------------------------------------------------------ Python methods (upstream, unmodified)
def cres(iid, method):
    for r in CREC.get(iid, []):
        if r.get("method") == method and r.get("result"):
            return r["result"]
    return None


def st_py(trace=False):
    jobs = {}
    for d in I:
        jobs.setdefault(series_key(d), []).append(d)
    modes = (os.environ.get("TRACE_MODES", "profile,lines,tracemalloc,shim").split(",")) if trace else ["plain"]
    plain = {}
    if trace:
        for r in load("py"):
            if r.get("mode") == "plain":
                plain[(r["id"], r["method"])] = r
    def series(ds):
        ds = sorted(ds, key=size_of)
        stopped = {}
        for d in ds:
            if trace and not in_trace_subset(d):
                continue
            cn = cres(d["id"], "O-CNT")
            count = int(cn["count"]) if cn else None
            def go(method, args, env, mode):
                key = method
                prior = DONE.get(("py", d["id"], method, mode))
                if prior is not None:
                    if prior.get("measured", {}).get("class") in ("TIMEOUT", "OOM"):
                        stopped[key] = d["id"]
                    elif prior.get("class") == "BOUNDED" and "series stopped" in prior.get("reason", ""):
                        stopped[key] = prior["reason"]
                    return
                if stopped.get(key):
                    log("py", {"id": d["id"], "method": method, "mode": mode, "class": "BOUNDED", "reason": f"series stopped at {stopped[key]}"}); return
                if trace:
                    pr = plain.get((d["id"], method))
                    if not pr or pr.get("measured", {}).get("class") != "EXIT_0" or pr["measured"]["user_s"] > TRACE_PLAIN_MAX_S:
                        return
                e = dict(env)
                if mode == "shim":
                    so = TMP / f"shim-{d['id']}-{method.replace(':', '_').replace('@', '_')}.json"
                    e["SHIM_OUT"] = str(so)
                # correction C-3: the shim is preloaded into the measured process only (through env, which execs it),
                # never into the runner, whose own exit would otherwise overwrite SHIM_OUT
                pre = ["env", f"LD_PRELOAD={SHIM}", "PYTHONMALLOC=malloc", f"SHIM_OUT={e['SHIM_OUT']}"] if mode == "shim" else []
                meas, res, err = run(pre + args, e, tag="py")
                rec = {"id": d["id"], "method": method, "mode": mode, "measured": meas, "result": res}
                if mode == "shim":
                    so = Path(e["SHIM_OUT"])
                    rec["shim"] = json.loads(so.read_text()) if so.exists() else None; so.unlink(missing_ok=True)
                if meas["class"] in ("TIMEOUT", "OOM"):
                    stopped[key] = d["id"]
                if not res and meas["class"] not in ("TIMEOUT", "OOM"):
                    rec["stderr"] = err
                log("py", rec)
            for mode in modes:
                # A-COMP
                for ok_ in orders_of(d):
                    method = f"A-COMP@{ok_}"
                    c = cres(d["id"], method)
                    if not comp_allowed(d):
                        if mode == "plain": log("py", {"id": d["id"], "method": method, "mode": mode, "class": "BOUNDED", "reason": "registered size limit"})
                        continue
                    if not c or c["calls_go"] > PY_COMP_MAX_CALLS:
                        if mode == "plain": log("py", {"id": d["id"], "method": method, "mode": mode, "class": "NOT_RUN_PREDICTED", "predictor": {"mc_calls_go": c["calls_go"] if c else None}})
                        continue
                    env = {"MPY_ENUM": "1"} if count is not None and count <= PY_ENUM_MAX_MODELS else {}
                    go(method, ["python3", "-I", CHILD, WORK / "up", INSTF, d["id"], "comp", mode, ok_], env, mode)
                # A-PROD
                c = cres(d["id"], "O-DPLL:all") or None
                nodes = (c["ledger"]["branches"] + c["ledger"]["forced"] + c["ledger"]["emitted"]) if c else None
                if nodes is None or nodes > PY_PROD_MAX_NODES:
                    if mode == "plain": log("py", {"id": d["id"], "method": "A-PROD", "mode": mode, "class": "NOT_RUN_PREDICTED", "predictor": {"mc_nodes": nodes}})
                else:
                    ranks = f"0,{count // 2},{count - 1}" if count else ""
                    env = {"MPY_ENUM": "1"} if count <= PY_ENUM_MAX_MODELS else {}
                    go("A-PROD", ["python3", "-I", CHILD, WORK / "up", INSTF, d["id"], "prod", mode, "natural", ranks], env, mode)
                # A-CL
                for name in ("enumerate_all", "davis_putnam", "dpll_jw", "cdcl"):
                    method = f"A-CL:{name}"
                    if name == "enumerate_all":
                        okk = (1 << min(d["n"], 62)) * d["m"] <= CL_ENUMALL_MAX
                        pred = {"2^n*m": (1 << d["n"]) * d["m"]}
                    else:
                        okk = count is not None and count <= CL_BT_MAX_MODELS and d["n"] <= 40
                        pred = {"count": count, "n": d["n"]}
                    if not okk:
                        if mode == "plain": log("py", {"id": d["id"], "method": method, "mode": mode, "class": "NOT_RUN_PREDICTED", "predictor": pred})
                        continue
                    go(method, ["python3", "-I", CHILD, WORK / "up", INSTF, d["id"], "cl:" + name, mode], {}, mode)
    with ThreadPoolExecutor(2) as ex:
        list(ex.map(series, jobs.values()))


TRACE_FAMILIES = {"F1", "F3", "F7", "F9", "F10a", "F10b", "F11", "F12"}


def in_trace_subset(d):
    """Amendment 002 Sec. 4."""
    p = d["params"]
    if d["family"] in TRACE_FAMILIES:
        return True
    if d["family"] == "F2":
        return p["seed"] == 1
    if d["family"] == "F4":
        return p["gen"] == "independent" and p["seed"] == 1 and p["d"] in (2, 4.26)
    if d["family"] == "F8":
        return p["graph"] == "archive-mobius"
    return False


if "oracle" in STAGES: st_oracle()
if "sat" in STAGES: st_sat()
if "closing" in STAGES: st_closing()
CLOSING = load("closing")
if "c" in STAGES: st_c()
CREC = {}
for r in load("c"):
    CREC.setdefault(r["id"], []).append(r)
if "py" in STAGES: st_py(False)
if "trace" in STAGES: st_py(True)

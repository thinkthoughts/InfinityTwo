#!/usr/bin/env python3
"""M-PY child, Correction 004 (rules R-01 and R-02): mpy_child.py of candidate 8a02d03 with two changes.
  R-01  A-COMP DECIDE takes the first cube the family yields, next(iter(family)), as O-CE1 and the C transcription
        do; the sealed child scanned for min(fl). A-PROD DECIDE is unchanged (produce_first is the first in its order).
  R-02  ENUM ends when every model is materialized in a list; hashing for certification is a separate CERTIFY phase.
        This matches A-CL, whose hashing was already outside its ENUM phase.
Every other line is the sealed child.

M-PY child: run one upstream method on one instance, from a pinned scratch clone, unmodified.

usage: mpy_child.py UPSTREAM_DIR INSTANCES_JSONL INSTANCE_ID METHOD MODE [ORDER] [NTH_RANKS]
  METHOD  comp | prod | closing | cl:enumerate_all | cl:davis_putnam | cl:dpll_jw | cl:cdcl
  MODE    plain | profile | lines | tracemalloc | shim   (shim: LD_PRELOAD set by the driver)
Prints one JSON object. Phase CPU from time.process_time; bookkeeping (loading, JSON, hashing for
certification) is outside the construction phases and inside the ENUM phase, as Amendment 002 Sec. 1 says.
"""
import json, os, sys, time

UP, INSTF, IID, METHOD, MODE = sys.argv[1:6]
ORDER = sys.argv[6] if len(sys.argv) > 6 else "natural"
RANKS = [int(x) for x in sys.argv[7].split(",")] if len(sys.argv) > 7 and sys.argv[7] else []
SCRIPTS = os.path.join(UP, "3SAT", "Scripts")
sys.path.insert(0, SCRIPTS)
sys.path.insert(0, os.path.join(UP, "3SAT"))

d = None
with open(INSTF) as f:
    for line in f:
        if line.startswith('{"id":"' + IID + '"'):
            d = json.loads(line); break
assert d is not None, IID
n = d["n"]
clauses = [[tuple(t) for t in c] for c in d["clauses"]]
UPFILES = {os.path.realpath(os.path.join(SCRIPTS, x)) for x in os.listdir(SCRIPTS)}

M64 = (1 << 64) - 1
W = max(1, (n + 63) // 64)


def mix(z):
    z = (z + 0x9e3779b97f4a7c15) & M64
    z = ((z ^ (z >> 30)) * 0xbf58476d1ce4e5b9) & M64
    z = ((z ^ (z >> 27)) * 0x94d049bb133111eb) & M64
    return z ^ (z >> 31)


class H:
    def __init__(s): s.sum = 0; s.xor = 0; s.n = 0
    def add(s, a):
        k = 0
        for i in range(W):
            k = mix(k ^ ((a >> (64 * i)) & M64))
        s.sum = (s.sum + k) & M64; s.xor ^= k; s.n += 1
    def out(s): return {"enum_count": s.n, "enum_hsum": f"{s.sum:x}", "enum_hxor": f"{s.xor:x}", "enum_symbols": s.n * n}


def word(a): return "".join("T" if (a >> i) & 1 else "F" for i in range(n))
def unword(w): return sum(1 << i for i, ch in enumerate(w) if ch == "T")


calls, lines = {}, [0]


def prof(frame, event, arg):
    if event == "call":
        fn = os.path.realpath(frame.f_code.co_filename)
        if fn in UPFILES:
            k = os.path.basename(fn) + ":" + frame.f_code.co_name
            calls[k] = calls.get(k, 0) + 1


def tracer(frame, event, arg):
    fn = os.path.realpath(frame.f_code.co_filename)
    if fn not in UPFILES:
        return None
    def local(fr, ev, a):
        if ev == "line":
            lines[0] += 1
        return local
    return local


phases = {}
if MODE == "tracemalloc":
    import tracemalloc
    tracemalloc.start()


def phase(name, fn):
    if MODE == "tracemalloc":
        tracemalloc.reset_peak()
    if MODE == "profile":
        sys.setprofile(prof)
    if MODE == "lines":
        sys.settrace(tracer)
    t0 = time.process_time()
    r = fn()
    t = time.process_time() - t0
    sys.setprofile(None); sys.settrace(None)
    rec = {"cpu_s": round(t, 6)}
    if MODE == "tracemalloc":
        rec["tracemalloc_peak_live_bytes"] = tracemalloc.get_traced_memory()[1]
    phases[name] = rec
    return r


out = {"id": IID, "method": METHOD, "mode": MODE, "order": ORDER, "n": n, "m": len(clauses)}

if METHOD in ("comp", "closing"):
    import composition as C
    termini = [C.residual_terminus(c, n) for c in clauses]
    if METHOD == "closing" or ORDER == "closing":
        class CountingList(list):
            iters = 0
            def __iter__(self):
                for x in list.__iter__(self):
                    CountingList.iters += 1
                    yield x
        tl = CountingList(termini)
        order = phase("order_closing", lambda: C.order_closing(n, tl))
        out["order_closing_termini_iterations"] = CountingList.iters
        out["order_closing_predicted"] = n * len(termini) + len(termini) * n * (n + 1) // 2
        out["order_value"] = order
    else:
        order = d["orders"][ORDER]
    if METHOD == "comp":
        fam, held = phase("construct", lambda: C.compose(n, termini, order))
        out["cubes"] = len(fam); out["held"] = held
        fl = list(fam)
        def decide():
            if not fl:
                return {"sat": 0, "witness": ""}
            # R-01: first cube the family yields; no scan over the family
            r = next(iter(fam))
            return {"sat": 1, "witness": word(next(C.read_region(r, n)))}
        out.update(phase("decide", decide))
        out["count"] = str(phase("count", lambda: sum(1 << C.free_count(r, n) for r in fl)))
        if os.environ.get("MPY_ENUM"):
            def enum():
                return [a for r in fl for a in C.read_region(r, n)]          # R-02: materialize only
            models = phase("enum", enum)
            def certify():
                h = H()
                for a in models:
                    h.add(a)
                return h.out()
            out.update(phase("certify", certify)); del models
        if list(order) == list(range(n)) and fl:
            def nth():
                # cubes fix a prefix of x1..xn; ascending lexicographic (F before T) by their written prefix
                key = lambda r: C.region_str(r, n).replace("*", "")
                srt = sorted(fl, key=lambda r: [0 if ch == "F" else 1 for ch in C.region_str(r, n) if ch != "*"])
                pre = [0]
                for r in srt:
                    pre.append(pre[-1] + (1 << C.free_count(r, n)))
                N = pre[-1]; res = []
                import bisect
                for rk in (0, N // 2, N - 1):
                    j = bisect.bisect_right(pre, rk) - 1
                    r = srt[j]; off = rk - pre[j]
                    fixed, value = r
                    free = [p for p in range(n) if not (fixed >> p) & 1]
                    a = value
                    for i, p in enumerate(free):
                        if (off >> (len(free) - 1 - i)) & 1:
                            a |= 1 << p
                    res.append(word(a))
                return res
            out["nth"] = phase("nth", nth)

elif METHOD == "prod":
    import production as P
    import resolution as R
    from conventions import Ledger
    bnds = R.boundaries({"clauses": clauses})
    ledgers = {}
    def run(name, fn):
        led = Ledger()
        r = phase(name, lambda: fn(led))
        ledgers[name] = {k: getattr(led, k) for k in Ledger.__slots__}
        return r
    a = run("decide", lambda led: P.produce_first(n, bnds, led))
    out["sat"] = int(a is not None); out["witness"] = word(a) if a is not None else ""
    out["count"] = str(run("count", lambda led: P.produce_count(n, bnds, led)))
    if os.environ.get("MPY_ENUM"):
        def enum(led):
            return list(P.produce(n, bnds, led))                             # R-02: materialize only
        models = run("enum", enum)
        def certify():
            h = H()
            for a in models:
                h.add(a)
            return h.out()
        out.update(phase("certify", certify)); del models
    if RANKS:
        out["nth_native"] = [word(x) if x is not None else "" for x in
                             [run(f"nth_native_{i}", lambda led, i=i: P.produce_nth(i, n, bnds, led)) for i in RANKS]]
    out["ledger"] = ledgers

elif METHOD.startswith("cl:"):
    import methods as MT
    fn = getattr(MT, METHOD[3:])
    c, models = phase("enum", lambda: fn(n, clauses))
    h = H()
    for w in models:
        h.add(unword(w))
    out.update(h.out())
    out["sat"] = int(bool(models)); out["witness"] = models[0] if models else ""
    out["count"] = str(len(models))
    out["archive_charge"] = {k: getattr(c, k) for k in type(c).__slots__}
    out["archive_charge"]["total"] = c.total

out["phases"] = phases
if MODE == "profile":
    out["calls"] = calls
if MODE == "lines":
    out["upstream_line_events"] = lines[0]
print(json.dumps(out, separators=(",", ":")))

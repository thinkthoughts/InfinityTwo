"""One run of RLT-RL-004A, in its own process under the registered limits. Prints one JSON record.
usage: python3 -I -B child.py JOB.json"""
import hashlib, json, os, resource, subprocess, sys, time
from fractions import Fraction
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if hasattr(sys, 'set_int_max_str_digits'):
    sys.set_int_max_str_digits(0)
import load, meter as MT
from methods import METHODS

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


class NonCanonical(Exception): pass


def line(r, out, M):
    if not isinstance(out, list) or len(out) != M:
        raise NonCanonical('request %d: %s values' % (r, len(out) if isinstance(out, list) else type(out).__name__))
    parts = []
    for x in out:
        if type(x) is not Fraction:
            raise NonCanonical('request %d: a value of type %s' % (r, type(x).__name__))
        parts.append('%d/%d' % (x.numerator, x.denominator))   # Fraction guarantees lowest terms and q > 0
    return ('%d\t%s\n' % (r, ' '.join(parts))).encode()


def o4(V, k, Q, out):
    """O-4 invariants: total kept; values within [min V, max V]/Q; uniform data fixed; for even M the alternating sum negated per stage."""
    M = len(V); fails = []
    if sum(out) != Fraction(sum(V), Q): fails.append('total')
    lo, hi = Fraction(min(V), Q), Fraction(max(V), Q)
    if any(x < lo or x > hi for x in out): fails.append('bounds')
    if len(set(V)) == 1 and any(x != Fraction(V[0], Q) for x in out): fails.append('uniform')
    if M % 2 == 0:
        a0 = Fraction(sum(V[i] * (-1) ** i for i in range(M)), Q); ak = sum(out[i] * (-1) ** i for i in range(M))
        if ak != a0 * (-1) ** k: fails.append('alternating')
    return fails


# ---------------- D-2 persistent representation, by the canonical encoding of §5.4 ----------------
def ser_bits(v, seen):
    t = type(v)
    if t is int or t is bool: return MT.ell(v) + 8
    if t is Fraction: return MT.ell(v.numerator) + MT.ell(v.denominator) + 16
    if t is str: return 8 * len(v)
    if isinstance(v, (list, tuple, dict)):
        if id(v) in seen: return 0
        seen.add(id(v))
        if isinstance(v, dict): return sum(ser_bits(str(a), seen) + ser_bits(b, seen) for a, b in v.items())
        return sum(ser_bits(x, seen) for x in v)
    return 0


def ser_json(v):
    t = type(v)
    if t is Fraction: return '%d/%d' % (v.numerator, v.denominator)
    if isinstance(v, dict): return {str(a): ser_json(b) for a, b in v.items()}
    if isinstance(v, (list, tuple)): return [ser_json(x) for x in v]
    return v


def persist(method, cell, state, ns):
    M, Q, vecs, reqs = cell['M'], cell['Q'], cell['V'], cell['req']
    if method == 'RL':
        vid, k = reqs[-1]
        plain = load.build('measured')[0]
        obj = dict(plain['rl_construct'](M, vecs[vid], Q, k))
    elif method == 'RL-R':
        obj = [dict(b) for b in state.values()]
    else:
        obj = {'M': M, 'V': vecs, 'Q': Q, 'k': [k for _, k in reqs]}
        if state: obj['C'] = [[a, b] for a, b in state.items()]
    bits = ser_bits(obj, set())
    nbytes = len(json.dumps(ser_json(obj), sort_keys=True, separators=(',', ':')))
    return bits, nbytes


# ---------------- methods ----------------
def run_method(job):
    cell, method, mode = job['cell'], job['method'], job['mode']
    M, Q, vecs, reqs = cell['M'], cell['Q'], cell['V'], cell['req']
    rec = {}
    h = hashlib.sha256(); nbytes = 0
    if mode == 'measured':
        tm = load.Timer()
        ns, _, author = load.build('measured', timer=tm, mutant=job.get('mutant'))
        serve = ns[METHODS[method]]; state = {}; per = []; o4f = []; p9 = []
        for r, (vid, k) in enumerate(reqs):
            tm.begin(); out = serve(state, vid, vecs[vid], k, Q); acc = tm.end()
            per.append({p: acc[p] for p in ('COLD', 'CACHE', 'INSTANTIATE')})
            b = line(r, out, M); h.update(b); nbytes += len(b)
            f = o4(vecs[vid], k, Q, out)
            if f: o4f.append([r] + f)
        if method in ('RL', 'RL-R'):                       # P-9: upstream and base-branch exchange_core agree
            nb, _, _ = load.build('measured', xc='base')
            for vid, k in reqs:
                Vf = [Fraction(v) for v in vecs[vid]]
                p9.append(ns['heat_read'](Vf, k) == nb['heat_read'](Vf, k))
            rec['P9'] = 'PASS' if all(p9) else 'FAIL'
        ru = resource.getrusage(resource.RUSAGE_SELF)
        rec.update(measured=per, proc_cpu_s=ru.ru_utime + ru.ru_stime, maxrss_kb=ru.ru_maxrss, O4=o4f, author_ops=author)
    else:
        mt = MT.Meter(gcd_charge=job.get('gcd_charge', True))
        ns, lint, author = load.build('model', meter=mt, mutant=job.get('mutant'))
        serve = ns[METHODS[method]]; state = {}; per = []; acc_fail = 0
        mt.exclude = {id(v) for v in vecs}
        mt.stop = sys._getframe()
        for r, (vid, k) in enumerate(reqs):
            before = mt.totals(); keys = set(state)
            out = serve(state, vid, vecs[vid], k, Q)
            mt.phase('NONE'); after = mt.totals()
            d = {p: [after[p][i] - before[p][i] for i in range(3)] for p in ('COLD', 'CACHE', 'INSTANTIATE')}
            per.append(d)
            if set(state) - keys and d['CACHE'][0] == 0: acc_fail += 1
            b = line(r, out, M); h.update(b); nbytes += len(b)
        if any(mt.charge['NONE']): raise RuntimeError('charges outside a phase: %r' % mt.charge['NONE'])
        pb, pbytes = persist(method, cell, state, ns)
        rec.update(model=per, kinds=mt.kinds, gcd_events=mt.gcd_events, peak_live_bits=mt.peak_live_bits,
                   cum_alloc_bits=mt.cum_alloc_bits, persist_bits=pb, persist_bytes=pbytes, accounting_fail=acc_fail,
                   lint=lint, author_ops=author)
    rec.update(status='OK', out_sha256=h.hexdigest(), out_bytes=nbytes)
    return rec


# ---------------- oracles ----------------
def finish_oracle(reqs, table, M):
    h = hashlib.sha256(); n = 0
    for r, (vid, k) in enumerate(reqs):
        b = line(r, table[(vid, k)], M); h.update(b); n += len(b)
    return {'status': 'OK', 'out_sha256': h.hexdigest(), 'out_bytes': n}


def run_o3(job):
    """O-3: integer stepping of 2^k-scaled numerators in C with GMP; canonical fractions by mpq_canonicalize."""
    cell = job['cell']; M, Q, vecs, reqs = cell['M'], cell['Q'], cell['V'], cell['req']
    txt = ['%d %d %d' % (M, Q, len(vecs))] + [' '.join(map(str, v)) for v in vecs]
    txt += [str(len(reqs))] + ['%d %d' % (vid, k) for vid, k in reqs]
    p = subprocess.run([job['o3_binary']], input=('\n'.join(txt) + '\n').encode(), capture_output=True)
    if p.returncode != 0: raise RuntimeError('o3 exit %d: %s' % (p.returncode, p.stderr[:200]))
    table = {}
    for ln in p.stdout.decode().splitlines():
        a = ln.split(' '); vid, k = int(a[0]), int(a[1])
        table[(vid, k)] = [Fraction(int(x.split('/')[0]), int(x.split('/')[1])) for x in a[2:]]
    rec = finish_oracle(reqs, table, M); ru = resource.getrusage(resource.RUSAGE_CHILDREN)
    rec['proc_cpu_s'] = ru.ru_utime + ru.ru_stime
    return rec


def run_o2(job):
    """O-2: exhaustive enumeration of every left/right sequence of k transfers (branching search, k <= 20)."""
    cell = job['cell']; M, Q, vecs, reqs = cell['M'], cell['Q'], cell['V'], cell['req']
    table = {}; examined = 0
    for vid, k in reqs:
        if (vid, k) in table: continue
        cnt = [0] * M
        for mask in range(1 << k):
            cnt[(2 * bin(mask).count('1') - k) % M] += 1; examined += 1
        V = vecs[vid]
        table[(vid, k)] = [Fraction(sum(cnt[d] * V[(i + d) % M] for d in range(M)), (1 << k) * Q) for i in range(M)]
    rec = finish_oracle(reqs, table, M); rec['alternatives_examined'] = examined
    return rec


def run_o1(job):
    """O-1: the Lean-checked trajectories and the archive's stated reading, as literal tables (fixtures.json)."""
    cell = job['cell']; fx = json.load(open(os.path.join(ROOT, 'fixtures.json')))[cell['fixture']]
    table = {}
    for vid, k in cell['req']:
        row = fx['stages'][str(k)]
        table[(vid, k)] = [Fraction(int(x.split('/')[0]), int(x.split('/')[1])) for x in row]
    return finish_oracle(cell['req'], table, cell['M'])


def main():
    job = json.load(open(sys.argv[1]))
    t0 = time.perf_counter()
    try:
        cell = job['cell']
        if cell['M'] < 3 or any(k < 0 for _, k in cell['req']):
            rec = {'status': 'REFUSED', 'reason': 'domain: M >= 3 and k >= 0 required'}
        elif job['kind'] == 'method': rec = run_method(job)
        elif job['kind'] == 'O-3': rec = run_o3(job)
        elif job['kind'] == 'O-2': rec = run_o2(job)
        elif job['kind'] == 'O-1': rec = run_o1(job)
        elif job['kind'] == 'NULL':
            load.build('measured'); ru = resource.getrusage(resource.RUSAGE_SELF)
            rec = {'status': 'OK', 'proc_cpu_s': ru.ru_utime + ru.ru_stime, 'maxrss_kb': ru.ru_maxrss}
        else: rec = {'status': 'ERROR', 'reason': 'unknown kind'}
    except MemoryError:
        rec = {'status': 'OOM', 'reason': 'MemoryError under RLIMIT_AS'}
    except NonCanonical as e:
        rec = {'status': 'NONCANONICAL', 'reason': str(e)}
    except (load.MutantAnchorError, load.PinError) as e:
        rec = {'status': 'ERROR', 'reason': '%s: %s' % (type(e).__name__, e)}
    except Exception as e:
        rec = {'status': 'ERROR', 'reason': ('%s: %s' % (type(e).__name__, e))[:400]}
    rec['wall_s'] = time.perf_counter() - t0
    sys.stdout.write(json.dumps(rec, sort_keys=True) + '\n')


if __name__ == '__main__':
    main()

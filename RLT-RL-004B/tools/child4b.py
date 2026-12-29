"""One axis-cell run of RLT-RL-004B in its own process. Prints one JSON record.
usage: python3 -I -B child4b.py JOB.json
Kinds: method (a 004A baseline method or a 004B representation, mode model or measured), O-3 (the 004A GMP oracle,
built from the byte-verified 004A source), NULL. Outputs are serialized as in 004A: one line per request,
'r<TAB>p/q p/q ...', with only the requested sites for T-5 cells (the baseline methods' full readings are restricted to
the requested sites outside the meter, uncharged)."""
import hashlib, json, os, resource, subprocess, sys, time
sys.dont_write_bytecode = True
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
if hasattr(sys, 'set_int_max_str_digits'):
    sys.set_int_max_str_digits(0)
import load4b as L
sys.path.insert(0, L.A4T)
import child as C4A                       # 004A child: o4 invariants and the §5.4 serialization (byte-verified by load4b)
sys.path.remove(L.A4T)

BASE = {'RL': 'rl_serve', 'RL-R': 'rlr_serve', 'CD-B': 'cdb_serve', 'CD-MD': 'cdmd_serve', 'CD-MC': 'cdmc_serve',
        'IT-F:streaming': 'itf_serve', 'IT-F:retaining': 'itfr_serve', 'IT-N:streaming': 'itn_serve', 'IT-N:retaining': 'itnr_serve'}
NEW = {'R-INT': 'rint_serve', 'R-RED': 'rred_serve', 'R-KER': 'rker_serve', 'R-W': 'rw_serve', 'R-ANS': 'rans_serve'}
PH = ('DISCOVER', 'COLD', 'CACHE', 'INSTANTIATE')


class NonCanonical(Exception): pass


def line(r, out, n):
    if not isinstance(out, list) or len(out) != n:
        raise NonCanonical('request %d: %s values' % (r, len(out) if isinstance(out, list) else type(out).__name__))
    parts = []
    for x in out:
        if type(x) is not Fraction: raise NonCanonical('request %d: a value of type %s' % (r, type(x).__name__))
        parts.append('%d/%d' % (x.numerator, x.denominator))
    return ('%d\t%s\n' % (r, ' '.join(parts))).encode()


def sites_of(cell, r):
    return cell['sites'][r] if cell.get('sites') else None


def call(ns, method, state, vid, V, k, Q, I):
    if method in BASE:
        out = ns[BASE[method]](state, vid, V, k, Q)
        return out
    return ns[NEW[method]](state, vid, V, k, Q, I)


def restrict(method, out, I):
    if method in BASE and I is not None:
        return [out[i] for i in I]
    return out


def keyed(state):
    return [[str(a), b] for a, b in state.items()]


def run_method(job):
    cell, method, mode = job['cell'], job['method'], job['mode']
    M, Q, vecs, reqs = cell['M'], cell['Q'], cell['V'], cell['req']
    rec = {}; h = hashlib.sha256(); nbytes = 0
    if mode == 'measured':
        tm = L.Timer(); ns, _, author = L.build('measured', timer=tm)
        state = {}; per = []; o4f = []
        for r, (vid, k) in enumerate(reqs):
            I = sites_of(cell, r)
            tm.begin(); out = call(ns, method, state, vid, vecs[vid], k, Q, I); acc = tm.end()
            out = restrict(method, out, I)
            per.append({p: acc[p] for p in PH})
            b = line(r, out, M if I is None else len(I)); h.update(b); nbytes += len(b)
            if I is None:
                f = C4A.o4(vecs[vid], k, Q, out)
                if f: o4f.append([r] + f)
        ru = resource.getrusage(resource.RUSAGE_SELF)
        rec.update(measured=per, proc_cpu_s=ru.ru_utime + ru.ru_stime, maxrss_kb=ru.ru_maxrss, O4=o4f)
    else:
        mt = L.Meter4B(); ns, lint, author = L.build('model', meter=mt)
        state = {}; per = []
        mt.exclude = {id(v) for v in vecs}
        mt.stop = sys._getframe()
        for r, (vid, k) in enumerate(reqs):
            I = sites_of(cell, r)
            before = mt.totals()
            out = call(ns, method, state, vid, vecs[vid], k, Q, I)
            mt.phase('NONE'); after = mt.totals()
            out = restrict(method, out, I)
            per.append({p: [after[p][i] - before[p][i] for i in range(3)] for p in PH})
            b = line(r, out, M if I is None else len(I)); h.update(b); nbytes += len(b)
        if any(mt.charge['NONE']): raise RuntimeError('charges outside a phase: %r' % mt.charge['NONE'])
        if method in BASE:
            pb, pbytes = C4A.persist(method, cell, state, ns)
        else:
            obj = keyed(state)
            pb = C4A.ser_bits(obj, set()); pbytes = len(json.dumps(C4A.ser_json(obj), sort_keys=True, separators=(',', ':')))
        rec.update(model=per, kinds=mt.kinds, gcd_events=mt.gcd_events, peak_live_bits=mt.peak_live_bits,
                   cum_alloc_bits=mt.cum_alloc_bits, persist_bits=pb, persist_bytes=pbytes, lint=lint)
    rec.update(status='OK', out_sha256=h.hexdigest(), out_bytes=nbytes)
    return rec


def o3_table(o3bin, M, Q, vecs, reqs):
    txt = ['%d %d %d' % (M, Q, len(vecs))] + [' '.join(map(str, v)) for v in vecs]
    txt += [str(len(reqs))] + ['%d %d' % (vid, k) for vid, k in reqs]
    p = subprocess.run([o3bin], input=('\n'.join(txt) + '\n').encode(), capture_output=True)
    if p.returncode != 0: raise RuntimeError('o3 exit %d' % p.returncode)
    table = {}
    for ln in p.stdout.decode().splitlines():
        a = ln.split(' ')
        table[(int(a[0]), int(a[1]))] = [Fraction(int(x.split('/')[0]), int(x.split('/')[1])) for x in a[2:]]
    return table


def run_o3(job):
    cell = job['cell']; M, Q, vecs, reqs = cell['M'], cell['Q'], cell['V'], cell['req']
    table = o3_table(job['o3_binary'], M, Q, vecs, reqs)
    h = hashlib.sha256(); n = 0
    for r, (vid, k) in enumerate(reqs):
        out = table[(vid, k)]; I = sites_of(cell, r)
        if I is not None: out = [out[i] for i in I]
        b = line(r, out, len(out)); h.update(b); n += len(b)
    ru = resource.getrusage(resource.RUSAGE_CHILDREN)
    return {'status': 'OK', 'out_sha256': h.hexdigest(), 'out_bytes': n, 'proc_cpu_s': ru.ru_utime + ru.ru_stime}


def main():
    job = json.load(open(sys.argv[1]))
    t0 = time.perf_counter()
    try:
        if job['kind'] == 'method': rec = run_method(job)
        elif job['kind'] == 'O-3': rec = run_o3(job)
        elif job['kind'] == 'NULL':
            L.build('measured'); ru = resource.getrusage(resource.RUSAGE_SELF)
            rec = {'status': 'OK', 'proc_cpu_s': ru.ru_utime + ru.ru_stime, 'maxrss_kb': ru.ru_maxrss}
        else: rec = {'status': 'ERROR', 'reason': 'unknown kind'}
    except MemoryError:
        rec = {'status': 'OOM', 'reason': 'MemoryError under RLIMIT_AS'}
    except NonCanonical as e:
        rec = {'status': 'NONCANONICAL', 'reason': str(e)}
    except Exception as e:
        rec = {'status': 'ERROR', 'reason': ('%s: %s' % (type(e).__name__, e))[:400]}
    rec['wall_s'] = time.perf_counter() - t0
    sys.stdout.write(json.dumps(rec, sort_keys=True) + '\n')


if __name__ == '__main__':
    main()

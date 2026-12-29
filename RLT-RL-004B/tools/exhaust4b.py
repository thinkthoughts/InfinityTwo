"""RLT-RL-004B exhaustive domains (E-2, E-3, E-4; controls N-1, N-2, N-20; gate G-1 to G-5).
usage: python3 -I -B exhaust4b.py run PLANDIR OUTDIR [--quick]
       python3 -I -B exhaust4b.py chunk JOB.json        (internal: one chunk of at most 4096 instances)
Every chunk is its own process under the per-run limits (RLIMIT_CPU 120 s, RLIMIT_AS 2 GiB). A chunk's instances are
decoded by every applicable representation (plain), compared byte for byte with O-3 (O-8), and written with their
O-3 and published-reading outputs; the driver aggregates class counts (O-5a in Python over the published reading's
outputs, O-5b by counter.c over O-3's), sizes under every convention, witness pairs, Huffman lengths and gate fields."""
import gzip, hashlib, heapq, itertools, json, math, os, random, resource, signal, subprocess, sys, tempfile, time
sys.dont_write_bytecode = True
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
if hasattr(sys, 'set_int_max_str_digits'): sys.set_int_max_str_digits(0)
import common4b as CM
import load4b as L

CHUNK = 4096
CPU_S, AS_BYTES, WALL_S = 120, 2 * 1024 ** 3, 300
DEC = {'R-PUB': 'rl_serve', 'R-INT': 'rint_serve', 'R-RED': 'rred_serve', 'R-KER': 'rker_serve', 'R-W': 'rw_serve',
       'R-CIRC': 'cdmc_serve', 'R-STG': 'itnr_serve', 'R-BIN': 'cdb_serve', 'R-DENSE': 'cdmd_serve', 'R-ANS': 'rans_serve'}
NEWSIG = {'R-INT', 'R-RED', 'R-KER', 'R-W', 'R-ANS'}
NONINJECTIVE = ('R-RED', 'R-KER', 'R-ANS')


def instances(c):
    """The registered enumeration order: k (or Q) outer, V in lexicographic order of the box."""
    M = c['M']; box = range(c['lo'], c['hi'] + 1)
    ks = c['k'] if isinstance(c['k'], list) else [c['k']]
    for k in ks:
        for Q in c['Q']:
            for V in itertools.product(box, repeat=M):
                yield list(V), Q, k


def stream_hash(c, lo=0, hi=None):
    h = hashlib.sha256(); n = 0
    for i, (V, Q, k) in enumerate(instances(c)):
        if i < lo: continue
        if hi is not None and i >= hi: break
        h.update(('%d %d %d %s\n' % (i, Q, k, ' '.join(map(str, V)))).encode()); n += 1
    return h.hexdigest(), n


def applicable(c, rep):
    if rep == 'R-KER': return c['task'] == 'T-1' and c['M'] % 4 == 0 and isinstance(c['k'], int) and c['k'] >= 1
    if rep == 'R-ANS': return c['task'] == 'T-1'
    return True


def o3_outputs(o3bin, M, items):
    """items: list of (V, Q, k). Returns canonical strings, by calling O-3 once per (Q) group."""
    sys.path.insert(0, HERE); import child4b as CH
    out = [None] * len(items); groups = {}
    for idx, (V, Q, k) in enumerate(items): groups.setdefault(Q, []).append(idx)
    for Q, idxs in groups.items():
        vecs = [items[i][0] for i in idxs]; reqs = [[j, items[i][2]] for j, i in enumerate(idxs)]
        tab = CH.o3_table(o3bin, M, Q, vecs, reqs)
        for j, i in enumerate(idxs): out[i] = CM.canon(tab[(j, items[i][2])])
    return out


def run_chunk(job):
    c = job['cell']; lo, hi = job['lo'], job['hi']; M = c['M']
    items = [x for i, x in enumerate(instances(c)) if lo <= i < hi]
    h = hashlib.sha256()
    for j, (V, Q, k) in enumerate(items):
        h.update(('%d %d %d %s\n' % (lo + j, Q, k, ' '.join(map(str, V)))).encode())
    o3 = o3_outputs(job['o3_binary'], M, items)
    ns, _, _ = L.build('measured')
    reps = [r for r in DEC if applicable(c, r)]
    states = {r: {} for r in reps}
    mism = {r: [] for r in reps}; errors = []
    pub_out = []; p_only = 0
    sd = {r: [0, 0] for r in reps}; pb = {r: [0, 0] for r in reps}
    rng = {r: {} for r in reps}
    dedupe = {r: {} for r in reps if r in NONINJECTIVE}
    header = {}; shared = {}
    ctl = {}
    for j, (V, Q, k) in enumerate(items):
        idx = lo + j
        for r in reps:
            try:
                if r in NEWSIG: o = ns[DEC[r]](states[r], idx, V, k, Q, None)
                else: o = ns[DEC[r]](states[r], idx, V, k, Q)
                s = CM.canon(o)
            except Exception as e:
                errors.append([idx, r, ('%s: %s' % (type(e).__name__, e))[:120]]); s = None
            if s != o3[j]:
                if len(mism[r]) < 3: mism[r].append(idx)
                mism[r + '#'] = mism.get(r + '#', 0) + 1
            if r == 'R-PUB': pub_out.append(s)
            hd, sh, inst = CM.heat_parts(r, M, Q, k, V)
            b1, b2 = CM.sd(inst), CM.pub(inst)
            sd[r][0] += b1; sd[r][1] = max(sd[r][1], b1); pb[r][0] += b2; pb[r][1] = max(pb[r][1], b2)
            for f, v in inst.items():
                vs = v if isinstance(v, list) else [v]
                if f == 'S' and r == 'R-STG': vs = [x for st in v for x in st]
                for p, x in enumerate(vs):
                    key = '%s#%d' % (f, p)
                    if type(x) is Fraction:
                        rng[r].setdefault(key, set()).add('%d/%d' % (x.numerator, x.denominator))
                    else:
                        cur = rng[r].get(key)
                        rng[r][key] = [x, x] if cur is None else [min(cur[0], x), max(cur[1], x)]
            if r in dedupe:
                hh = hashlib.sha256(repr(sorted(inst.items())).encode()).hexdigest()[:24]
                dedupe[r][hh] = b1
            header.setdefault(r, {})[str((Q, k))] = [CM.sd(hd), CM.pub(hd)]
            if sh: shared.setdefault(r, {})[str(k)] = [CM.sd(sh), CM.pub(sh)]
        # P is consumed only by the length test: the published reading with P replaced by another list of length M
        alt = ns['read_heat'](ns['Boundary'](M=M, P=[0] * M, V=[Fraction(v) for v in V], Q=Q, k=k))
        if CM.canon(alt) != o3[j]: p_only += 1
        if c['id'] == 'X-A:M5:k1':
            for nm, dec in (('N-1', [0] + V[1:]), ('N-2', [0, V[1] + V[0]] + V[2:]), ('N-20', ([0] * M if V == [2] * M else V))):
                s = CM.canon(CM.answer(dec, k, Q))
                if s != o3[j]: ctl.setdefault(nm, []).append(idx)
    rngs = {r: {kk: (sorted(v) if isinstance(v, set) else v) for kk, v in d.items()} for r, d in rng.items()}
    with gzip.open(job['out_lines'], 'wt') as f:
        for j in range(len(items)):
            f.write('%d\t%s\t%s\n' % (lo + j, o3[j], pub_out[j]))
    return {'status': 'OK', 'lo': lo, 'hi': hi, 'n': len(items), 'hash': h.hexdigest(), 'mismatch': mism, 'errors': errors,
            'sd': sd, 'pub': pb, 'ranges': rngs, 'dedupe': {r: list(d.items()) for r, d in dedupe.items()},
            'header': header, 'shared': shared, 'p_replaced_mismatch': p_only, 'controls': ctl, 'reps': reps}


# ======================= driver =======================
def limits():
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_S, CPU_S + 5)); resource.setrlimit(resource.RLIMIT_AS, (AS_BYTES, AS_BYTES))


def run_proc(job, tmp):
    path = os.path.join(tmp, 'xjob-%d.json' % job['lo']); json.dump(job, open(path, 'w'))
    p = subprocess.Popen([sys.executable, '-I', '-B', os.path.abspath(__file__), 'chunk', path], stdout=subprocess.PIPE, stderr=subprocess.PIPE, preexec_fn=limits)
    try:
        out, err = p.communicate(timeout=WALL_S); rc = p.returncode
        if rc == 0 and out.strip(): return json.loads(out.strip().splitlines()[-1])
        if rc in (-signal.SIGXCPU, -signal.SIGKILL) and b'MemoryError' not in err: return {'status': 'TIMEOUT'}
        if b'MemoryError' in err: return {'status': 'OOM'}
        return {'status': 'ERROR', 'reason': err[-300:].decode(errors='replace')}
    except subprocess.TimeoutExpired:
        p.kill(); p.communicate(); return {'status': 'TIMEOUT'}


def huffman(sizes):
    if len(sizes) == 1: return [0]
    heap = [(s, i, [i]) for i, s in enumerate(sizes)]; heapq.heapify(heap); depth = [0] * len(sizes); t = len(sizes)
    while len(heap) > 1:
        a = heapq.heappop(heap); b = heapq.heappop(heap)
        for i in a[2] + b[2]: depth[i] += 1
        heapq.heappush(heap, (a[0] + b[0], t, a[2] + b[2])); t += 1
    return depth


def counter_c(cbin, lines):
    p = subprocess.run([cbin], input=''.join(lines).encode(), capture_output=True, check=True)
    return {ln.split('\t')[0]: (int(ln.split('\t')[1]), int(ln.split('\t')[2])) for ln in p.stdout.decode().splitlines()}


def aggregate(c, chunks, linefiles, cbin):
    rec = {'id': c['id'], 'domain': c['domain'], 'task': c['task'], 'M': c['M'], 'k': c['k'], 'Q': c['Q'],
           'box': [c['lo'], c['hi']], 'expected_cases': c['cases']}
    statuses = [ch['status'] for ch in chunks]
    rec['chunk_status'] = {s: statuses.count(s) for s in set(statuses)}
    ok = [ch for ch in chunks if ch['status'] == 'OK']
    rec['cases_ok'] = sum(ch['n'] for ch in ok)
    exp_count = (c['hi'] - c['lo'] + 1) ** c['M'] * len(c['Q']) * (len(c['k']) if isinstance(c['k'], list) else 1)
    rec['count_from_box'] = exp_count
    exp_hash, _ = stream_hash(c)
    h = hashlib.sha256()                                     # chain of the chunks' own hashes, in order, recomputed
    for ch in sorted(ok, key=lambda x: x['lo']): h.update(ch['hash'].encode())
    hh = hashlib.sha256()
    for lo in range(0, exp_count, CHUNK): hh.update(stream_hash(c, lo, min(exp_count, lo + CHUNK))[0].encode())
    rec['G-1'] = rec['cases_ok'] == exp_count == c['cases'] and h.hexdigest() == hh.hexdigest()
    rec['G-2'] = all(s == 'OK' for s in statuses) and not any(ch['errors'] for ch in ok)
    rec['enumeration_sha256'] = exp_hash
    o3l, publ = [], {}
    for fn in linefiles:
        if not os.path.exists(fn): continue
        with gzip.open(fn, 'rt') as f:
            for ln in f:
                i, a, b = ln.rstrip('\n').split('\t'); o3l.append((int(i), a)); publ[int(i)] = b
    o3l.sort()
    rec['o3_coverage'] = len(o3l)
    # O-5a: Python, over the published reading's outputs; O-5b: counter.c over O-3's
    na = len(set(v for v in publ.values() if v != 'None'))
    cc = counter_c(cbin, ['%s\t%s\n' % (c['id'], s) for _, s in o3l])
    nb = cc.get(c['id'], (0, 0))[0]
    rec['N_O5a'] = na; rec['N_O5b'] = nb
    rec['G-3'] = rec['G-2'] and na == nb
    reps = ok[0]['reps'] if ok else []
    mis = {r: sum(ch['mismatch'].get(r + '#', 0) for ch in ok) for r in reps}
    rec['O8_mismatches'] = mis
    rec['O8_first_mismatch'] = {r: sorted(sum((ch['mismatch'][r] for ch in ok), []))[:3] for r in reps}
    rec['G-4'] = rec['G-2'] and rec['o3_coverage'] == exp_count and all(ch['mismatch'] is not None for ch in ok)
    rec['complete'] = rec['G-1'] and rec['G-2'] and rec['G-3'] and rec['G-4']
    # classes
    cls = {}
    for i, s in o3l: cls.setdefault(s, []).append(i)
    sizes = sorted(len(v) for v in cls.values())
    N = len(cls); D = exp_count
    rec['N'] = N; rec['class_size_max'] = sizes[-1] if sizes else None; rec['class_size_hist'] = {str(s): sizes.count(s) for s in sorted(set(sizes))}
    if N:
        hl = huffman(sizes)
        rec['theoretical'] = {
            'FL_ceil_log2_N': CM.clog2(N), 'UD_longest_lower_bound': CM.clog2(N),
            'huffman_mean': str(Fraction(sum(s * l for s, l in zip(sizes, hl)), D)),
            'huffman_kraft': str(sum(Fraction(1, 2 ** l) for l in hl)),
            'entropy_bits': -math.fsum((s / D) * math.log2(s / D) for s in sizes),
            'ED_lower_bound': CM.clog2(N + 1) - 1 if N > 1 else 0}
        hm = float(Fraction(rec['theoretical']['huffman_mean'])); H = rec['theoretical']['entropy_bits']
        rec['P-10'] = rec['theoretical']['huffman_kraft'] == '1' and H <= hm + 1e-12 and hm < H + 1
    # witness pairs (each pair's outputs are O-3 outputs)
    allv = list(instances(c))
    def inst(i): V, Q, k = allv[i]; return {'V': V, 'Q': Q, 'k': k}
    out_of = dict(o3l)
    wit = {}
    if N > 1:
        firsts = [v[0] for v in cls.values()][:2]
        wit['not_equivalent'] = [inst(firsts[0]), inst(firsts[1])]
    big = [v for v in cls.values() if len(v) > 1]
    if big: wit['equivalent_distinct'] = [inst(big[0][0]), inst(big[0][1])]
    if c['task'] == 'T-4':
        for i, (V, Q, k) in enumerate(allv):
            j = next((j for j, (V2, Q2, k2) in enumerate(allv) if V2 == V and Q2 != Q and out_of.get(j) != out_of.get(i)), None)
            if j is not None: wit['Q_indispensable'] = [inst(i), inst(j)]; break
    if c['task'] == 'T-6':
        for i, (V, Q, k) in enumerate(allv):
            j = next((j for j, (V2, Q2, k2) in enumerate(allv) if V2 == V and k2 != k and out_of.get(j) != out_of.get(i)), None)
            if j is not None: wit['k_indispensable'] = [inst(i), inst(j)]; break
    if c['task'] == 'T-1' and c['k'] != 0 and N == D:
        for i, (V, Q, k) in enumerate(allv):
            if V[0] == 0: continue
            V2 = [0] + V[1:]
            j = next(j for j, (W, _, _) in enumerate(allv) if W == V2)
            if out_of.get(i) != out_of.get(j): wit['V0_indispensable'] = [inst(i), inst(j)]; break
    rec['witness'] = wit
    # sizes
    sz = {}
    for r in reps:
        tot_sd = sum(ch['sd'][r][0] for ch in ok); mx_sd = max(ch['sd'][r][1] for ch in ok)
        tot_pb = sum(ch['pub'][r][0] for ch in ok); mx_pb = max(ch['pub'][r][1] for ch in ok)
        rg = {}
        for ch in ok:
            for kk, v in ch['ranges'][r].items():
                if v and isinstance(v[0], str):
                    rg.setdefault(kk, set()).update(v)
                else:
                    cur = rg.get(kk); rg[kk] = list(v) if cur is None else [min(cur[0], v[0]), max(cur[1], v[1])]
        fixbits = sum(CM.clog2(len(v)) if isinstance(v, set) else CM.clog2(v[1] - v[0] + 1) for v in rg.values())
        hdr = {}; shr = {}
        for ch in ok:
            hdr.update(ch['header'].get(r, {})); shr.update(ch['shared'].get(r, {}))
        ent = {'E-SD_instance_mean': str(Fraction(tot_sd, max(1, sum(ch['n'] for ch in ok)))), 'E-SD_instance_max': mx_sd,
               'E-PUB_instance_mean': str(Fraction(tot_pb, max(1, sum(ch['n'] for ch in ok)))), 'E-PUB_instance_max': mx_pb,
               'E-FIX_instance': fixbits, 'header_bits_E-SD': max((v[0] for v in hdr.values()), default=0),
               'shared_bits_E-SD': sum(v[0] for v in shr.values()), 'code_class': {'E-SD': 'UD', 'E-FIX': 'FL', 'E-PUB': 'descriptive'}}
        if r in NONINJECTIVE:
            dd = {}
            for ch in ok:
                for hsh, ln in ch['dedupe'][r]: dd[hsh] = ln
            ent['distinct_instance_objects'] = len(dd)
            ent['kraft_E-SD'] = str(sum(Fraction(1, 2 ** ln) for ln in dd.values()))
        else:
            ent['distinct_instance_objects'] = exp_count
            ks = Fraction(0)
            for ch in ok: pass
            ent['kraft_E-SD'] = None                              # filled below from the per-instance lengths
        sz[r] = ent
    # Kraft for injective representations: recompute lengths per instance (cheap, plain)
    for r in reps:
        if r in NONINJECTIVE: continue
        tot = Fraction(0)
        for V, Q, k in allv:
            tot += Fraction(1, 2 ** CM.sd(CM.heat_parts(r, c['M'], Q, k, V)[2]))
        sz[r]['kraft_E-SD'] = str(tot)
    if N:
        Lr = CM.clog2(N)
        sz['R-RANK'] = {'E-RANK_instance': Lr, 'kraft_E-RANK': str(Fraction(N, 2 ** Lr)), 'code_class': {'E-RANK': 'FL'},
                        'shared_bits_E-SD': CM.sd([[Fraction(int(x.split('/')[0]), int(x.split('/')[1])) for x in s.split(' ')] for s in cls]),
                        'practical': False, 'O8_mismatches': 0}
    rec['sizes'] = sz
    rec['P-5'] = all(Fraction(e['kraft_E-SD']) <= 1 for r, e in sz.items() if 'kraft_E-SD' in e) and \
        (('R-RANK' not in sz) or Fraction(sz['R-RANK']['kraft_E-RANK']) <= 1)
    rec['p_replaced_mismatch'] = sum(ch['p_replaced_mismatch'] for ch in ok)
    ctl = {}
    for ch in ok:
        for k2, v in ch['controls'].items(): ctl.setdefault(k2, []).extend(v)
    if c['id'] == 'X-A:M5:k1':
        sample = sorted(random.Random(20261231).sample(range(exp_count), 8))
        rec['controls'] = {nm: {'enumerated_mismatches': len(ctl.get(nm, [])), 'first': sorted(ctl.get(nm, []))[:3],
                                'sample': sample, 'sample_mismatches': len(set(sample) & set(ctl.get(nm, [])))}
                           for nm in ('N-1', 'N-2', 'N-20')}
    return rec


def main_run(plan, out, quick):
    os.makedirs(out, exist_ok=True)
    cells = json.load(open(os.path.join(plan, 'exhaustive.json')))
    if quick: cells = [c for c in cells if c['quick']]
    tmp = tempfile.mkdtemp(prefix='rlt004b-x-')
    o3bin = os.path.join(tmp, 'o3'); subprocess.run(['gcc', '-O2', '-o', o3bin, L.a4_path('tools/o3.c'), '-lgmp'], check=True)
    cbin = os.path.join(tmp, 'counter'); subprocess.run(['gcc', '-O2', '-o', cbin, os.path.join(HERE, 'counter.c')], check=True)
    t0 = time.monotonic(); res = []
    for c in cells:
        chunks, files = [], []
        for lo in range(0, c['cases'], CHUNK):
            fn = os.path.join(tmp, '%s-%d.gz' % (c['id'].replace(':', '_'), lo)); files.append(fn)
            r = run_proc({'cell': c, 'lo': lo, 'hi': min(c['cases'], lo + CHUNK), 'o3_binary': o3bin, 'out_lines': fn}, tmp)
            r.setdefault('lo', lo); r.setdefault('n', 0); chunks.append(r)
            if time.monotonic() - t0 > 2 * 3600: break
        rec = aggregate(c, chunks, files, cbin)
        res.append(rec)
        sys.stderr.write('%s N=%s/%s complete=%s %.0fs\n' % (c['id'], rec.get('N'), c['cases'], rec['complete'], time.monotonic() - t0))
    json.dump(res, open(os.path.join(out, 'exhaustive.json'), 'w'), sort_keys=True, indent=0)


if __name__ == '__main__':
    if sys.argv[1] == 'chunk':
        job = json.load(open(sys.argv[2]))
        try: r = run_chunk(job)
        except MemoryError: r = {'status': 'OOM'}
        except Exception as e: r = {'status': 'ERROR', 'reason': ('%s: %s' % (type(e).__name__, e))[:400]}
        sys.stdout.write(json.dumps(r) + '\n')
    else:
        main_run(sys.argv[2], sys.argv[3], '--quick' in sys.argv)

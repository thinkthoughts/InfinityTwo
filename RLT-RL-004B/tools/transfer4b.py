"""RLT-RL-004B transfer domains (E-1, E-9; H-1, H-2, H-26 to H-28; P-7, P-8, N-12; oracles O-3 and O-10 to O-14).
usage: python3 -I -B transfer4b.py run OUTDIR [--quick]
       python3 -I -B transfer4b.py part NAME OUT.json   (internal; one part per process under the per-run limits)
Parts: one per frozen slice (every case read by the published reading on the base cores and on the upstream cores,
by its independent exact oracle, with Boundary.used recorded and P replaced by another list of the same length), the
six frozen published boundaries, the boundary-instrument controls, and the matched cells of H-28 (MODEL charges of
PUB and STEP per domain)."""
import gzip, hashlib, json, os, random, resource, signal, subprocess, sys, tempfile, time
sys.dont_write_bytecode = True
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__)); B4 = os.path.dirname(HERE)
sys.path.insert(0, HERE)
if hasattr(sys, 'set_int_max_str_digits'): sys.set_int_max_str_digits(0)
import common4b as CM
import load4b as L

FROZEN = {'plan/transfer_inputs.jsonl.gz': 'f68b465afc0d3b035572dd780a869e8e0e175bd27c52b960f743339c952dcfde',
          'plan/published_boundaries.json': 'c8a3358a177017661783c699f0d803e29f3b274ef09fb5a22e531a8ce675fa8f'}
PUB = {'D-HEAT': 'pub_heat', 'D-VISC': 'pub_visc', 'D-ADV': 'pub_adv', 'D-WAVE': 'pub_wave', 'D-LAP': 'pub_lap', 'D-POIS': 'pub_pois'}
STEP = {'D-HEAT': 'step_heat', 'D-VISC': 'step_visc', 'D-ADV': 'step_adv', 'D-WAVE': 'step_wave', 'D-LAP': 'step_held', 'D-POIS': 'step_held'}
SLICES = [('D-HEAT', 'S1'), ('D-VISC', 'S1'), ('D-ADV', 'S1'), ('D-ADV', 'S2'), ('D-WAVE', 'S1'), ('D-LAP', 'S1'), ('D-POIS', 'S1')]
CPU_S, AS_BYTES, WALL_S = 120, 2 * 1024 ** 3, 300


def frozen(rel):
    p = os.path.join(B4, rel)
    if hashlib.sha256(open(p, 'rb').read()).hexdigest() != FROZEN[rel]: raise L.PinError(rel)
    return p


def subkey(dom, sl, c):
    if dom in ('D-HEAT', 'D-VISC', 'D-WAVE'): return 'M%d:k%d' % (c['M'], c['k'])
    if dom == 'D-ADV': return ('M%d:k%d' % (c['M'], c['k'])) if sl == 'S1' else 'M%d' % c['M']
    if dom == 'D-LAP': return 'N%d:Q%d' % (c['N'], c['Q'])
    if dom == 'D-POIS': return 'N%d:A%d:B%d' % (c['N'], c['A'], c['B'])


def oracle_line(dom, c):
    if dom == 'D-VISC': return 'VISC %d %d %s' % (c['M'], c['k'], ' '.join(map(str, c['phi'])))
    if dom == 'D-ADV': return 'ADV %d %d %d %d %s' % (c['M'], c['k'], c['C'], c['Q'], ' '.join(map(str, c['V'])))
    if dom == 'D-WAVE': return 'WAVE %d %d %d %s %s' % (c['M'], c['k'], c['Q'], ' '.join(map(str, c['V'])), ' '.join(map(str, c['V1'])))
    if dom == 'D-LAP': return 'LAP %d %d %d %d' % (c['N'], c['Q'], c['A'], c['B'])
    if dom == 'D-POIS': return 'POIS %d %d %d %d %s' % (c['N'], c['Q'], c['A'], c['B'], ' '.join(map(str, c['G'])))


def oracle(dom, cases, tbin, o3bin):
    if dom == 'D-HEAT':
        sys.path.insert(0, HERE); import child4b as CH
        out = [None] * len(cases); groups = {}
        for i, c in enumerate(cases): groups.setdefault((c['M'], c['Q']), []).append(i)
        for (M, Q), idx in groups.items():
            tab = CH.o3_table(o3bin, M, Q, [cases[i]['V'] for i in idx], [[j, cases[i]['k']] for j, i in enumerate(idx)])
            for j, i in enumerate(idx): out[i] = CM.canon(tab[(j, cases[i]['k'])])
        return out, 'O-3'
    p = subprocess.run([tbin], input=('\n'.join(oracle_line(dom, c) for c in cases) + '\n').encode(), capture_output=True)
    if p.returncode != 0: raise RuntimeError('transfer oracle exit %d' % p.returncode)
    return p.stdout.decode().splitlines(), {'D-VISC': 'O-10', 'D-ADV': 'O-11', 'D-WAVE': 'O-12', 'D-LAP': 'O-13', 'D-POIS': 'O-14'}[dom]


def recording(ns):
    made = []
    base = ns['Boundary']
    class Rec(base):
        def __init__(self, *a, **k):
            super().__init__(*a, **k); made.append(self)
    ns['Boundary'] = Rec
    return made


def with_p(c, dom, P):
    c = dict(c); c['_P'] = P; return c


def read_with_P(ns, dom, c, P):
    """The published reading with the boundary's P replaced (H-1, H-26)."""
    B0 = ns['Boundary']
    class Swap(B0):
        def __init__(self, *a, **k):
            k = dict(k); k['P'] = P; super().__init__(*a, **k)
    ns['Boundary'] = Swap
    try: return CM.canon(ns[PUB[dom]](c))
    except Exception as e: return 'REFUSED:' + type(e).__name__
    finally: ns['Boundary'] = B0


def part_slice(name, tbin, o3bin):
    dom, sl = name.split('/')
    cases = []
    with gzip.open(frozen('plan/transfer_inputs.jsonl.gz'), 'rt') as f:
        for ln in f:
            d = json.loads(ln)
            if d['domain'] == dom and d['slice'] == sl: cases.append(d['case'])
    nb, _, _ = L.build('measured', xc='base', wc='base'); made = recording(nb)
    nu, _, _ = L.build('measured', xc='upstream', wc='upstream')
    orc, oname = oracle(dom, cases, tbin, o3bin)
    rec = {'domain': dom, 'slice': sl, 'cases': len(cases), 'oracle': oname}
    pub_out, used, disagree, up_disagree, errors, p_changed = [], {}, [], 0, [], 0
    for i, c in enumerate(cases):
        try:
            s = CM.canon(nb[PUB[dom]](c)); u = sorted(made[-1].used)
        except Exception as e:
            s = None; u = None; errors.append([i, str(e)[:100]])
        pub_out.append(s); used[str(u)] = used.get(str(u), 0) + 1
        if s != orc[i]:
            if len(disagree) < 5: disagree.append([i, c, s, orc[i]])
        try: su = CM.canon(nu[PUB[dom]](c))
        except Exception: su = None
        if su != s: up_disagree += 1
        n = c['M'] if 'M' in c else c['N']
        if read_with_P(nb, dom, c, [0] * n) != s: p_changed += 1
    rec['disagree_count'] = sum(1 for i in range(len(cases)) if pub_out[i] != orc[i])
    rec['disagree_first'] = disagree; rec['errors'] = errors
    rec['used'] = used; rec['P8_upstream_disagree'] = up_disagree; rec['P_replaced_changed'] = p_changed
    groups = {}
    for c, s in zip(cases, pub_out): groups.setdefault(subkey(dom, sl, c), []).append(s)
    rec['N_O5a'] = {k: len(set(v)) for k, v in groups.items()}
    rec['group_cases'] = {k: len(v) for k, v in groups.items()}
    lines = ['%s\t%s\n' % (subkey(dom, sl, c), s) for c, s in zip(cases, orc)]
    cbin = os.path.join(os.path.dirname(tbin), 'counter')
    p = subprocess.run([cbin], input=''.join(lines).encode(), capture_output=True, check=True)
    rec['N_O5b'] = {ln.split('\t')[0]: int(ln.split('\t')[1]) for ln in p.stdout.decode().splitlines()}
    rec['oracle_coverage'] = sum(1 for x in orc if x)
    rec['complete'] = (not errors) and rec['oracle_coverage'] == len(cases) and rec['N_O5a'] == rec['N_O5b'] and rec['disagree_count'] == 0
    if dom == 'D-ADV' and sl == 'S1':                    # joint slice for D-LAP is by N only, reported from S1 data below
        pass
    if dom == 'D-LAP':
        jg = {}
        for c, s in zip(cases, pub_out): jg.setdefault('N%d' % c['N'], []).append(s)
        rec['N_joint_O5a'] = {k: len(set(v)) for k, v in jg.items()}; rec['joint_cases'] = {k: len(v) for k, v in jg.items()}
    return rec


def part_published(tbin, o3bin):
    pubd = json.load(open(frozen('plan/published_boundaries.json')))['boundaries']
    def dec(v):
        if isinstance(v, dict): return Fraction(v['frac'][0], v['frac'][1])
        if isinstance(v, list): return [dec(x) for x in v]
        return v
    out = {}
    nb, _, _ = L.build('measured', xc='base', wc='base')
    for dom, b in pubd.items():
        val = {k: dec(v) for k, v in b['value'].items()}
        n = val['M'] if 'M' in val else val['N']
        rule = [2 * i + 1 for i in range(n)] if 'M' in val else list(range(1, n + 1))
        ent = {'components': b['components'], 'P_equals_rule': val['P'] == rule, 'P_rule': '2i+1' if 'M' in val else 'i (1..N)'}
        lists = [k for k, v in val.items() if isinstance(v, list) and k != 'P']
        ent['site_count_matches'] = all(len(val[k]) == n for k in lists)
        ints = lambda xs: [int(x) for x in xs]
        c = {'M': val.get('M'), 'N': val.get('N'), 'k': val.get('k'), 'Q': val.get('Q'), 'C': val.get('C'), 'A': val.get('A'), 'B': val.get('B')}
        for k in ('V', 'V1', 'phi', 'G'):
            if k in val: c[k] = ints(val[k])
        c = {k: v for k, v in c.items() if v is not None}
        B = nb['Boundary'](**val)
        made = recording(nb)
        ent['denominators_one'] = all(x.denominator == 1 for k in ('V', 'V1', 'phi', 'G') if k in val for x in val[k] if isinstance(x, Fraction))
        try:
            s = CM.canon(nb[PUB[dom]](c)); ent['used'] = sorted(made[-1].used)
            orc, oname = oracle(dom, [c], tbin, o3bin)
            ent['oracle'] = oname; ent['agrees_with_oracle'] = s == orc[0]; ent['output_sha256'] = hashlib.sha256(s.encode()).hexdigest()
        except Exception as e:
            ent['error'] = ('%s: %s' % (type(e).__name__, e))[:200]
        nb['Boundary'] = type(B)
        out[dom] = ent
    return out


def part_instrument():
    nb, _, _ = L.build('measured', xc='base', wc='base')
    B = nb['Boundary'](M=6, P=[2 * i + 1 for i in range(6)], V=[Fraction(v) for v in (1, 0, 2, 0, 1, 1)], Q=1, k=2, Z=99)
    nb['read_heat'](B)
    p7 = sorted(B.used)
    B2 = nb['Boundary'](M=6, P=[2 * i + 1 for i in range(6)], V=[Fraction(v) for v in (1, 0, 2, 0, 1, 1, 5)], Q=1, k=2)
    try: o = nb['read_heat'](B2); n12_pub = {'accepted': True, 'values': len(o), 'equals_first_M': CM.canon(o) == CM.canon(CM.answer([1, 0, 2, 0, 1, 1], 2, 1))}
    except Exception as e: n12_pub = {'accepted': False, 'error': type(e).__name__}
    pl, _, _ = L.build('measured')
    try: pl['rint_serve']({0: {'M': 6, 'V': [1, 0, 2, 0, 1, 1, 5], 'Q': 1, 'k': 2}}, 0, [1, 0, 2, 0, 1, 1, 5], 2, 1, None); n12_int = 'accepted'
    except RuntimeError as e: n12_int = 'refused: ' + str(e)
    return {'P-7': {'used': p7, 'expected': ['M', 'P', 'Q', 'V', 'k'], 'pass': p7 == ['M', 'P', 'Q', 'V', 'k']},
            'N-12': {'published_read_heat': n12_pub, 'R-INT': n12_int}}


def matched_cells():
    """H-28 matched cells (Amendment 002, B-9): M = N = 6, k = 6, data from random.Random(20261232)."""
    r = random.Random(20261232); v = lambda n, lo=-8, hi=7: [r.randint(lo, hi) for _ in range(n)]
    return {'D-HEAT': {'M': 6, 'V': v(6), 'Q': 1, 'k': 6}, 'D-VISC': {'M': 6, 'phi': v(6, 1, 8), 'k': 6},
            'D-ADV': {'M': 6, 'V': v(6), 'C': 3, 'Q': 2, 'k': 6}, 'D-WAVE': {'M': 6, 'V': v(6), 'V1': v(6), 'Q': 1, 'k': 6},
            'D-LAP': {'N': 6, 'A': v(1)[0], 'B': v(1)[0], 'Q': 1}, 'D-POIS': {'N': 6, 'A': v(1)[0], 'B': v(1)[0], 'G': v(6), 'Q': 1}}


def part_matched(tbin, o3bin):
    out = {}
    for dom, c in matched_cells().items():
        ent = {'cell': c}
        orc, _ = oracle(dom, [c], tbin, o3bin)
        for lab, fn in (('PUB', PUB[dom]), ('STEP', STEP[dom])):
            mt = L.Meter4B(); ns, lint, _ = L.build('model', meter=mt, xc='base', wc='base'); mt.stop = sys._getframe()
            o = ns[fn](c); mt.phase('NONE')
            tot = mt.totals()
            ent[lab] = {'model': {p: tot[p] for p in L.PHASES if p != 'NONE'}, 'agrees_with_oracle': CM.canon(o) == orc[0], 'lint': lint,
                        'total_unit': sum(tot[p][0] for p in L.PHASES if p != 'NONE')}
        out[dom] = ent
    return out


def limits():
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_S, CPU_S + 5)); resource.setrlimit(resource.RLIMIT_AS, (AS_BYTES, AS_BYTES))


def main_run(out, quick):
    os.makedirs(out, exist_ok=True); tmp = tempfile.mkdtemp(prefix='rlt004b-t-')
    tbin = os.path.join(tmp, 'transfer_oracle'); subprocess.run(['gcc', '-O2', '-o', tbin, os.path.join(HERE, 'transfer_oracle.c'), '-lgmp'], check=True)
    subprocess.run(['gcc', '-O2', '-o', os.path.join(tmp, 'counter'), os.path.join(HERE, 'counter.c')], check=True)
    o3bin = os.path.join(tmp, 'o3'); subprocess.run(['gcc', '-O2', '-o', o3bin, L.a4_path('tools/o3.c'), '-lgmp'], check=True)
    res = {}
    for name in ['%s/%s' % s for s in SLICES] + ['published', 'instrument', 'matched']:
        fn = os.path.join(tmp, name.replace('/', '_') + '.json')
        p = subprocess.Popen([sys.executable, '-I', '-B', os.path.abspath(__file__), 'part', name, fn, tbin, o3bin], stdout=subprocess.PIPE, stderr=subprocess.PIPE, preexec_fn=limits)
        try:
            _, err = p.communicate(timeout=WALL_S); rc = p.returncode
            res[name] = json.load(open(fn)) if rc == 0 else {'status': 'TIMEOUT' if rc in (-signal.SIGXCPU, -signal.SIGKILL) else 'ERROR', 'reason': err[-300:].decode(errors='replace')}
        except subprocess.TimeoutExpired:
            p.kill(); p.communicate(); res[name] = {'status': 'TIMEOUT'}
        res[name].setdefault('status', 'OK')
        sys.stderr.write('%s %s\n' % (name, res[name]['status']))
    json.dump(res, open(os.path.join(out, 'transfer.json'), 'w'), sort_keys=True, indent=0)


if __name__ == '__main__':
    if sys.argv[1] == 'part':
        name, fn, tbin, o3bin = sys.argv[2:6]
        if name == 'published': r = part_published(tbin, o3bin)
        elif name == 'instrument': r = part_instrument()
        elif name == 'matched': r = part_matched(tbin, o3bin)
        else: r = part_slice(name, tbin, o3bin)
        json.dump(r, open(fn, 'w'), sort_keys=True)
    else:
        main_run(sys.argv[2], '--quick' in sys.argv)

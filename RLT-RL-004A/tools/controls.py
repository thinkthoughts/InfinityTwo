"""RLT-RL-004A controls P-1 to P-12 and N-1 to N-11, with the predictions of AMENDMENT-001 §5.
usage: python3 -I -B controls.py PLANDIR OUTDIR   (after run.py and agree.py; writes OUTDIR/controls.json)"""
import cmath, hashlib, json, math, os, random, subprocess, sys, tempfile
from fractions import Fraction
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
if hasattr(sys, 'set_int_max_str_digits'): sys.set_int_max_str_digits(0)
import child as CH, load, meter as MT, verify as VF
from methods import METHODS

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); REPO = os.path.dirname(ROOT)
FX = json.load(open(os.path.join(ROOT, 'fixtures.json')))
F = lambda s: Fraction(int(s.split('/')[0]), int(s.split('/')[1]))

MUTANTS = {
    'N-1': ('IT-F:streaming', [('methods', '        half = u[i] / 2\n', '        half = u[i]\n')]),
    'N-2': ('IT-F:streaming', [('methods', '        half = u[i] / 2\n        nxt[(i + 1) % M] += half\n        nxt[(i - 1) % M] += half\n',
                                '        nxt[i] = Fraction((u[(i - 1) % M] + u[(i + 1) % M]) // 2)\n')]),
    'N-3': ('IT-F:streaming', [('methods', '        nxt[(i + 1) % M] += half\n        nxt[(i - 1) % M] += half\n',
                                '        nxt[(i - 1) % M] += half\n        nxt[(i + 1) % M] += half\n')]),
    'N-3b': ('IT-F:streaming', [('methods', '        nxt[(i + 1) % M] += half\n', '        nxt[(i + 2) % M] += half\n')]),
    'N-4': ('CD-B', [('methods', '            s += w[j] * V[(i + 2 * j - k) % M]\n',
                      '            if 2 * j - k < M:\n                if k - 2 * j < M:\n                    s += w[j] * V[(i + 2 * j - k) % M]\n')]),
    'N-5': ('RL', [('exchange_core', 'pairs = [d for d in range(1, (M + 1) // 2) if w[d]]', 'pairs = [d for d in range(1, M // 2 + 1) if w[d]]'),
                   ('exchange_core', '([M // 2] if M % 2 == 0 else [])', '[]')]),
    'N-6': ('IT-N:streaming', [('methods', '    den = 2 ** k * Q\n    return [Fraction(x, den) for x in n]\n',
                                '    den = 2 ** (k - 1) * Q if k > 0 else Q\n    return [Fraction(x, den) for x in n]\n')]),
}
# predictions per check: True = caught, False = missed (AMENDMENT-001 §5.2)
PRED = {
    'N-1':  {'X1': True,  'X2': True,  'X3': True,  'RND': True,  'O4': True},
    'N-2':  {'X1': False, 'X2': False, 'X3': True,  'RND': True,  'O4': True},
    'N-3':  {'X1': False, 'X2': False, 'X3': False, 'RND': False, 'O4': False},
    'N-3b': {'X1': True,  'X2': True,  'X3': True,  'RND': True,  'O4': True},
    'N-4':  {'X1': False, 'X2': False, 'X3': False, 'RND': True,  'O4': True},
    'N-5':  {'X1': False, 'X2': True,  'X3': True,  'RND': True,  'O4': True},
    'N-6':  {'X1': True,  'X2': True,  'X3': True,  'RND': True,  'O4': True},
}


def o3(binary, V, ks, Q=1):
    M = len(V); txt = '%d %d 1\n%s\n%d\n%s\n' % (M, Q, ' '.join(map(str, V)), len(ks), '\n'.join('0 %d' % k for k in ks))
    out = subprocess.run([binary], input=txt.encode(), capture_output=True, check=True).stdout.decode()
    return {int(l.split()[1]): [F(x) for x in l.split()[2:]] for l in out.splitlines()}


def rnd_inputs():
    rng = random.Random(20261228 + 1)
    return [(M, [rng.randrange(-8, 8) for _ in range(M)], k) for M in (5, 6, 8) for k in (2, 7, 13)]


def output_checks(ns, method, binary, RND):
    serve = ns[METHODS[method]]; res = {}; allouts = []
    def run(V, k): out = serve({}, 0, V, k, 1); allouts.append((V, k, out)); return out
    try:
        for x, name, ks in (('X1', 'X-1', (1, 2)), ('X2', 'X-2', (1, 2, 3)), ('X3', 'X-3', (1, 2, 3))):
            res[x] = any(run(FX[name]['V'], k) != [F(s) for s in FX[name]['stages'][str(k)]] for k in ks)
        miss = False
        for M, V, k in RND:
            miss |= run(V, k) != o3(binary, V, [k])[k]
        res['RND'] = miss
        res['O4'] = any(CH.o4(V, k, 1, out) for V, k, out in allouts)
        res['error'] = None
    except Exception as e:
        res = {c: True for c in ('X1', 'X2', 'X3', 'RND', 'O4')}; res['error'] = '%s: %s' % (type(e).__name__, e)
    return res


def model_job(cell, method, **kw):
    j = {'cell': cell, 'method': method, 'mode': 'model'}; j.update(kw); return CH.run_method(j)


def main():
    plan, out = sys.argv[1], sys.argv[2]
    binary = os.path.join(out, 'o3')
    if not os.path.exists(binary):
        subprocess.run(['gcc', '-O2', '-o', binary, os.path.join(HERE, 'o3.c'), '-lgmp'], check=True)
    cells = {json.loads(l)['id']: json.loads(l) for l in open(os.path.join(plan, 'inputs.jsonl'))}
    ag = json.load(open(os.path.join(out, 'agreement.json')))
    if ag.get('stage') != 'COMPLETE': print('CONTROLS\tREFUSED\tagreement incomplete'); sys.exit(1)
    runs = [json.loads(l) for l in open(os.path.join(out, 'runs.jsonl'))]
    C = {}
    plain = load.build('measured')[0]
    # ---------------- positive controls ----------------
    fxc = ['FX:X-1', 'FX:X-2', 'FX:X-3', 'FX:X-4']
    p1 = all(c in ag['cells'] and ag['cells'][c]['verdict'] == 'CERTIFIED' and 'O-1|oracle' in ag['cells'][c]['sources']
             and len(ag['cells'][c]['sources']) >= 2 * len(METHODS) + 1 for c in fxc if c in ag['cells'])
    C['P-1'] = {'result': 'PASS' if p1 and all(c in ag['cells'] for c in fxc) else 'FAIL', 'cells': {c: ag['cells'].get(c, {}).get('verdict') for c in fxc}}
    V = cells['FQ:Q3']['V'][0]
    p2 = {m: plain[METHODS[m]]({}, 0, V, 0, 3) == [Fraction(v, 3) for v in V] for m in METHODS}
    C['P-2'] = {'result': 'PASS' if all(p2.values()) else 'FAIL', 'by_method': p2}
    p3 = {m: all(plain[METHODS[m]]({}, 0, [5] * 7, k, 1) == [Fraction(5)] * 7 for k in range(6)) for m in METHODS}
    C['P-3'] = {'result': 'PASS' if all(p3.values()) else 'FAIL', 'by_method': p3}
    alt = [3, -3] * 4
    p4 = {m: all(plain[METHODS[m]]({}, 0, alt, k, 1) == [Fraction(v * (-1) ** k) for v in alt] for k in range(6)) for m in METHODS}
    C['P-4'] = {'result': 'PASS' if all(p4.values()) else 'FAIL', 'by_method': p4}
    hc = {'id': 'P-5', 'M': 6, 'Q': 1, 'V': [[8, 0, 0, 0, 0, 0]], 'req': [[0, 3]]}
    a = model_job(hc, 'IT-N:streaming')['model'][0]; b = model_job(hc, 'CD-B')['model'][0]
    got = {'IT-N:streaming': {p: a[p][0] for p in a}, 'CD-B': {p: b[p][0] for p in b}}
    # AMENDMENT-001 §5.1: the hand recount as first written gave CD-B INSTANTIATE 180; it omitted the k + 1 of range(k + 1),
    # evaluated once per site (6 charges). The original value is kept here; the corrected recount is 186.
    orig = {'IT-N:streaming': {'COLD': 0, 'CACHE': 0, 'INSTANTIATE': 144}, 'CD-B': {'COLD': 0, 'CACHE': 12, 'INSTANTIATE': 180}}
    want = {'IT-N:streaming': {'COLD': 0, 'CACHE': 0, 'INSTANTIATE': 144}, 'CD-B': {'COLD': 0, 'CACHE': 12, 'INSTANTIATE': 186}}
    C['P-5'] = {'result': 'PASS' if got == want else 'FAIL', 'hand_recount': want, 'hand_recount_as_first_written': orig,
                'first_written_matches': got == orig, 'meter': got}
    mt = MT.Meter(); mt.phase('INSTANTIATE'); r1 = mt.bin('Add', 5, 3); c1 = list(mt.charge['INSTANTIATE'])
    mt2 = MT.Meter(); mt2.phase('INSTANTIATE'); r2 = mt2.bin('Add', Fraction(1, 2), Fraction(1, 3)); c2 = list(mt2.charge['INSTANTIATE'])
    C['P-6'] = {'result': 'PASS' if (r1, c1, r2, c2) == (8, [1, 5, 1], Fraction(5, 6), [6, 20, 6]) else 'FAIL',
                'int_add': c1, 'rational_add': c2, 'expected': [[1, 5, 1], [6, 20, 6]]}
    bad7 = []; n7 = 0
    for r in runs:
        if r['method'] in ('RL', 'RL-R') and r['status'] == 'OK':
            c = cells[r['cell']]; M = c['M']
            for (vid, k), ops in zip(c['req'], r['author_ops']):
                w, _ = plain['path_weights'](M, k); nz = [d for d in range(M) if w[d]]
                pr = sum(1 for d in nz if 0 < d < M - d); si = len(nz) - 2 * pr
                wops = (k // 2 + 1) + (k + 1) // 2 + 3 * (k // 2) + max(k.bit_length(), 1) + len(nz)
                n7 += 1
                if ops != wops + M * (si + 2 * pr + (si + pr) - 1): bad7.append([r['cell'], r['mode'], k])
    C['P-7'] = {'result': 'PASS' if not bad7 and n7 else 'FAIL', 'readings_checked': n7, 'mismatches': bad7[:20]}
    rows = []; worst = 0.0
    for cid, c in sorted(cells.items()):
        if not (cid.startswith('FX:') or (c.get('axis') == 'A-1' and c['M'] <= 64)): continue
        M = c['M']; h = 2 * math.pi / M
        for vid, k in c['req']:
            Vv = c['V'][vid]; ex = plain['itn_serve']({}, 0, Vv, k, c['Q'])
            hat = [sum(Vv[j] * cmath.exp(-2j * math.pi * n * j / M) for j in range(M)) for n in range(M)]
            fl = [sum(hat[n] * cmath.exp(2j * math.pi * n * i / M) * math.cos(2 * math.pi * n / M) ** k for n in range(M)).real / M / c['Q'] for i in range(M)]
            cl = [sum(hat[n] * cmath.exp(2j * math.pi * n * i / M) * math.exp(-((n if n <= M // 2 else n - M) ** 2) * k * h * h / 2) for n in range(M)).real / M / c['Q'] for i in range(M)]
            scale = max(1.0, max(abs(v) for v in Vv) / c['Q'])
            err = max(abs(fl[i] - float(ex[i])) for i in range(M)) / scale
            dep = max(abs(cl[i] - float(ex[i])) for i in range(M))
            worst = max(worst, err); rows.append({'cell': cid, 'k': k, 'float_rel_error': err, 'classical_departure': dep})
    C['P-8'] = {'result': 'REPORTED', 'kind': 'approximation error (never EXACT)', 'max_float_rel_error': worst,
                'within_1e-10': worst <= 1e-10, 'rows': rows}
    p9 = [r for r in runs if r['method'] in ('RL', 'RL-R') and r['mode'] == 'measured' and r['status'] == 'OK']
    C['P-9'] = {'result': 'PASS' if p9 and all(r.get('P9') == 'PASS' for r in p9) else 'FAIL', 'runs': len(p9),
                'fail': [r['cell'] for r in p9 if r.get('P9') != 'PASS']}
    lint = load.lint_report()
    C['P-10'] = {'result': 'PASS' if not lint else 'FAIL', 'findings': lint}
    div = sorted(c for c, v in ag['cells'].items() if v['instrument_divergence'])
    C['P-11'] = {'result': 'PASS' if not div else 'FAIL', 'divergent_cells': div}
    p12 = {}
    for name, (commit, path) in {'exchange_core.upstream.py': ('b79c4275c2fe1aa81ced189aba3a7786e02d363b', 'Scripts/exchange_core.py'),
                                 'exchange_core.base.py': ('cc0fdd2c8ae5e543f1db9ecf41d20b37396d1e94', 'Scripts/exchange_core.py'),
                                 'A_withdrawal.upstream.py': ('b79c4275c2fe1aa81ced189aba3a7786e02d363b', 'Scripts/A_withdrawal.py')}.items():
        g = subprocess.run(['git', '-C', REPO, 'show', '%s:%s' % (commit, path)], capture_output=True)
        p12[name] = g.returncode == 0 and hashlib.sha256(g.stdout).hexdigest() == load.PINNED[name]
    C['P-12'] = {'result': 'PASS' if all(p12.values()) else 'FAIL', 'files': p12}
    # ---------------- adversarial controls ----------------
    RND = rnd_inputs()
    base = {m: output_checks(plain, m, binary, RND) for m in sorted({t for t, _ in MUTANTS.values()})}
    C['N-baseline'] = {'result': 'PASS' if not any(v for b in base.values() for kk, v in b.items() if kk != 'error') else 'FAIL', 'by_method': base}
    for nid, (method, mut) in MUTANTS.items():
        ns = load.build('measured', mutant=mut)[0]
        got = output_checks(ns, method, binary, RND)
        beh = all(got[c] == PRED[nid][c] for c in PRED[nid])
        C[nid] = {'method': method, 'caught': {c: got[c] for c in PRED[nid]}, 'predicted': PRED[nid], 'error': got['error'],
                  'result': 'AS_PREDICTED' if beh else 'NOT_AS_PREDICTED'}
    sa = {'id': 'N-7', 'M': 6, 'Q': 1, 'V': [[3, 1, 4, 1, 5, 9], [2, 7, 1, 8, 2, 8]], 'req': [[0, 6], [1, 6]]}
    ok0 = model_job(sa, 'CD-B')['accounting_fail']
    mut7 = [('methods', '        state[k] = cdb_weights(k)\n', '        pause()\n        state[k] = cdb_weights(k)\n        resume()\n')]
    m7 = model_job(sa, 'CD-B', mutant=mut7)['accounting_fail']
    C['N-7'] = {'baseline_accounting_fail': ok0, 'mutant_accounting_fail': m7, 'predicted': {'C-ACC': True, 'outputs': False},
                'result': 'AS_PREDICTED' if ok0 == 0 and m7 > 0 else 'NOT_AS_PREDICTED'}
    x3 = {'id': 'N-8', 'M': 6, 'Q': 1, 'V': [FX['X-3']['V']], 'req': [[0, 3]]}
    g0 = model_job(x3, 'IT-F:streaming'); g1 = model_job(x3, 'IT-F:streaming', gcd_charge=False)
    C['N-8'] = {'baseline': [g0['kinds'].get('gcd', 0), g0['gcd_events']], 'mutant': [g1['kinds'].get('gcd', 0), g1['gcd_events']],
                'outputs_equal': g0['out_sha256'] == g1['out_sha256'], 'predicted': {'C-GCD': True, 'outputs': False},
                'result': 'AS_PREDICTED' if g0['kinds'].get('gcd', 0) == g0['gcd_events'] and g1['kinds'].get('gcd', 0) != g1['gcd_events'] and g0['out_sha256'] == g1['out_sha256'] else 'NOT_AS_PREDICTED'}
    mut9 = [('methods', '    return [Fraction(x, den) for x in n]\n', '    return [(x, den) for x in n]\n')]
    try:
        CH.run_method({'cell': x3, 'method': 'IT-N:streaming', 'mode': 'measured', 'mutant': mut9}); n9 = 'not refused'
    except CH.NonCanonical as e:
        n9 = 'NONCANONICAL: %s' % e
    C['N-9'] = {'outcome': n9, 'predicted': {'C-SER': True}, 'result': 'AS_PREDICTED' if n9.startswith('NONCANONICAL') else 'NOT_AS_PREDICTED'}
    # N-10: the verifier, on a runs file written by the real runner (L-10)
    tmp = tempfile.mkdtemp(prefix='rlt004a-n10-')
    subprocess.run([sys.executable, '-I', '-B', os.path.join(HERE, 'run.py'), plan, tmp, '--only', 'FX:X-2'], check=True, capture_output=True)
    roster = {k for k in json.load(open(os.path.join(plan, 'roster.json')))['jobs'] if k.startswith('FX:X-2|')}
    lines = open(os.path.join(tmp, 'runs.jsonl')).read().splitlines()
    ok_rec = next(i for i, l in enumerate(lines) if json.loads(l)['status'] == 'OK' and json.loads(l)['mode'] == 'model')
    stripped = json.loads(lines[ok_rec]); del stripped['out_sha256']
    cases = {'intact': lines, 'drop': lines[1:], 'duplicate': lines + lines[:1], 'malformed': lines[:-1] + ['{not json'],
             'missing_field': lines[:ok_rec] + [json.dumps(stripped)] + lines[ok_rec + 1:]}
    expect = {'intact': None, 'drop': 'missing', 'duplicate': 'duplicate', 'malformed': 'malformed', 'missing_field': 'OK record without'}
    n10 = {}
    for nm, ls in cases.items():
        rs, _ = VF.verify(roster, ls)
        n10[nm] = {'reasons': rs[:3], 'as_predicted': (not rs) if expect[nm] is None else any(x.startswith(expect[nm]) for x in rs)}
    C['N-10'] = {'cases': n10, 'result': 'AS_PREDICTED' if all(v['as_predicted'] for v in n10.values()) else 'NOT_AS_PREDICTED'}
    # N-11: inputs outside the domain
    dom = {}
    for nm, cell in (('k<0', {'id': 'N-11a', 'M': 6, 'Q': 1, 'V': [[1, 0, 0, 0, 0, 0]], 'req': [[0, -1]]}),
                     ('M<3', {'id': 'N-11b', 'M': 2, 'Q': 1, 'V': [[1, 0]], 'req': [[0, 1]]})):
        jf = os.path.join(tmp, 'n11.json'); json.dump({'kind': 'method', 'cell': cell, 'method': 'RL', 'mode': 'measured'}, open(jf, 'w'))
        dom[nm] = json.loads(subprocess.run([sys.executable, '-I', '-B', os.path.join(HERE, 'child.py'), jf], capture_output=True, text=True).stdout)['status']
    up = load.build('measured', xc='upstream')[0]; bs = load.build('measured', xc='base')[0]
    def outcome(fn, *a):
        try: fn(*a); return 'returned a value'
        except ValueError as e: return 'refused: %s' % e
    dom['upstream k=-1'] = outcome(up['heat_read'], [Fraction(1)] + [Fraction(0)] * 5, -1)
    dom['base k=-1'] = outcome(bs['heat_read'], [Fraction(1)] + [Fraction(0)] * 5, -1)
    dom['upstream M=2'] = outcome(up['heat_read'], [Fraction(1), Fraction(0)], 1)
    pred = {'k<0': 'REFUSED', 'M<3': 'REFUSED', 'upstream k=-1': 'returned a value', 'base k=-1': 'refused', 'upstream M=2': 'returned a value'}
    C['N-11'] = {'outcomes': dom, 'predicted': pred, 'result': 'AS_PREDICTED' if all(dom[k].startswith(v) for k, v in pred.items()) else 'NOT_AS_PREDICTED'}
    pos = [k for k in C if k.startswith('P-') and C[k]['result'] not in ('PASS', 'REPORTED')]
    neg = [k for k in C if k.startswith('N-') and C[k]['result'] not in ('AS_PREDICTED', 'PASS')]
    C['summary'] = {'positive_not_passing': pos, 'adversarial_not_as_predicted': neg}
    json.dump(C, open(os.path.join(out, 'controls.json'), 'w'), indent=1, sort_keys=True, default=str)
    for k in sorted(C):
        if k != 'summary': print('%s\t%s' % (k, C[k]['result']))
    print('CONTROLS\t%s' % ('COMPLETE' if not pos and not neg else 'FINDINGS'), pos + neg)


if __name__ == '__main__':
    main()

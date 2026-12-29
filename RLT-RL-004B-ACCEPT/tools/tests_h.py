"""RLT-RL-004B acceptance hardening 001: adversarial controls AH-1 to AH-17 and AH-P1 to AH-P3 of the corrected layer,
each with its registered prediction (HARDENING-001.md §4). usage: python3 -I -B tests_h.py REPOROOT OUT.json
Works on doctored copies of the sealed developer evidence and of the dry-run fixture, in temporary directories."""
import copy, json, os, subprocess, sys, tempfile
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import common_h as CH
import receipt_h as RH


def main():
    root, outp = sys.argv[1], sys.argv[2]
    CH.verify_candidate(root)
    dev = os.path.join(root, 'RLT-RL-004B', 'evidence', 'dev'); fx = os.path.join(root, 'RLT-RL-004B-ACCEPT', 'fixtures', 'dryrun-quick')
    pd = os.path.join(root, 'RLT-RL-004B', 'plan'); regp = os.path.join(root, 'RLT-RL-004B', 'registration.json')
    def cmp(d, r, quick=True):
        o = os.path.join(tempfile.mkdtemp(prefix='h001-t-'), 'c.json')
        subprocess.run([sys.executable, '-I', '-B', os.path.join(HERE, 'compare_h.py'), d, r, pd, o] + (['--quick'] if quick else []), check=True, capture_output=True)
        return json.load(open(o))
    def rcp(w, quick=True):
        o = tempfile.mkdtemp(prefix='h001-r-')
        p = subprocess.run([sys.executable, '-I', '-B', os.path.join(HERE, 'receipt_h.py'), w, pd, regp, o] + (['--quick'] if quick else []), capture_output=True, text=True)
        r = json.load(open(os.path.join(o, 'receipt_h.json'))); r['exit'] = p.returncode
        return {s['section']: s for s in r['sections']} | {'_exit': p.returncode, '_complete': r['rosters_complete']}
    rep = CH.read_runs(os.path.join(fx, 'runs.jsonl.gz')); drec = CH.read_runs(os.path.join(dev, 'runs.jsonl.gz'))
    cells = {json.loads(l)['id']: json.loads(l) for l in open(os.path.join(pd, 'inputs.jsonl'))}
    ok = [i for i, r in enumerate(rep) if r['status'] == 'OK' and r['mode'] == 'model']
    def wr(src, recs, rel='runs.jsonl.gz'):
        d = CH.copy_dir(src); CH.write_runs(os.path.join(d, rel), recs); return d
    T = {}
    def put(i, pred, observed, passed): T[i] = {'predicted': pred, 'observed': observed, 'as_predicted': bool(passed)}
    k0 = CH.key(rep[ok[0]])
    c = cmp(dev, wr(fx, rep[:ok[0]] + rep[ok[0] + 1:])); put('AH-1', 'NOT_REPRODUCED, the key MISSING', [c['verdict'], c['runs']['counts']['MISSING']],
                                                             c['verdict'] == 'NOT_REPRODUCED' and any(x['key'] == k0 for x in c['runs']['detail'].get('MISSING', [])))
    c = cmp(dev, wr(fx, rep + [rep[ok[0]]])); put('AH-2', 'NOT_REPRODUCED, DUPLICATE', [c['verdict'], c['runs']['counts']['DUPLICATE']], c['verdict'] == 'NOT_REPRODUCED' and c['runs']['counts']['DUPLICATE'] == 1)
    i0 = next(i for i, r in enumerate(drec) if CH.key(r) == k0); bogus = dict(drec[i0], out_sha256='0' * 64)
    c = cmp(wr(dev, drec[:i0] + [bogus] + drec[i0:]), fx); put('AH-3', 'NOT_REPRODUCED, DUPLICATE (developer side)', [c['verdict'], c['runs']['counts']['DUPLICATE']], c['verdict'] == 'NOT_REPRODUCED' and c['runs']['counts']['DUPLICATE'] == 1)
    c = cmp(dev, wr(fx, rep + [dict(rep[ok[0]], cell='B9:not-registered')])); put('AH-4', 'NOT_REPRODUCED, EXTRA', [c['verdict'], c['runs']['counts']['EXTRA']], c['verdict'] == 'NOT_REPRODUCED' and c['runs']['counts']['EXTRA'] == 1)
    r2 = copy.deepcopy(rep); r2[ok[0]] = {k: v for k, v in r2[ok[0]].items() if k not in ('out_sha256', 'model')}; r2[ok[0]]['status'] = 'TIMEOUT'
    c = cmp(dev, wr(fx, r2)); put('AH-5', 'REPRODUCED_WITH_MACHINE_DEPENDENT_OUTCOMES, never EXACT', [c['verdict'], c['runs']['counts']['MACHINE_DEPENDENT']],
                                  c['verdict'] == 'REPRODUCED_WITH_MACHINE_DEPENDENT_OUTCOMES' and c['runs']['counts']['MACHINE_DEPENDENT'] == 1)
    # AH-6, AH-8 need a developer TIMEOUT inside the mode: in full mode, against the developer evidence itself
    tk = next(i for i, r in enumerate(drec) if r['status'] == 'TIMEOUT')
    d6 = copy.deepcopy(drec); d6[tk] = dict(d6[tk], status='ERROR', reason='doctored')
    c = cmp(dev, wr(dev, d6), quick=False); put('AH-6', 'NOT_REPRODUCED, MISMATCH (ERROR against TIMEOUT)', [c['verdict'], c['runs']['counts']['MISMATCH']], c['verdict'] == 'NOT_REPRODUCED' and c['runs']['counts']['MISMATCH'] == 1)
    r7 = copy.deepcopy(rep); r7[ok[1]] = dict(r7[ok[1]], status='STOPPED', reason='doctored')
    c = cmp(dev, wr(fx, r7)); put('AH-7', 'NOT_REPRODUCED, MISMATCH (unjustified STOPPED)', [c['verdict'], c['runs']['counts']['MISMATCH']], c['verdict'] == 'NOT_REPRODUCED' and c['runs']['counts']['MISMATCH'] == 1)
    # AH-8: an OK record replaced by TIMEOUT, and the next cell of its series by STOPPED, on the replay side (full mode)
    sers = {}
    for i, r in enumerate(drec):
        if r['status'] == 'OK' and r['mode'] == 'model' and r['method'] != 'O-3':
            c0 = cells[r['cell']]; sers.setdefault((c0['series'], r['method'], r['mode']), []).append((c0['sorder'], c0['order'], i))
    s8 = next(v for v in sers.values() if len(v) >= 2); s8.sort()
    a8, b8 = s8[0][2], s8[1][2]
    d8 = copy.deepcopy(drec); d8[a8] = {k: v for k, v in d8[a8].items() if k not in ('out_sha256', 'model')}; d8[a8]['status'] = 'TIMEOUT'
    d8[b8] = {k: v for k, v in d8[b8].items() if k not in ('out_sha256', 'model')}; d8[b8]['status'] = 'STOPPED'
    c = cmp(dev, wr(dev, d8), quick=False); put('AH-8', 'MACHINE_DEPENDENT for both keys', [c['verdict'], c['runs']['counts']['MACHINE_DEPENDENT'], c['runs']['counts']['MISMATCH']],
                                                 c['runs']['counts']['MACHINE_DEPENDENT'] == 2 and c['runs']['counts']['MISMATCH'] == 0 and c['verdict'] != 'EXACT_REPRODUCTION')
    def doc(fn, edit):
        d = CH.copy_dir(fx); p = CH.find(d, fn); o = json.load(CH.opener(p)); o = edit(o) or o
        if p.endswith('.gz'): os.remove(p); p = p[:-3]
        json.dump(o, open(p, 'w')); return d
    r = rcp(doc('hypotheses.json', lambda h: h.pop('H-12') and None)); put('AH-9', 'hypotheses roster FAIL, H-12 named', r['HYPOTHESES_ROSTER']['problems'][:3],
                                                                         r['HYPOTHESES_ROSTER']['status'] == 'FAIL' and any('H-12' in p for p in r['HYPOTHESES_ROSTER']['problems']) and r['_exit'] == 1)
    r = rcp(doc('controls.json', lambda c: c['controls'].pop('N-12') and None)); put('AH-10', 'controls roster FAIL, N-12 named', r['CONTROLS_ROSTER']['problems'],
                                                                                    r['CONTROLS_ROSTER']['status'] == 'FAIL' and 'missing: N-12' in r['CONTROLS_ROSTER']['problems'])
    def flip(c):
        c['controls']['P-5']['as_predicted'] = False; c['controls']['N-12']['as_predicted'] = False; c['all_as_predicted'] = True; c['otherwise_than_predicted'] = []
    r = rcp(doc('controls.json', flip)); cc = r['CONTROL_COMPLETENESS']
    put('AH-11', 'recomputed findings list both; FINDINGS', [cc['status'], cc['findings_recomputed'], cc['file_summary_consistent']],
        cc['status'] == 'FINDINGS' and {'P-5', 'N-12'} <= set(cc['findings_recomputed']) and cc['file_summary_consistent'] is False)
    def word(h): h['H-12']['verdict'] = 'PROBABLY'
    r = rcp(doc('hypotheses.json', word)); put('AH-12', 'hypotheses roster FAIL', r['HYPOTHESES_ROSTER']['problems'][:3], r['HYPOTHESES_ROSTER']['status'] == 'FAIL')
    r = rcp(doc('exhaustive.json', lambda x: x.pop(0) and None)); put('AH-13', 'experiments roster FAIL', r['EXPERIMENTS_ROSTER']['problems'][:3], r['EXPERIMENTS_ROSTER']['status'] == 'FAIL')
    r = rcp(doc('transfer.json', lambda t: t.pop('D-WAVE/S1') and None)); put('AH-14', 'experiments roster FAIL', r['EXPERIMENTS_ROSTER']['problems'][:3], r['EXPERIMENTS_ROSTER']['status'] == 'FAIL')
    reg = json.load(open(regp)); hyp, ctl, voc, exps = RH.rosters(reg)
    import reevaluate_h as RE
    Hh = RE.hardened(json.load(open(os.path.join(fx, 'hypotheses.json'))), json.load(open(os.path.join(fx, 'graphs.json'))), json.load(CH.opener(os.path.join(fx, 'tables.json.gz'))))
    base_ok = RH.check_hypotheses(Hh, hyp, voc, exps)
    h15 = dict(Hh); h15.pop('H-20 (as-written criteria)'); h15.pop('H-20 (B-16 rule)')
    p15 = RH.check_hypotheses(h15, hyp, voc, exps)
    put('AH-15', 'hypotheses roster FAIL (H-20 collapsed)', p15, not base_ok and any('H-20' in p for p in p15))
    h16 = dict(Hh); h16.pop('H-25 (as written)'); p16 = RH.check_hypotheses(h16, hyp, voc, exps)
    put('AH-16', 'hypotheses roster FAIL (H-25 as-written entry removed)', p16, not base_ok and any('H-25' in p for p in p16))
    def dup(x): x.append(x[0])
    c = cmp(dev, doc('exhaustive.json', dup)); e = c['experiments']['exhaustive.json']
    put('AH-17', 'experiment comparison FAIL, DUPLICATE', [c['verdict'], e.get('duplicate_replay')], c['verdict'] == 'NOT_REPRODUCED' and e.get('duplicate_replay'))
    c = cmp(dev, fx); put('AH-P1', 'EXACT_REPRODUCTION (quick)', [c['verdict'], c['runs']['counts']], c['verdict'] == 'EXACT_REPRODUCTION')
    c = cmp(dev, dev, quick=False); put('AH-P2', 'EXACT_REPRODUCTION (full)', [c['verdict'], c['runs']['counts']], c['verdict'] == 'EXACT_REPRODUCTION')
    r1 = rcp(dev, quick=False); r2 = rcp(fx)
    put('AH-P3', 'every roster complete; N-2 and N-20 reported as FINDINGS', [r1['_complete'], r1['CONTROL_COMPLETENESS']['findings_recomputed'], r2['_complete'], r2['CONTROL_COMPLETENESS']['findings_recomputed']],
        r1['_complete'] and r2['_complete'] and r1['CONTROL_COMPLETENESS']['findings_recomputed'] == ['N-2', 'N-20'] == r2['CONTROL_COMPLETENESS']['findings_recomputed'])
    out = {'tests': T, 'all_as_predicted': all(v['as_predicted'] for v in T.values()), 'otherwise': sorted(k for k, v in T.items() if not v['as_predicted'])}
    json.dump(out, open(outp, 'w'), sort_keys=True, indent=1, ensure_ascii=False, default=str)
    for k in sorted(T, key=lambda s: (s.startswith('AH-P'), int(''.join(ch for ch in s if ch.isdigit())))):
        print('%-6s %s  %s' % (k, 'AS PREDICTED' if T[k]['as_predicted'] else 'OTHERWISE', json.dumps(T[k]['observed'], default=str)[:150]))


if __name__ == '__main__':
    main()

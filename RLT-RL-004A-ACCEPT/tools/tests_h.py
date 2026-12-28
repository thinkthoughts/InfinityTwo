"""HARDENING-001 §3 tests: genuine-schema positive and adversarial cases, with the registered predictions.
usage: python3 -I -B tests_h.py REPO_ROOT OUT.json
Every fixture is a genuine file written by the candidate's own run.py, agree.py or controls.py, or derived from one
with the single change the test names; a changed runs file is re-read by the real agree.py. Nothing is measured.
Each test is also run on the candidate's compare.py / receipt.py, and that outcome is recorded beside it."""
import copy, gzip, json, os, shutil, subprocess, sys, tempfile

PY = [sys.executable, '-I', '-B']


def main():
    root, outp = sys.argv[1], sys.argv[2]
    C = os.path.join(root, 'RLT-RL-004A'); CT = os.path.join(C, 'tools'); P = os.path.join(C, 'plan')
    H = os.path.join(root, 'RLT-RL-004A-ACCEPT'); HT = os.path.join(H, 'tools')
    ROSTER, INPUTS = os.path.join(P, 'roster.json'), os.path.join(P, 'inputs.jsonl')
    tmp = tempfile.mkdtemp(prefix='rlt004a-h001-')
    rd = lambda p: [json.loads(l) for l in (gzip.open(p, 'rt') if p.endswith('.gz') else open(p))]
    dev = rd(os.path.join(C, 'evidence/dev/runs.jsonl.gz'))
    rep_q = rd(os.path.join(H, 'fixtures/dryrun-quick/runs.jsonl.gz'))
    jl = lambda p: json.load(open(p))
    DEV_AG, DEV_CT, DEV_HY = (jl(os.path.join(C, 'evidence/dev', f)) for f in ('agreement.json', 'controls.json', 'hypotheses.json'))
    Q_HY = os.path.join(C, 'evidence/dev/quick/hypotheses.json')
    DQ = os.path.join(H, 'fixtures/dryrun-quick')
    n = [0]

    def write(recs, path):
        with open(path, 'w') as f:
            for r in recs: f.write((r if isinstance(r, str) else json.dumps(r, sort_keys=True)) + '\n')
        return path

    def run(args):
        return subprocess.run(PY + args, capture_output=True, text=True)

    def compare(devr, repr_, quick=False):
        n[0] += 1; d = os.path.join(tmp, 'c%d' % n[0]); os.makedirs(d)
        a, b = write(devr, os.path.join(d, 'dev.jsonl')), write(repr_, os.path.join(d, 'rep.jsonl'))
        q = ['--quick'] if quick else []
        run([os.path.join(HT, 'compare_h.py'), ROSTER, INPUTS, a, b, os.path.join(d, 'h.json')] + q)
        run([os.path.join(CT, 'compare.py'), ROSTER, a, b, os.path.join(d, 'c.json')] + (['--quick', INPUTS] if quick else []))
        hj = jl(os.path.join(d, 'h.json')); cj = jl(os.path.join(d, 'c.json')) if os.path.exists(os.path.join(d, 'c.json')) else {}
        return hj, cj.get('REPRODUCTION'), os.path.join(d, 'h.json'), os.path.join(d, 'c.json')

    def receipt(agreement=None, runs=None, controls=None, hyp=None, cmp_h=None, cmp_c=None, devh=None, quick=False):
        n[0] += 1; d = os.path.join(tmp, 'r%d' % n[0]); os.makedirs(d)
        if runs is not None:
            write(runs, os.path.join(d, 'runs.jsonl')); run([os.path.join(CT, 'agree.py'), P, d] + (['--quick'] if quick else []))
        else:
            json.dump(agreement, open(os.path.join(d, 'agreement.json'), 'w'))
        if agreement is not None and runs is not None:
            a = jl(os.path.join(d, 'agreement.json')); agreement(a); json.dump(a, open(os.path.join(d, 'agreement.json'), 'w'))
        json.dump(controls, open(os.path.join(d, 'controls.json'), 'w')); json.dump(hyp, open(os.path.join(d, 'hypotheses.json'), 'w'))
        dh = devh or os.path.join(C, 'evidence/dev/hypotheses.json')
        run([os.path.join(HT, 'receipt_h.py'), d, cmp_h, dh, INPUTS] + (['--quick'] if quick else []))
        run([os.path.join(CT, 'receipt.py'), d, cmp_c, dh])
        rh = jl(os.path.join(d, 'receipt-h001.json'))
        rc = dict(l.split('\t') for l in open(os.path.join(d, 'receipt.tsv')).read().splitlines()) if os.path.exists(os.path.join(d, 'receipt.tsv')) else {}
        return rh, rc

    key = lambda r: (r['cell'], r['method'], r['mode'])
    def setrec(recs, k, new):
        out = []
        for r in recs: out.append(new(r) if key(r) == k else r)
        return out
    stub = lambda r, status, reason: {'cell': r['cell'], 'method': r['method'], 'mode': r['mode'], 'kind': r['kind'], 'status': status,
                                      'reason': reason, 'runner_wall_s': 1.0}
    T = {}
    # Addendum 1 (written after test run 1, which is kept as evidence/tests-run1.json): the registered counts for T-A6 and
    # T-A13 left out the two later STOPPED records of the same series, whose stated cause no longer exists in the replay.
    ADDENDUM = {'T-A6': ['EXECUTION_ERRORS', 0, 3], 'T-A13': ['DIFFERENT', 1, 3]}
    def record(tid, pred, got, cand, extra=None):
        T[tid] = {'predicted': pred, 'hardened': got, 'candidate': cand, 'pass_registered': got == pred}
        if tid in ADDENDUM: T[tid]['addendum_1_prediction'] = ADDENDUM[tid]
        T[tid]['pass'] = got == ADDENDUM.get(tid, pred)
        if extra: T[tid].update(extra)

    devcmp, devcmp_c, DEVCMP_H, DEVCMP_C = compare(dev, dev)
    # ---------------- positive ----------------
    rh, rc = receipt(agreement=DEV_AG, controls=DEV_CT, hyp=DEV_HY, cmp_h=DEVCMP_H, cmp_c=DEVCMP_C)
    got = [devcmp['REPRODUCTION'], devcmp['categories']['EXACT'], rh['ANSWER_CORRECTNESS']['status'], rh['ANSWER_CORRECTNESS']['certified'],
           rh['CONTROL_COMPLETENESS']['status'], rh['COST_FINDINGS']['status']]
    record('T-P1', ['SAME', 3887, 'CERTIFIED', 199, 'COMPLETE', 'SAME_VERDICTS'], got, [devcmp_c, rc.get('ANSWER_CORRECTNESS')])
    qc, qc_c, QH, QC = compare(dev, rep_q, quick=True)
    rh, rc = receipt(agreement=jl(os.path.join(DQ, 'agreement.json')), controls=jl(os.path.join(DQ, 'controls.json')),
                     hyp=jl(os.path.join(DQ, 'hypotheses.json')), cmp_h=QH, cmp_c=QC, devh=Q_HY, quick=True)
    got = [qc['REPRODUCTION'], qc['categories']['EXACT'], rh['ANSWER_CORRECTNESS']['status'], rh['ANSWER_CORRECTNESS']['certified'],
           rh['CONTROL_COMPLETENESS']['status'], rh['COST_FINDINGS']['status']]
    record('T-P2', ['SAME', 2132, 'CERTIFIED', 108, 'COMPLETE', 'SAME_VERDICTS'], got, [qc_c, rc.get('ANSWER_CORRECTNESS')])
    # T-P3: a method run times out earlier in its series; the runner's own STOPPED records follow
    p3 = setrec(dev, ('A1:k=M:M128', 'CD-MD', 'model'), lambda r: stub(r, 'TIMEOUT', 'cpu limit 120 s (signal 24)'))
    for M in (256, 512, 1024):
        p3 = setrec(p3, ('A1:k=M:M%d' % M, 'CD-MD', 'model'), lambda r: stub(r, 'STOPPED', 'series stopped after A1:k=M:M128: TIMEOUT'))
    c3, c3c, C3H, C3C = compare(dev, p3)
    rh, _ = receipt(runs=p3, controls=DEV_CT, hyp=DEV_HY, cmp_h=C3H, cmp_c=C3C)
    record('T-P3', ['SAME', 2, 'CERTIFIED'], [c3['REPRODUCTION'], c3['categories']['MACHINE_DEPENDENT'], rh['ANSWER_CORRECTNESS']['status']], c3c)
    # T-P4: the developer's TIMEOUT completes on the replay machine; the next cell then times out and the last stops
    donor = next(r for r in dev if key(r) == ('A1:k=2M:M128', 'CD-MD', 'model'))
    p4 = setrec(dev, ('A1:k=2M:M256', 'CD-MD', 'model'), lambda r: dict(donor, cell='A1:k=2M:M256'))
    p4 = setrec(p4, ('A1:k=2M:M512', 'CD-MD', 'model'), lambda r: stub(r, 'TIMEOUT', 'cpu limit 120 s (signal 24)'))
    p4 = setrec(p4, ('A1:k=2M:M1024', 'CD-MD', 'model'), lambda r: stub(r, 'STOPPED', 'series stopped after A1:k=2M:M512: TIMEOUT'))
    c4, c4c, _, _ = compare(dev, p4)
    record('T-P4', ['SAME', True], [c4['REPRODUCTION'], c4['categories']['MACHINE_DEPENDENT'] >= 1], c4c,
           {'machine_dependent': c4['categories']['MACHINE_DEPENDENT']})
    # ---------------- adversarial: G-1 ----------------
    to = lambda r: stub(r, 'TIMEOUT', 'cpu limit 120 s (signal 24)')
    for tid, runs, tam in (('T-A1', setrec(dev, ('A2:M64:k10000', 'O-3', 'oracle'), to), None),
                           ('T-A2', [to(r) if r['cell'] == 'FX:X-4' else r for r in dev], None),
                           ('T-A3', dev, lambda a: a['cells'].pop('A1:k=3:M64')),
                           ('T-A4', dev, lambda a: a['cells'].__setitem__('A9:extra', dict(a['cells']['FX:X-1'])))):
        rh, rc = receipt(runs=runs, agreement=tam, controls=DEV_CT, hyp=DEV_HY, cmp_h=DEVCMP_H, cmp_c=DEVCMP_C)
        record(tid, 'INCOMPLETE_COVERAGE', rh['ANSWER_CORRECTNESS']['status'], rc.get('ANSWER_CORRECTNESS'))
    a5 = setrec(dev, ('FX:X-2', 'CD-B', 'measured'), lambda r: dict(r, out_sha256='0' * 64))
    rh, rc = receipt(runs=a5, controls=DEV_CT, hyp=DEV_HY, cmp_h=DEVCMP_H, cmp_c=DEVCMP_C)
    record('T-A5', 'FAILURES', rh['ANSWER_CORRECTNESS']['status'], rc.get('ANSWER_CORRECTNESS'))
    # ---------------- adversarial: G-2 and reproduction ----------------
    err = lambda r: stub(r, 'ERROR', 'ZeroDivisionError: Fraction division by zero')
    kto, kok = ('A1:k=2M:M256', 'CD-MD', 'model'), ('FX:X-2', 'CD-B', 'model')
    cases = {
        'T-A6': (dev, setrec(dev, kto, err), ['EXECUTION_ERRORS', 0, 1]),
        'T-A7': (setrec(dev, kok, err), setrec(dev, kok, err), ['EXECUTION_ERRORS', 0, 1]),
        'T-A8': (dev, setrec(dev, kok, err), ['EXECUTION_ERRORS', 0, 1]),
        'T-A9': (dev, setrec(dev, ('A1:k=3:M64', 'RL', 'model'), lambda r: stub(r, 'STOPPED', 'series stopped after A1:k=3:M32: TIMEOUT')), ['EXECUTION_ERRORS', 0, 1]),
        'T-A10': (dev, setrec(dev, kok, lambda r: stub(r, 'NONCANONICAL', 'request 0: a value of type tuple')), ['EXECUTION_ERRORS', 0, 1]),
    }
    charged = lambda r: dict(r, model=[dict(r['model'][0], INSTANTIATE=[r['model'][0]['INSTANTIATE'][0], r['model'][0]['INSTANTIATE'][1] + 1, r['model'][0]['INSTANTIATE'][2]])] + r['model'][1:])
    cases['T-A11'] = (dev, setrec(dev, ('A2:M6:k13', 'RL', 'model'), charged), ['DIFFERENT', 1, 0])
    cases['T-A12'] = (dev, setrec(dev, ('FX:X-2', 'IT-N:streaming', 'measured'), lambda r: dict(r, out_sha256='f' * 64)), ['DIFFERENT', 1, 0])
    cases['T-A13'] = (dev, setrec(setrec(dev, ('A2:M6:k13', 'RL', 'model'), charged), kto, err), ['DIFFERENT', 1, 1])
    for tid, (dv, rp, pred) in cases.items():
        c, cc, _, _ = compare(dv, rp)
        record(tid, pred, [c['REPRODUCTION'], c['categories']['DIFFERENT'], c['categories']['EXECUTION_ERROR']], cc)
    bad = [json.dumps(r, sort_keys=True) for r in dev][:-1] + ['{not json']
    c, cc, _, _ = compare(dev, bad)
    record('T-A14', 'NOT_COMPARED', c['REPRODUCTION'], cc)
    # ---------------- adversarial: G-3 and controls ----------------
    def ctl(tid, change, pred):
        ct = copy.deepcopy(DEV_CT); change(ct)
        rh, rc = receipt(agreement=DEV_AG, controls=ct, hyp=DEV_HY, cmp_h=DEVCMP_H, cmp_c=DEVCMP_C)
        record(tid, pred, rh['CONTROL_COMPLETENESS']['status'], rc.get('CONTROL_COMPLETENESS'), {'detail': rh['CONTROL_COMPLETENESS']})
    ctl('T-A15', lambda c: c.pop('N-5'), 'INCOMPLETE')
    ctl('T-A16', lambda c: c['N-4']['caught'].__setitem__('RND', False), 'FAILED')
    def a17(c): c['P-5']['result'] = 'FAIL'; c['summary'] = {'positive_not_passing': [], 'adversarial_not_as_predicted': []}
    ctl('T-A17', a17, 'FAILED')
    ctl('T-A18', lambda c: c.__setitem__('N-12', {'result': 'AS_PREDICTED'}), 'FAILED')
    ctl('T-A19', lambda c: c['P-8'].__setitem__('result', 'PASS'), 'FAILED')
    ctl('T-A20', lambda c: c['P-2']['by_method'].pop('CD-MC'), 'FAILED')
    def a21(c): c['N-2']['caught']['X2'] = True; c['N-2']['predicted']['X2'] = True
    ctl('T-A21', a21, 'FAILED')
    ctl('T-A22', lambda c: c['summary']['positive_not_passing'].append('P-3'), 'FAILED')
    ctl('T-A23', lambda c: c['P-5'].pop('hand_recount_as_first_written'), 'FAILED')
    # ---------------- adversarial: cost findings ----------------
    hy = copy.deepcopy(DEV_HY); hy['hypotheses'].pop("H-9'")
    rh, rc = receipt(agreement=DEV_AG, controls=DEV_CT, hyp=hy, cmp_h=DEVCMP_H, cmp_c=DEVCMP_C)
    record('T-A24', 'INCOMPLETE', rh['COST_FINDINGS']['status'], rc.get('COST_FINDINGS'))
    hy = copy.deepcopy(DEV_HY); hy['hypotheses']['H-7']['verdict'] = 'REFUTED'
    rh, rc = receipt(agreement=DEV_AG, controls=DEV_CT, hyp=hy, cmp_h=DEVCMP_H, cmp_c=DEVCMP_C)
    record('T-A25', 'VERDICTS_DIFFER', rh['COST_FINDINGS']['status'], rc.get('COST_FINDINGS'))
    passed = sum(1 for v in T.values() if v['pass'])
    doc = {'tests': T, 'passed': passed, 'total': len(T), 'result': 'PASS' if passed == len(T) else 'FAIL',
           'passed_against_registration': sum(1 for v in T.values() if v['pass_registered']),
           'corrected_by_addendum_1': sorted(ADDENDUM)}
    json.dump(doc, open(outp, 'w'), indent=1, sort_keys=True)
    for k in sorted(T, key=lambda x: (x[2], int(x[3:]))):
        v = T[k]; print('%-6s %-4s hardened=%s candidate=%s' % (k, 'PASS' if v['pass'] else 'FAIL', v['hardened'], v['candidate']))
    print('TESTS_H001\t%s\t%d/%d' % (doc['result'], passed, len(T)))
    shutil.rmtree(tmp, ignore_errors=True)
    sys.exit(0 if doc['result'] == 'PASS' else 1)


if __name__ == '__main__':
    main()

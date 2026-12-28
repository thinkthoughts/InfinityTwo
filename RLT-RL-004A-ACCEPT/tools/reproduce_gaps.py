"""Reproduces gaps G-1 to G-3 on the frozen candidate's own tools (RLT-RL-004A/tools at 6bb6878), unchanged.
usage: python3 -I -B reproduce_gaps.py REPO_ROOT OUT.json

Every fixture derives from genuine files: the developer evidence (written by run.py, agree.py, controls.py) or the
dry-run replay (written by accept.sh). A changed runs file is re-read by the real agree.py, so agreement fixtures keep
the genuine schema. Nothing is measured."""
import copy, gzip, json, os, shutil, subprocess, sys, tempfile

PY = [sys.executable, '-I', '-B']


def sh(args):
    p = subprocess.run(PY + args, capture_output=True, text=True)
    return p.returncode, p.stdout


def tsv(path):
    return dict(l.split('\t', 1) for l in open(path).read().splitlines())


def main():
    root, outp = sys.argv[1], sys.argv[2]
    C = os.path.join(root, 'RLT-RL-004A'); T = os.path.join(C, 'tools'); P = os.path.join(C, 'plan')
    tmp = tempfile.mkdtemp(prefix='rlt004a-gaps-')
    dev = [json.loads(l) for l in gzip.open(os.path.join(C, 'evidence/dev/runs.jsonl.gz'), 'rt')]
    def write(lines, path):
        with open(path, 'w') as f:
            for r in lines: f.write(json.dumps(r, sort_keys=True) + '\n')
    devf = os.path.join(tmp, 'dev.jsonl'); write(dev, devf)
    base_cmp = os.path.join(tmp, 'cmp.dev.json'); sh([os.path.join(T, 'compare.py'), os.path.join(P, 'roster.json'), devf, devf, base_cmp])
    res = {}

    def receipt_on(runs, label, tamper_agreement=None, controls=None):
        d = os.path.join(tmp, label); os.makedirs(d)
        write(runs, os.path.join(d, 'runs.jsonl'))
        sh([os.path.join(T, 'agree.py'), P, d])
        if tamper_agreement:
            a = json.load(open(os.path.join(d, 'agreement.json'))); tamper_agreement(a)
            json.dump(a, open(os.path.join(d, 'agreement.json'), 'w'))
        ct = controls if controls is not None else json.load(open(os.path.join(C, 'evidence/dev/controls.json')))
        json.dump(ct, open(os.path.join(d, 'controls.json'), 'w'))
        shutil.copy(os.path.join(C, 'evidence/dev/hypotheses.json'), os.path.join(d, 'hypotheses.json'))
        sh([os.path.join(T, 'receipt.py'), d, base_cmp, os.path.join(C, 'evidence/dev/hypotheses.json')])
        a = json.load(open(os.path.join(d, 'agreement.json')))
        return {'receipt': tsv(os.path.join(d, 'receipt.tsv')), 'agreement_tally': a.get('tally')}

    def timeout(r):
        return {'cell': r['cell'], 'method': r['method'], 'mode': r['mode'], 'kind': r['kind'], 'status': 'TIMEOUT',
                'reason': 'cpu limit 120 s (signal 24)', 'runner_wall_s': 120.4}

    # ---- G-1: ANSWER_CORRECTNESS = CERTIFIED without complete certified coverage
    g = [timeout(r) if (r['cell'], r['method']) == ('A2:M64:k10000', 'O-3') else r for r in dev]
    res['G-1a oracle lost on one cell (AGREEMENT_ONLY)'] = receipt_on(g, 'g1a')
    g = [timeout(r) if r['cell'] == 'FX:X-4' else r for r in dev]
    res['G-1b every source of one cell incomplete (NO_OUTPUT)'] = receipt_on(g, 'g1b')
    res['G-1c one cell absent from agreement.json'] = receipt_on(dev, 'g1c', tamper_agreement=lambda a: a['cells'].pop('A1:k=3:M64'))

    # ---- G-2: execution errors absorbed into EXACT, MACHINE_DEPENDENT or DIFFERENT
    def compare(dev_lines, rep_lines, label):
        a, b = os.path.join(tmp, label + '.dev'), os.path.join(tmp, label + '.rep'); write(dev_lines, a); write(rep_lines, b)
        o = os.path.join(tmp, label + '.json'); rc, out = sh([os.path.join(T, 'compare.py'), os.path.join(P, 'roster.json'), a, b, o])
        d = json.load(open(o)); return {'REPRODUCTION': d['REPRODUCTION'], 'categories': d.get('categories')}
    err = lambda r: {'cell': r['cell'], 'method': r['method'], 'mode': r['mode'], 'kind': r['kind'], 'status': 'ERROR',
                     'reason': 'ZeroDivisionError: Fraction division by zero', 'runner_wall_s': 0.2}
    k_to = ('A1:k=2M:M256', 'CD-MD', 'model'); k_ok = ('FX:X-2', 'CD-B', 'model')
    key = lambda r: (r['cell'], r['method'], r['mode'])
    res['G-2a replay ERROR where developer TIMEOUT'] = compare(dev, [err(r) if key(r) == k_to else r for r in dev], 'g2a')
    both = [err(r) if key(r) == k_ok else r for r in dev]
    res['G-2b the same ERROR on both sides'] = compare(both, both, 'g2b')
    res['G-2c replay ERROR where developer OK'] = compare(dev, [err(r) if key(r) == k_ok else r for r in dev], 'g2c')
    stop = lambda r: {'cell': r['cell'], 'method': r['method'], 'mode': r['mode'], 'kind': r['kind'], 'status': 'STOPPED',
                      'reason': 'series stopped after A1:k=3:M32: TIMEOUT'}
    res['G-2d replay STOPPED with no stop before it in its series'] = compare(dev, [stop(r) if key(r) == ('A1:k=3:M64', 'RL', 'model') else r for r in dev], 'g2d')

    # ---- G-3: CONTROL_COMPLETENESS read from the controls file's own summary
    ct0 = json.load(open(os.path.join(C, 'evidence/dev/controls.json')))
    ct = copy.deepcopy(ct0); del ct['N-5']
    res['G-3a a registered control absent'] = receipt_on(dev, 'g3a', controls=ct)
    ct = copy.deepcopy(ct0); ct['N-4']['caught']['RND'] = False
    res['G-3b an outcome contradicting its own result label'] = receipt_on(dev, 'g3b', controls=ct)
    ct = copy.deepcopy(ct0); ct['P-5']['result'] = 'FAIL'; ct['summary'] = {'positive_not_passing': [], 'adversarial_not_as_predicted': []}
    res['G-3c a failing control with an empty summary'] = receipt_on(dev, 'g3c', controls=ct)

    json.dump(res, open(outp, 'w'), indent=1, sort_keys=True)
    for k, v in sorted(res.items()):
        print(k, '->', v.get('receipt', v))


if __name__ == '__main__':
    main()

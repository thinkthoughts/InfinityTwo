"""RLT-RL-004B receipt: the six sections of registration §13, each from its own evidence. usage:
python3 -I -B receipt4b.py WORKDIR [COMPARE.json]     writes WORKDIR/receipt.json and WORKDIR/receipt.tsv"""
import json, os, sys


def main():
    w = sys.argv[1]; cmpf = sys.argv[2] if len(sys.argv) > 2 else None
    ld = lambda n: json.load(open(os.path.join(w, n))) if os.path.exists(os.path.join(w, n)) else {}
    H, C, VF, X, TR = ld('hypotheses.json'), ld('controls.json'), ld('verify.json'), ld('exhaustive.json') or [], ld('transfer.json')
    cm = json.load(open(cmpf)) if cmpf and os.path.exists(cmpf) else None
    sl = {k: v for k, v in TR.items() if '/' in k}
    rows = []
    rows.append(('REPRODUCTION', 'strict comparison', 'NOT_RUN' if cm is None else ('PASS' if cm['strict'] else 'DIFFERENCES'),
                 '' if cm is None else 'runs same=%d mismatch=%d machine_dependent=%d' % (cm['runs']['same'], cm['runs']['mismatch'], cm['runs']['machine_dependent'])))
    rows.append(('ANSWER_CORRECTNESS', 'axis outputs against O-3', 'PASS' if VF.get('pass') else 'FAIL',
                 'agree=%s disagree=%s' % (VF.get('agreement', {}).get('agree'), len(VF.get('agreement', {}).get('disagree', [])))))
    rows.append(('ANSWER_CORRECTNESS', 'exhaustive decodings against O-3 (O-8)', 'PASS' if X and all(all(v == 0 for v in x['O8_mismatches'].values()) for x in X) else 'FAIL',
                 'cells=%d' % len(X)))
    rows.append(('ANSWER_CORRECTNESS', 'transfer readings against their independent oracles', 'PASS' if sl and all(v.get('disagree_count') == 0 for v in sl.values()) else 'FAIL',
                 ' '.join('%s:%s' % (k, v.get('disagree_count')) for k, v in sl.items())))
    rows.append(('SUFFICIENCY_AND_BOUNDS', 'completeness gate on every exhaustive cell', 'PASS' if X and all(x['complete'] for x in X) else 'INCOMPLETE',
                 'incomplete=%s' % [x['id'] for x in X if not x['complete']]))
    rows.append(('SUFFICIENCY_AND_BOUNDS', 'transfer slices complete', 'PASS' if sl and all(v.get('complete') for v in sl.values()) else 'INCOMPLETE', ''))
    rows.append(('CONTROL_COMPLETENESS', 'controls as predicted', 'ALL' if C.get('all_as_predicted') else 'FINDINGS',
                 'otherwise=%s' % C.get('otherwise_than_predicted')))
    for h in sorted(H, key=lambda s: (int(''.join(ch for ch in s[2:] if ch.isdigit())), s)):
        rows.append(('COST_FINDINGS' if h in {'H-%d' % i for i in range(12, 18)} | {'H-%d' % i for i in range(21, 26)} | {'H-28', 'H-30a', 'H-30b', 'H-30c', 'H-13′', 'H-15′', 'H-16′', 'H-25′', 'H-25″'} else 'HYPOTHESIS',
                     h, H[h]['verdict'], H[h].get('evidence_class') or ''))
    rows.append(('AUTHOR_SPECIFICATIONS', 'C-1 to C-7; 004A B-1 to B-10; 003A S-1 to S-8', 'NOT_REGISTERED', 'awaiting the author; no contact without the acceptor\'s authorization'))
    json.dump({'rows': rows}, open(os.path.join(w, 'receipt.json'), 'w'), indent=0, ensure_ascii=False)
    with open(os.path.join(w, 'receipt.tsv'), 'w') as f:
        for r in rows: f.write('\t'.join(str(x) for x in r) + '\n')
    for r in rows: print('\t'.join(str(x) for x in r))


if __name__ == '__main__':
    main()

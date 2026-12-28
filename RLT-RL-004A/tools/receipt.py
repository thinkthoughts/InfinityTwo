"""Acceptance receipt with separate sections (lesson L-1). No single line stands for all of them.
usage: python3 -I -B receipt.py OUTDIR COMPARE.json DEV_HYPOTHESES.json  (writes OUTDIR/receipt.json and receipt.tsv)"""
import json, os, sys


def main():
    out, cmpf, devh = sys.argv[1], sys.argv[2], sys.argv[3]
    ag = json.load(open(os.path.join(out, 'agreement.json')))
    ct = json.load(open(os.path.join(out, 'controls.json')))
    hy = json.load(open(os.path.join(out, 'hypotheses.json')))['hypotheses']
    dh = json.load(open(devh))['hypotheses']
    cp = json.load(open(cmpf))
    t = ag.get('tally', {})
    sec = {}
    sec['REPRODUCTION'] = {'status': cp.get('REPRODUCTION', 'NOT_RUN'), 'categories': cp.get('categories'), 'measured_band': cp.get('measured_band')}
    sec['ANSWER_CORRECTNESS'] = {'status': 'FAILURES' if t.get('DISAGREE') else ('CERTIFIED' if ag.get('stage') == 'COMPLETE' else 'NOT_RUN'),
                                 'certified': t.get('CERTIFIED', 0), 'agreement_only': t.get('AGREEMENT_ONLY', 0),
                                 'single': t.get('SINGLE', 0), 'disagree': t.get('DISAGREE', 0), 'no_output': t.get('NO_OUTPUT', 0)}
    s = ct.get('summary', {})
    sec['CONTROL_COMPLETENESS'] = {'status': 'COMPLETE' if not s.get('positive_not_passing') and not s.get('adversarial_not_as_predicted') else 'FINDINGS',
                                   'positive_not_passing': s.get('positive_not_passing'), 'adversarial_not_as_predicted': s.get('adversarial_not_as_predicted')}
    same = {h: (hy.get(h, {}).get('verdict'), dh.get(h, {}).get('verdict')) for h in sorted(set(hy) | set(dh))}
    sec['COST_FINDINGS'] = {'status': 'SAME_VERDICTS' if all(a == b for a, b in same.values()) else 'VERDICTS_DIFFER',
                            'verdicts_replay_dev': same}
    sec['AUTHOR_SPECIFICATIONS'] = {'status': 'OPEN', 'items': ['B-%d' % i for i in range(1, 11)] + ['S-%d' % i for i in range(1, 9)] + ['D-1', 'D-2', 'D-4']}
    json.dump(sec, open(os.path.join(out, 'receipt.json'), 'w'), indent=1, sort_keys=True)
    with open(os.path.join(out, 'receipt.tsv'), 'w') as f:
        for k in ('REPRODUCTION', 'ANSWER_CORRECTNESS', 'CONTROL_COMPLETENESS', 'COST_FINDINGS', 'AUTHOR_SPECIFICATIONS'):
            f.write('%s\t%s\n' % (k, sec[k]['status']))
    print(open(os.path.join(out, 'receipt.tsv')).read(), end='')


if __name__ == '__main__':
    main()

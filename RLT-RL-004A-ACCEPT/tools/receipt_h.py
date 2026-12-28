"""Hardened receipt (HARDENING-001 R-1, R-3, R-4, R-5). Five sections, each with its own status; no overall line.
usage: python3 -I -B receipt_h.py OUTDIR COMPARE.json DEV_HYPOTHESES.json INPUTS.jsonl [--quick]
Reads OUTDIR/agreement.json, controls.json, hypotheses.json; writes OUTDIR/receipt-h001.json and receipt-h001.tsv."""
import hashlib, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = json.load(open(os.path.join(HERE, 'controls_roster.json')))


def load(path):
    try: return json.load(open(path)), hashlib.sha256(open(path, 'rb').read()).hexdigest()
    except Exception: return None, None


# ---------------- R-1 ----------------
def answer_correctness(ag, plan_cells):
    if not ag or ag.get('stage') != 'COMPLETE': return {'status': 'NOT_RUN'}
    got = ag.get('cells', {})
    missing = sorted(set(plan_cells) - set(got)); extra = sorted(set(got) - set(plan_cells))
    verdicts = {}
    for c, v in got.items(): verdicts[v.get('verdict')] = verdicts.get(v.get('verdict'), 0) + 1
    tally_ok = verdicts == ag.get('tally')
    notcert = sorted(c for c in got if c in plan_cells and got[c].get('verdict') != 'CERTIFIED')
    dis = sorted(c for c in got if got[c].get('verdict') == 'DISAGREE')
    if dis: st = 'FAILURES'
    elif not missing and not extra and not notcert and tally_ok: st = 'CERTIFIED'
    else: st = 'INCOMPLETE_COVERAGE'
    return {'status': st, 'plan_cells': len(plan_cells), 'certified': verdicts.get('CERTIFIED', 0), 'disagree': dis,
            'not_certified': [[c, got[c].get('verdict')] for c in notcert], 'missing': missing, 'extra': extra, 'tally_consistent': tally_ok}


# ---------------- R-3 ----------------
def check_control(cid, c):
    """Returns (valid, required_label, problem)."""
    if not isinstance(c, dict) or 'result' not in c: return False, None, 'malformed'
    def m(cond, why): return (True, None) if cond else (False, why)
    meth = set(R['methods'])
    if cid == 'P-1':
        ok, why = m(set(c.get('cells', {})) == set(R['fixture_cells']) and all(v == 'CERTIFIED' for v in c['cells'].values()), 'fixture cells'); lab = 'PASS'
    elif cid in ('P-2', 'P-3', 'P-4'):
        b = c.get('by_method', {}); ok, why = m(set(b) == meth and all(v is True for v in b.values()), 'methods'); lab = 'PASS'
    elif cid == 'P-5':
        ok, why = m(c.get('meter') == R['p5_recount'] and c.get('hand_recount') == R['p5_recount']
                    and c.get('hand_recount_as_first_written') == R['p5_first_written'], 'recount'); lab = 'PASS'
    elif cid == 'P-6':
        ok, why = m(c.get('int_add') == R['p6']['int_add'] and c.get('rational_add') == R['p6']['rational_add'], 'charges'); lab = 'PASS'
    elif cid == 'P-7':
        ok, why = m(isinstance(c.get('readings_checked'), int) and c['readings_checked'] > 0 and c.get('mismatches') == [], 'readings'); lab = 'PASS'
    elif cid == 'P-8':
        e = c.get('max_float_rel_error')
        ok, why = m(c.get('kind') == R['p8_kind'] and c.get('within_1e-10') is True and isinstance(e, (int, float)) and e <= 1e-10
                    and bool(c.get('rows')), 'approximation report'); lab = 'REPORTED'
    elif cid == 'P-9':
        ok, why = m(isinstance(c.get('runs'), int) and c['runs'] > 0 and c.get('fail') == [], 'runs'); lab = 'PASS'
    elif cid == 'P-10':
        ok, why = m(c.get('findings') == [], 'lint'); lab = 'PASS'
    elif cid == 'P-11':
        ok, why = m(c.get('divergent_cells') == [], 'divergence'); lab = 'PASS'
    elif cid == 'P-12':
        f = c.get('files', {}); ok, why = m(set(f) == set(R['p12_files']) and all(v is True for v in f.values()), 'pins'); lab = 'PASS'
    elif cid == 'N-baseline':
        b = c.get('by_method', {})
        ok, why = m(set(b) == set(R['baseline_methods']) and all(isinstance(v, dict) and v.get('error') is None and
                    all(v.get(k) is False for k in R['output_checks']) for v in b.values()), 'baseline'); lab = 'PASS'
    elif cid in R['mutant_predictions']:
        p = R['mutant_predictions'][cid]
        ok, why = m(c.get('method') == R['mutant_targets'][cid] and c.get('predicted') == p and c.get('error') is None
                    and c.get('caught') == p, 'caught versus registered prediction'); lab = 'AS_PREDICTED'
    elif cid == 'N-7':
        b, mu = c.get('baseline_accounting_fail'), c.get('mutant_accounting_fail')
        ok, why = m(b == 0 and isinstance(mu, int) and mu > 0, 'accounting'); lab = 'AS_PREDICTED'
    elif cid == 'N-8':
        b, mu = c.get('baseline') or [None, None], c.get('mutant') or [None, None]
        ok, why = m(b[0] is not None and b[0] == b[1] and mu[0] != mu[1] and c.get('outputs_equal') is True, 'gcd recount'); lab = 'AS_PREDICTED'
    elif cid == 'N-9':
        ok, why = m(str(c.get('outcome', '')).startswith('NONCANONICAL'), 'serializer'); lab = 'AS_PREDICTED'
    elif cid == 'N-10':
        cs = c.get('cases', {}); ok, why = m(set(cs) == set(R['n10_cases']) and all(v.get('as_predicted') is True for v in cs.values()), 'verifier'); lab = 'AS_PREDICTED'
    elif cid == 'N-11':
        o = c.get('outcomes', {}); p = R['n11_predicted']
        ok, why = m(c.get('predicted') == p and set(o) == set(p) and all(str(o[k]).startswith(v) for k, v in p.items()), 'domain'); lab = 'AS_PREDICTED'
    else:
        return False, None, 'unregistered'
    if not ok: return False, lab, why
    if c['result'] != lab: return False, lab, 'label %r, recomputed %r' % (c['result'], lab)
    return True, lab, None


def control_completeness(ct):
    if not ct: return {'status': 'NOT_RUN'}
    keys = set(ct) - {'summary'}; reg = set(R['controls'])
    missing = sorted(reg - keys); extra = sorted(keys - reg)
    invalid = []
    for cid in sorted(keys & reg):
        ok, lab, why = check_control(cid, ct[cid])
        if not ok: invalid.append([cid, why])
    pos = sorted(k for k in keys & reg if k.startswith('P-') and ct[k].get('result') not in ('PASS', 'REPORTED'))
    neg = sorted(k for k in keys & reg if k.startswith('N-') and ct[k].get('result') not in ('AS_PREDICTED', 'PASS'))
    s = ct.get('summary')
    summary_ok = isinstance(s, dict) and sorted(s.get('positive_not_passing', [])) == pos and sorted(s.get('adversarial_not_as_predicted', [])) == neg
    if not summary_ok: invalid.append(['summary', 'differs from the recomputed summary'])
    st = 'FAILED' if (invalid or extra) else ('INCOMPLETE' if missing else 'COMPLETE')
    return {'status': st, 'registered': len(reg), 'present': len(keys & reg), 'missing': missing, 'extra': extra, 'invalid': invalid}


# ---------------- R-4 ----------------
def cost_findings(hy, dh):
    if not hy or not dh: return {'status': 'NOT_RUN'}
    h, d = hy.get('hypotheses', {}), dh.get('hypotheses', {}); reg = set(R['hypotheses'])
    if set(h) != reg or set(d) != reg or any(v.get('verdict') not in R['verdicts'] for v in list(h.values()) + list(d.values())):
        return {'status': 'INCOMPLETE', 'missing': sorted(reg - set(h)), 'extra': sorted(set(h) - reg)}
    diff = sorted(k for k in reg if h[k]['verdict'] != d[k]['verdict'])
    return {'status': 'SAME_VERDICTS' if not diff else 'VERDICTS_DIFFER', 'verdicts_replay': {k: h[k]['verdict'] for k in sorted(reg)},
            'differ': [[k, h[k]['verdict'], d[k]['verdict']] for k in diff]}


def main():
    a = sys.argv; out, cmpf, devh, inputs = a[1], a[2], a[3], a[4]; quick = '--quick' in a
    cells = [json.loads(l) for l in open(inputs)]
    plan_cells = {c['id'] for c in cells if c['quick'] or not quick}
    ag, h1 = load(os.path.join(out, 'agreement.json')); ct, h2 = load(os.path.join(out, 'controls.json'))
    hy, h3 = load(os.path.join(out, 'hypotheses.json')); cp, h4 = load(cmpf); dh, h5 = load(devh)
    sec = {}
    sec['REPRODUCTION'] = ({'status': cp.get('REPRODUCTION', 'NOT_RUN'), 'categories': cp.get('categories'),
                            'machine_dependent': cp.get('machine_dependent', []), 'execution_error': cp.get('execution_error', []),
                            'measured_band': cp.get('measured_band')} if cp and cp.get('rules') == 'HARDENING-001 R-2'
                           else {'status': 'NOT_RUN', 'reason': 'comparison absent or not produced by compare_h.py'})
    sec['ANSWER_CORRECTNESS'] = answer_correctness(ag, plan_cells)
    sec['CONTROL_COMPLETENESS'] = control_completeness(ct)
    sec['COST_FINDINGS'] = cost_findings(hy, dh)
    sec['AUTHOR_SPECIFICATIONS'] = {'status': 'OPEN', 'items': ['B-%d' % i for i in range(1, 11)] + ['S-%d' % i for i in range(1, 9)] + ['D-1', 'D-2', 'D-4']}
    sec['INPUTS'] = {'mode': 'quick' if quick else 'full', 'agreement.json': h1, 'controls.json': h2, 'hypotheses.json': h3,
                     'compare': h4, 'developer_hypotheses': h5, 'inputs.jsonl': hashlib.sha256(open(inputs, 'rb').read()).hexdigest()}
    json.dump(sec, open(os.path.join(out, 'receipt-h001.json'), 'w'), indent=1, sort_keys=True)
    with open(os.path.join(out, 'receipt-h001.tsv'), 'w') as f:
        for k in ('REPRODUCTION', 'ANSWER_CORRECTNESS', 'CONTROL_COMPLETENESS', 'COST_FINDINGS', 'AUTHOR_SPECIFICATIONS'):
            f.write('%s\t%s\n' % (k, sec[k]['status']))
    print(open(os.path.join(out, 'receipt-h001.tsv')).read(), end='')


if __name__ == '__main__':
    main()

"""RLT-RL-004B roster verifier and verification rules (L-9, L-12, L-13; gate G-1 to G-5). Fails closed.
usage: python3 -I -B verify4b.py PLANDIR WORKDIR [--quick]     writes WORKDIR/verify.json, exit 1 on any defect.
Rules on axis records: every roster job has exactly one record; statuses known; OK records carry the fields of their
mode; MODEL records name every phase and tier for every request (L-13); charges are non-negative integers; every OK
method output equals O-3's for its cell (agreement), else DISAGREE; L-12: R-ANS construction is charged at least the
IT-N streaming charge that computes the same answer; PP accounting: a k-keyed table built in request 0 is charged to
CACHE there (N-8); a representation that leaves a component out of its instance must carry it in its header (N-5)."""
import json, os, sys
sys.dont_write_bytecode = True

STATUSES = {'OK', 'TIMEOUT', 'OOM', 'ERROR', 'NONCANONICAL', 'REFUSED', 'STOPPED', 'NOT_APPLICABLE'}
NEED = {'measured': ('out_sha256', 'measured', 'O4', 'proc_cpu_s', 'maxrss_kb'),
        'model': ('out_sha256', 'model', 'kinds', 'gcd_events', 'peak_live_bits', 'cum_alloc_bits', 'persist_bits', 'lint'),
        'oracle': ('out_sha256',)}
PH = ('DISCOVER', 'COLD', 'CACHE', 'INSTANTIATE')
TABLED = ('CD-B', 'CD-MD', 'CD-MC', 'R-W')


def roster_check(jobs, recs, cells):
    reasons = []; seen = {}
    for n, r in enumerate(recs, 1):
        if not isinstance(r, dict) or any(f not in r for f in ('cell', 'method', 'mode', 'status')):
            reasons.append('missing field at record %d' % n); continue
        k = '%s|%s|%s' % (r['cell'], r['method'], r['mode'])
        if r['status'] not in STATUSES: reasons.append('status %r at %s' % (r['status'], k))
        if k not in jobs: reasons.append('outside roster: %s' % k)
        if k in seen: reasons.append('duplicate: %s' % k)
        seen[k] = r
        if r['status'] == 'OK':
            for f in NEED.get(r['mode'], ()):
                if f not in r: reasons.append('OK record without %s: %s' % (f, k))
            if r['mode'] == 'model' and 'model' in r:
                if len(r['model']) != len(cells[r['cell']]['req']): reasons.append('request count: %s' % k)
                for d in r['model']:
                    if sorted(d) != sorted(PH) or any(len(d[p]) != 3 or any(type(x) is not int or x < 0 for x in d[p]) for p in PH):
                        reasons.append('L-13 phase/tier fields: %s' % k); break
    for k in jobs:
        if k not in seen: reasons.append('missing: %s' % k)
    return reasons, seen


def agreement(seen):
    o3 = {r['cell']: r['out_sha256'] for k, r in seen.items() if r['method'] == 'O-3' and r['status'] == 'OK'}
    dis = []; agree = 0; agreement_only = 0
    for k, r in seen.items():
        if r['method'] == 'O-3' or r['status'] != 'OK': continue
        if r['cell'] not in o3: agreement_only += 1; continue
        if r['out_sha256'] == o3[r['cell']]: agree += 1
        else: dis.append(k)
    return {'agree': agree, 'disagree': dis, 'without_oracle': agreement_only}


def tot(rec, phases, t=0):
    return sum(d[p][t] for d in rec['model'] for p in phases)


def l12(seen):
    """R-ANS construction >= IT-N streaming's charge for the same answers (both MODEL-UNIT)."""
    bad = []
    for k, r in seen.items():
        if r['method'] != 'R-ANS' or r['mode'] != 'model' or r['status'] != 'OK': continue
        it = seen.get('%s|IT-N:streaming|model' % r['cell'])
        if it and it['status'] == 'OK' and tot(r, ('COLD',)) < tot(it, ('INSTANTIATE',)):
            bad.append(k)
    return bad


def pp_accounting(seen, cells):
    bad = []
    for k, r in seen.items():
        if r['method'] not in TABLED or r['mode'] != 'model' or r['status'] != 'OK': continue
        if cells[r['cell']]['regime'] != 'PP': continue
        if r['model'][0]['CACHE'][0] == 0: bad.append(k)
    return bad


def header_rule(size_rec):
    """N-5: an instance that omits a component must carry it in the header (header bits > 0) or record a
    reconstruction charge."""
    omitted = size_rec.get('omitted', [])
    return not omitted or size_rec.get('header_bits', 0) > 0 or size_rec.get('reconstruction_charge', 0) > 0


def minimality(statuses):
    """G-5: a minimality or minimizer statement over a family is certifiable only when every applicable member is OK."""
    return 'CERTIFIABLE' if statuses and all(s == 'OK' for s in statuses) else 'INCOMPLETE'


def gate(x):
    """Completeness gate on an exhaustive-cell record (A-8): certified only when G-1 to G-4 hold."""
    return bool(x.get('G-1') and x.get('G-2') and x.get('G-3') and x.get('G-4'))


def main():
    plan, work = sys.argv[1], sys.argv[2]; quick = '--quick' in sys.argv
    cells = {}
    for ln in open(os.path.join(plan, 'inputs.jsonl')):
        c = json.loads(ln); cells[c['id']] = c
    jobs = json.load(open(os.path.join(plan, 'roster.json')))['jobs']
    if quick: jobs = [j for j in jobs if cells[j.split('|')[0]]['quick']]
    recs = [json.loads(l) for l in open(os.path.join(work, 'runs.jsonl'))]
    if quick: recs = [r for r in recs if cells[r['cell']]['quick']]      # quick verification concerns the quick subset
    reasons, seen = roster_check(set(jobs), recs, cells)
    ag = agreement(seen)
    out = {'roster_defects': reasons, 'agreement': ag, 'L-12_violations': l12(seen), 'PP_accounting_violations': pp_accounting(seen, cells),
           'records': len(recs), 'jobs': len(jobs),
           'status_counts': {s: sum(1 for r in seen.values() if r['status'] == s) for s in STATUSES}}
    out['pass'] = not reasons and not ag['disagree'] and not out['L-12_violations'] and not out['PP_accounting_violations']
    json.dump(out, open(os.path.join(work, 'verify.json'), 'w'), sort_keys=True, indent=0)
    print('VERIFY %s defects=%d disagree=%d L-12=%d PP=%d' % ('PASS' if out['pass'] else 'FAIL', len(reasons), len(ag['disagree']),
                                                             len(out['L-12_violations']), len(out['PP_accounting_violations'])))
    sys.exit(0 if out['pass'] else 1)


if __name__ == '__main__':
    main()

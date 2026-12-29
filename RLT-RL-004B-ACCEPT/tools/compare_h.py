"""RLT-RL-004B acceptance hardening 001, rules R-1 and R-2: the hardened comparator.
usage: python3 -I -B compare_h.py DEVDIR REPLAYDIR PLANDIR OUT.json [--quick]
DEVDIR is the sealed developer evidence (RLT-RL-004B/evidence/dev); in quick mode its quick/ subfolder supplies the
quick-mode exhaustive, graphs, ranks, hypotheses and controls files. PLANDIR is the candidate's plan.
Every roster key must occur exactly once on each side. Categories: EXACT, MACHINE_DEPENDENT, MISMATCH, MISSING,
DUPLICATE, EXTRA. Verdicts: EXACT_REPRODUCTION, REPRODUCED_WITH_MACHINE_DEPENDENT_OUTCOMES, NOT_REPRODUCED."""
import collections, json, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common_h as CH
import reevaluate_h as RE

MACHINE = {'wall_s', 'runner_wall_s', 'proc_cpu_s', 'maxrss_kb', 'measured', 'seconds', 'cpu_s', 'lean_version', 'constructed_with',
           'worktree_outside_004B', 'reason'}                    # the candidate comparator's list, unchanged
LIMIT = {'TIMEOUT', 'OOM'}
NEVER_MACHINE = {'ERROR', 'NONCANONICAL', 'REFUSED'}


def strip(o):
    if isinstance(o, dict): return {k: strip(v) for k, v in o.items() if k not in MACHINE}
    if isinstance(o, list): return [strip(x) for x in o]
    return o


def plan(pd, quick):
    cells = {}
    for ln in open(os.path.join(pd, 'inputs.jsonl')):
        c = json.loads(ln); cells[c['id']] = c
    jobs = json.load(open(os.path.join(pd, 'roster.json')))['jobs']
    if quick: jobs = [j for j in jobs if cells[j.split('|')[0]]['quick']]
    ex = json.load(open(os.path.join(pd, 'exhaustive.json')))
    if quick: ex = [x for x in ex if x['quick']]
    full = json.load(open(os.path.join(pd, 'roster.json')))['jobs']
    return cells, jobs, [x['id'] for x in ex], set(full)


def side(recs, roster):
    by = collections.defaultdict(list)
    for r in recs: by[CH.key(r)].append(r)
    return by


def stopped_justified(rec, by, cells):
    """STOPPED is machine-dependent only after a TIMEOUT or OOM earlier in the same series on the same side."""
    c = cells[rec['cell']]
    for k, rs in by.items():
        cid, m, mode = k.split('|')
        if m != rec['method'] or mode != rec['mode'] or cid not in cells: continue
        o = cells[cid]
        if o['series'] == c['series'] and (o['sorder'], o['order']) < (c['sorder'], c['order']) and any(r['status'] in LIMIT for r in rs):
            return True
    return False


def compare_runs(dev, rep, jobs, cells, full):
    """The developer evidence holds the full roster; in quick mode its records of non-quick roster keys are out of scope.
    A developer key outside the full roster, and a replay key outside the mode's roster, are EXTRA."""
    roster = set(jobs)
    dev = [r for r in dev if CH.key(r) in roster or CH.key(r) not in full]
    D, R = side(dev, roster), side(rep, roster)
    cat = {}; detail = collections.defaultdict(list)
    for k in sorted(roster | set(D) | set(R)):
        d, r = D.get(k, []), R.get(k, [])
        if k not in roster: c = 'EXTRA'
        elif len(d) > 1 or len(r) > 1: c = 'DUPLICATE'
        elif not d or not r: c = 'MISSING'
        else:
            a, b = d[0], r[0]
            if a['status'] == b['status']: c = 'EXACT' if strip(a) == strip(b) else 'MISMATCH'
            elif a['status'] in NEVER_MACHINE or b['status'] in NEVER_MACHINE: c = 'MISMATCH'
            elif a['status'] in LIMIT or b['status'] in LIMIT: c = 'MACHINE_DEPENDENT'
            elif (a['status'] == 'STOPPED' and stopped_justified(a, D, cells)) or (b['status'] == 'STOPPED' and stopped_justified(b, R, cells)): c = 'MACHINE_DEPENDENT'
            else: c = 'MISMATCH'
        cat[k] = c
        if c != 'EXACT':
            detail[c].append({'key': k, 'developer': [x['status'] for x in d], 'replay': [x['status'] for x in r]})
    counts = collections.Counter(cat.values())
    return {'counts': {c: counts.get(c, 0) for c in ('EXACT', 'MACHINE_DEPENDENT', 'MISMATCH', 'MISSING', 'DUPLICATE', 'EXTRA')},
            'roster_keys': len(roster), 'detail': {k: v[:50] for k, v in detail.items()}}


def keyed(lst, f):
    ids = [x[f] for x in lst]; dup = sorted(k for k, n in collections.Counter(ids).items() if n > 1)
    return {x[f]: x for x in lst}, dup


def compare_json(name, A, B, key=None, expected=None):
    A, B = strip(A), strip(B)
    if key:
        la, lb = (A if isinstance(A, list) else A.get('cells', [])), (B if isinstance(B, list) else B.get('cells', []))
        a, da = keyed(la, key); b, db = keyed(lb, key)
        res = {'duplicate_developer': da, 'duplicate_replay': db}
        if expected is not None:
            res['missing_developer'] = sorted(set(expected) - set(a)); res['missing_replay'] = sorted(set(expected) - set(b))
            res['extra_developer'] = sorted(set(a) - set(expected)); res['extra_replay'] = sorted(set(b) - set(expected))
        res['differing'] = sorted(k for k in set(a) & set(b) if a[k] != b[k])
        if not isinstance(A, list):
            ra = {k: v for k, v in A.items() if k != 'cells'}; rb = {k: v for k, v in B.items() if k != 'cells'}
            res['differing'] += sorted('top:' + k for k in set(ra) | set(rb) if ra.get(k) != rb.get(k))
        res['same'] = not any(v for k, v in res.items() if k != 'same')
        return res
    diffs = sorted((k for k in set(A) | set(B) if A.get(k) != B.get(k)), key=str) if isinstance(A, dict) and isinstance(B, dict) else ([] if A == B else ['whole'])
    return {'differing': diffs, 'same': not diffs}


def main():
    dev, rep, pd, out = sys.argv[1:5]; quick = '--quick' in sys.argv
    cells, jobs, exids, full = plan(pd, quick)
    dq = os.path.join(dev, 'quick') if quick else dev
    res = {'mode': 'quick' if quick else 'full', 'runs': compare_runs(CH.read_runs(CH.find(dev, 'runs.jsonl')), CH.read_runs(CH.find(rep, 'runs.jsonl')), jobs, cells, full),
           'experiments': {}, 'derived': {}}
    t1 = sorted(c['id'] for c in cells.values() if c['task'] == 'T-1' and (c['quick'] or not quick))
    for name, src, key, exp in (('e0.json', dev, None, None), ('exhaustive.json', dq, 'id', exids), ('transfer.json', dev, None, None),
                                ('ranks.json', dq, None, None), ('graphs.json', dq, 'cell', t1), ('lean.json', dev, None, None)):
        a, b = CH.load_json(src, name), CH.load_json(rep, name)
        res['experiments'][name] = {'same': False, 'absent': [s for s, x in (('developer', a), ('replay', b)) if x is None]} if a is None or b is None else compare_json(name, a, b, key, exp)
    # derived: hardened hypotheses from each side's own records, and the controls
    qc = {c for c, v in cells.items() if v['quick']} if quick else None
    Ha = RE.hardened(CH.load_json(dq, 'hypotheses.json'), CH.load_json(dq, 'graphs.json'), CH.load_json(dev, 'tables.json'), qc)
    Hb = RE.hardened(CH.load_json(rep, 'hypotheses.json'), CH.load_json(rep, 'graphs.json'), CH.load_json(rep, 'tables.json', {}), qc)
    res['derived']['hypotheses (hardened)'] = compare_json('h', Ha, Hb)
    res['derived']['controls.json'] = compare_json('c', CH.load_json(dq, 'controls.json')['controls'], CH.load_json(rep, 'controls.json')['controls'])
    n = res['runs']['counts']
    exp_same = all(v.get('same') for v in res['experiments'].values())
    der_same = all(v.get('same') for v in res['derived'].values())
    bad = n['MISMATCH'] or n['MISSING'] or n['DUPLICATE'] or n['EXTRA']
    if not bad and not n['MACHINE_DEPENDENT'] and exp_same and der_same: v = 'EXACT_REPRODUCTION'
    elif not bad and n['MACHINE_DEPENDENT'] and exp_same: v = 'REPRODUCED_WITH_MACHINE_DEPENDENT_OUTCOMES'
    else: v = 'NOT_REPRODUCED'
    res['verdict'] = v
    res['review'] = {k: res['derived'][k]['differing'] for k in res['derived'] if not res['derived'][k]['same']}
    json.dump(res, open(out, 'w'), sort_keys=True, indent=0, ensure_ascii=False)
    print('COMPARE_H %s %s keys=%d %s; experiments %s; derived %s' % (res['mode'], v, res['runs']['roster_keys'], ' '.join('%s=%d' % kv for kv in n.items()),
          'SAME' if exp_same else [k for k, x in res['experiments'].items() if not x.get('same')], 'SAME' if der_same else list(res['review'])))


if __name__ == '__main__':
    main()

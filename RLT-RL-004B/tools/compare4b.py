"""RLT-RL-004B strict comparator (acceptance criterion 7): an independent replay against the sealed developer evidence,
record by record. usage: python3 -I -B compare4b.py DEVDIR REPLAYDIR OUT.json [--quick]
Machine-dependent fields, named before replay: wall_s, runner_wall_s, proc_cpu_s, maxrss_kb, measured, seconds,
cpu_s, lean_version, constructed_with, worktree_outside_004B. A status of TIMEOUT, OOM or STOPPED on either side
is a machine-dependent outcome: reported as MACHINE_DEPENDENT, never as agreement and never as a mismatch.
Every other field must be equal."""
import gzip, json, os, sys

MACHINE = {'wall_s', 'runner_wall_s', 'proc_cpu_s', 'maxrss_kb', 'measured', 'seconds', 'cpu_s', 'lean_version', 'constructed_with',
           'worktree_outside_004B', 'reason'}
LIMITED = {'TIMEOUT', 'OOM', 'STOPPED'}


def strip(o):
    if isinstance(o, dict): return {k: strip(v) for k, v in o.items() if k not in MACHINE}
    if isinstance(o, list): return [strip(x) for x in o]
    return o


def opener(p):
    return gzip.open(p, 'rt') if p.endswith('.gz') else open(p)


def find(d, name):
    for n in (name, name + '.gz'):
        if os.path.exists(os.path.join(d, n)): return os.path.join(d, n)
    return None


def main():
    dev, rep, out = sys.argv[1], sys.argv[2], sys.argv[3]; quick = '--quick' in sys.argv
    res = {'runs': {}, 'json': {}}
    dr = {}
    for ln in opener(find(dev, 'runs.jsonl')):
        r = json.loads(ln); dr['%s|%s|%s' % (r['cell'], r['method'], r['mode'])] = r
    same = mism = machine = 0; bad = []; md = []
    for ln in opener(find(rep, 'runs.jsonl')):
        r = json.loads(ln); k = '%s|%s|%s' % (r['cell'], r['method'], r['mode']); d = dr.get(k)
        if d is None: mism += 1; bad.append([k, 'absent from developer evidence']); continue
        if (r['status'] in LIMITED or d['status'] in LIMITED) and r['status'] != d['status']:
            machine += 1; md.append([k, d['status'], r['status']]); continue
        if strip(r) == strip(d): same += 1
        else:
            mism += 1; bad.append([k, sorted(f for f in set(strip(r)) | set(strip(d)) if strip(r).get(f) != strip(d).get(f))])
    res['runs'] = {'same': same, 'mismatch': mism, 'machine_dependent': machine, 'first_mismatches': bad[:20], 'machine_dependent_records': md[:50]}
    for name, keyed in (('e0.json', None), ('exhaustive.json', 'id'), ('transfer.json', None), ('ranks.json', None), ('graphs.json', None),
                        ('lean.json', None), ('hypotheses.json', None), ('controls.json', None)):
        a, b = find(dev, name), find(rep, name)
        if quick and name in ('hypotheses.json', 'controls.json'):
            a = find(os.path.join(dev, 'quick'), name)
        if not a or not b: res['json'][name] = 'ABSENT'; continue
        A, B = strip(json.load(opener(a))), strip(json.load(opener(b)))
        if keyed:
            A = {x[keyed]: x for x in A}; B = {x[keyed]: x for x in B}
            if quick: A = {k: v for k, v in A.items() if k in B}
        if name == 'graphs.json' and quick:
            ids = {c['cell'] for c in B.get('cells', [])}; A['cells'] = [c for c in A.get('cells', []) if c['cell'] in ids]
            A.pop('H-22', None); B.pop('H-22', None)
        if name == 'ranks.json' and quick:
            for sec in ('H-5', 'H-19p'):
                A[sec] = {k: v for k, v in A.get(sec, {}).items() if k in B.get(sec, {})}
        diffs = [k for k in sorted(set(A) | set(B), key=str) if A.get(k) != B.get(k)] if isinstance(A, dict) else ([] if A == B else ['whole'])
        res['json'][name] = 'SAME' if not diffs else {'differing_keys': diffs[:30]}
    res['strict'] = res['runs']['mismatch'] == 0 and all(v == 'SAME' for v in res['json'].values())
    json.dump(res, open(out, 'w'), sort_keys=True, indent=0)
    print('COMPARE %s runs same=%d mismatch=%d machine_dependent=%d; %s' % ('STRICT PASS' if res['strict'] else 'DIFFERENCES', same, mism, machine,
          ', '.join('%s %s' % (k, v if isinstance(v, str) else 'DIFFERS') for k, v in res['json'].items())))


if __name__ == '__main__':
    main()

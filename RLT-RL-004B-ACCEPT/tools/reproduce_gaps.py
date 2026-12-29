"""RLT-RL-004B acceptance hardening 001: reproduce W-1 to W-5 on the candidate's own, unchanged tools.
usage: python3 -I -B reproduce_gaps.py REPOROOT OUT.json
Runs RLT-RL-004B/tools/compare4b.py and receipt4b.py (byte-verified against the candidate seal) on doctored copies of the
sealed developer evidence and of the dry-run fixture, in temporary directories. Nothing in the repository is written."""
import copy, gzip, hashlib, json, os, shutil, subprocess, sys, tempfile
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common_h as CH


def run_compare(root, dev, rep, quick):
    out = os.path.join(tempfile.mkdtemp(prefix='h001-c-'), 'c.json')
    p = subprocess.run([sys.executable, '-I', '-B', CH.candidate_tool(root, 'compare4b.py'), dev, rep, out] + (['--quick'] if quick else []),
                       capture_output=True, text=True)
    r = json.load(open(out))
    return {'stdout': p.stdout.strip(), 'strict': r['strict'], 'runs': {k: r['runs'][k] for k in ('same', 'mismatch', 'machine_dependent')}}


def run_receipt(root, work):
    p = subprocess.run([sys.executable, '-I', '-B', CH.candidate_tool(root, 'receipt4b.py'), work], capture_output=True, text=True)
    rows = [l.split('\t') for l in open(os.path.join(work, 'receipt.tsv')).read().splitlines()]
    return {'exit': p.returncode, 'rows': rows}


def row(rows, sec, item):
    return next((r for r in rows if r[0] == sec and r[1] == item), None)


def main():
    root, outp = sys.argv[1], sys.argv[2]
    CH.verify_candidate(root)
    dev = os.path.join(root, 'RLT-RL-004B', 'evidence', 'dev'); fx = os.path.join(root, 'RLT-RL-004B-ACCEPT', 'fixtures', 'dryrun-quick')
    res = {'candidate': CH.CANDIDATE, 'cases': {}}
    base = run_compare(root, dev, fx, True); res['baseline'] = base
    rep = CH.read_runs(os.path.join(fx, 'runs.jsonl.gz'))
    def with_runs(src, recs):
        d = CH.copy_dir(src); CH.write_runs(os.path.join(d, 'runs.jsonl.gz'), recs); return d
    ok = [i for i, r in enumerate(rep) if r['status'] == 'OK' and r['mode'] == 'model']
    # W-1
    res['cases']['W-1a'] = run_compare(root, dev, with_runs(fx, rep[:ok[0]] + rep[ok[0] + 1:]), True)
    res['cases']['W-1b'] = run_compare(root, dev, with_runs(fx, rep + [rep[ok[0]]]), True)
    drec = CH.read_runs(os.path.join(dev, 'runs.jsonl.gz')); k0 = CH.key(rep[ok[0]])
    i0 = next(i for i, r in enumerate(drec) if CH.key(r) == k0)
    bogus = copy.deepcopy(drec[i0]); bogus['out_sha256'] = '0' * 64
    shadow_first = with_runs(dev, drec[:i0] + [bogus] + drec[i0:])          # bogus copy first, real copy last
    res['cases']['W-1c'] = run_compare(root, shadow_first, fx, True)
    res['cases']['W-1c']['note'] = 'the developer side holds the key twice, a wrong copy first and the sealed copy last'
    # W-2
    r2 = copy.deepcopy(rep); r2[ok[0]] = dict(r2[ok[0]], status='TIMEOUT'); [r2[ok[0]].pop(f, None) for f in ('out_sha256', 'model')]
    res['cases']['W-2a'] = run_compare(root, dev, with_runs(fx, r2), True)
    tdev = next((r for r in drec if r['status'] == 'TIMEOUT'), None)
    if tdev:
        frep = CH.copy_dir(fx); recs = rep + [dict(tdev, status='ERROR', reason='doctored')]
        CH.write_runs(os.path.join(frep, 'runs.jsonl.gz'), recs)
        res['cases']['W-2b'] = run_compare(root, dev, frep, True)
        res['cases']['W-2b']['note'] = 'the developer TIMEOUT key %s added to the quick replay as ERROR' % CH.key(tdev)
    r3 = copy.deepcopy(rep); r3[ok[1]] = dict(r3[ok[1]], status='STOPPED', reason='doctored')
    res['cases']['W-2c'] = run_compare(root, dev, with_runs(fx, r3), True)
    # W-3: the candidate receipt on doctored copies of the fixture
    def doctored(fn, edit):
        d = CH.copy_dir(fx); p = os.path.join(d, fn); o = json.load(open(p)); o = edit(o) or o; json.dump(o, open(p, 'w')); return d
    rc = {}
    d = doctored('hypotheses.json', lambda h: h.pop('H-12') and None); r = run_receipt(root, d)
    rc['W-3a'] = {'exit': r['exit'], 'H-12_row': row(r['rows'], 'COST_FINDINGS', 'H-12'), 'rows': len(r['rows'])}
    d = doctored('controls.json', lambda c: c['controls'].pop('N-12') and None); r = run_receipt(root, d)
    rc['W-3b'] = {'exit': r['exit'], 'controls_row': row(r['rows'], 'CONTROL_COMPLETENESS', 'controls as predicted')}
    def flip(c):
        c['controls']['P-5']['as_predicted'] = False; c['controls']['N-12']['as_predicted'] = False; c['all_as_predicted'] = True; c['otherwise_than_predicted'] = []
    d = doctored('controls.json', flip); r = run_receipt(root, d)
    rc['W-3c'] = {'exit': r['exit'], 'controls_row': row(r['rows'], 'CONTROL_COMPLETENESS', 'controls as predicted')}
    d = doctored('exhaustive.json', lambda x: x.pop(0) and None); r = run_receipt(root, d)
    rc['W-3d'] = {'exit': r['exit'], 'gate_row': row(r['rows'], 'SUFFICIENCY_AND_BOUNDS', 'completeness gate on every exhaustive cell')}
    d = doctored('transfer.json', lambda t: t.pop('D-WAVE/S1') and None); r = run_receipt(root, d)
    rc['W-3e'] = {'exit': r['exit'], 'transfer_row': row(r['rows'], 'SUFFICIENCY_AND_BOUNDS', 'transfer slices complete')}
    def word(h): h['H-12']['verdict'] = 'PROBABLY'
    d = doctored('hypotheses.json', word); r = run_receipt(root, d)
    rc['W-3f'] = {'exit': r['exit'], 'H-12_row': row(r['rows'], 'COST_FINDINGS', 'H-12')}
    res['cases'].update(rc)
    # W-4, W-5 on the sealed hypotheses and tables
    H = json.load(open(os.path.join(dev, 'hypotheses.json'))); T = json.load(gzip.open(os.path.join(dev, 'tables.json.gz'), 'rt'))
    eq = [x for x in T['amortization'] if x['constant_increments'] and x['located']['R_eq'] and x['a'] == 'R-INT' and x['b'] == 'R-RED']
    res['cases']['W-4'] = {'H-25': H['H-25']['verdict'], 'H-25′': H['H-25′']['verdict'], 'H-25″': H['H-25″']['verdict'],
                           'observed_equality_pairs': [[x['cell'], x['a'], x['b'], x['located']['R_eq'], x['located']['R_lt']] for x in eq]}
    res['cases']['W-5'] = {'H-20_entries': [k for k in H if k.startswith('H-20')], 'verdict': H['H-20']['verdict'], 'note': H['H-20'].get('note')}
    json.dump(res, open(outp, 'w'), sort_keys=True, indent=1, ensure_ascii=False)
    for k, v in sorted(res['cases'].items()): print(k, json.dumps(v, ensure_ascii=False)[:220])


if __name__ == '__main__':
    main()

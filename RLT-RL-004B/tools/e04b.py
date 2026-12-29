"""RLT-RL-004B E-0: baseline reproduction (H-17, P-2) and the 004B harness against 004A's RL (P-3).
usage: python3 -I -B e04b.py WORKDIR
1. Runs 004A's own runner, byte-verified, in quick mode on 004A's sealed plan, writing only into WORKDIR/e0/a4.
2. Compares its 972 MODEL records of the frozen reproduction set with plan/baseline_roster.json exactly.
3. Runs the 004B child on the same 108 cells, method RL, MODEL mode, and compares its outputs with the sealed ones."""
import json, os, subprocess, sys
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__)); B4 = os.path.dirname(HERE); ROOT = os.path.dirname(B4)
sys.path.insert(0, HERE)
import load4b as L

FIELDS = ('status', 'model', 'out_sha256', 'persist_bits', 'peak_live_bits', 'cum_alloc_bits')


def main():
    work = sys.argv[1]; e0 = os.path.join(work, 'e0'); os.makedirs(e0, exist_ok=True)
    for f in ('tools/run.py', 'tools/child.py', 'tools/load.py', 'tools/meter.py', 'tools/methods.py', 'tools/fixtures.py', 'tools/o3.c', 'plan/inputs.jsonl', 'plan/roster.json'):
        L.a4_path(f)
    a4 = os.path.join(e0, 'a4')
    subprocess.run([sys.executable, '-I', '-B', os.path.join(ROOT, 'RLT-RL-004A', 'tools', 'run.py'), os.path.join(ROOT, 'RLT-RL-004A', 'plan'), a4, '--quick'],
                   check=True, stderr=open(os.path.join(e0, 'a4.log'), 'w'))
    got = {}
    for ln in open(os.path.join(a4, 'runs.jsonl')):
        r = json.loads(ln); got['%s|%s|%s' % (r['cell'], r['method'], r['mode'])] = r
    exp = json.load(open(os.path.join(B4, 'plan', 'baseline_roster.json')))['b17_reproduction']
    diffs = []
    for e in exp['records']:
        g = got.get(e['job'])
        if g is None: diffs.append([e['job'], 'missing']); continue
        for f in FIELDS:
            if f in e and g.get(f) != e[f]: diffs.append([e['job'], f])
    # P-3: the 004B harness, RL, MODEL, on the same cells
    cells = [json.loads(l) for l in open(os.path.join(ROOT, 'RLT-RL-004A', 'plan', 'inputs.jsonl'))]
    cells = [c for c in cells if c['quick']]
    p = os.path.join(e0, 'plan4b'); os.makedirs(p, exist_ok=True)
    with open(os.path.join(p, 'inputs.jsonl'), 'w') as f:
        for i, c in enumerate(cells):
            c = dict(c); c.update(sites=None, series=c['id'], sorder=0, order=i, quick=True, task='T-1', regime='S')
            f.write(json.dumps(c, sort_keys=True) + '\n')
    json.dump({'jobs': ['%s|RL|model' % c['id'] for c in cells]}, open(os.path.join(p, 'roster.json'), 'w'))
    out4b = os.path.join(e0, 'b4')
    subprocess.run([sys.executable, '-I', '-B', os.path.join(HERE, 'run4b.py'), p, out4b], check=True, stderr=open(os.path.join(e0, 'b4.log'), 'w'))
    sealed = {e['job'].split('|')[0]: e['out_sha256'] for e in exp['records'] if e['job'].split('|')[1] == 'RL'}
    p3 = []
    for ln in open(os.path.join(out4b, 'runs.jsonl')):
        r = json.loads(ln)
        if r['status'] != 'OK' or r['out_sha256'] != sealed[r['cell']]: p3.append(r['cell'])
    res = {'H-17': {'records': exp['record_count'], 'differences': diffs, 'pass': not diffs},
           'P-3': {'cells': len(cells), 'differences': p3, 'pass': not p3}}
    json.dump(res, open(os.path.join(work, 'e0.json'), 'w'), sort_keys=True, indent=0)
    print('E-0 H-17 %s (%d differences), P-3 %s' % ('PASS' if not diffs else 'FAIL', len(diffs), 'PASS' if not p3 else 'FAIL'))


if __name__ == '__main__':
    main()

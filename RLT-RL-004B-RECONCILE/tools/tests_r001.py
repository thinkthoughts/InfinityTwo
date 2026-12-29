"""RLT-RL-004B reconciliation 001: adversarial controls RC-1 to RC-16, RC-P1 and RC-P2 (ADDENDUM-001.md §5).
usage: python3 -I -B tests_r001.py REPO OUT.json
REPO is a clone at the reconciliation commit. Every doctored repository is a temporary clone with one extra commit;
every doctored archive is a re-packed copy of the SIMULATED archive. Nothing in REPO is written."""
import hashlib, json, os, shutil, subprocess, sys, tarfile, tempfile
sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
PY = [sys.executable, '-I', '-B']


def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def reconcile(repo, arch, h, commits=None):
    o = tempfile.mkdtemp(prefix='r001-o-')
    subprocess.run(PY + [os.path.join(HERE, 'reconcile_r001.py'), repo, arch, h, o] + (commits or []), check=True, capture_output=True)
    return json.load(open(os.path.join(o, 'reconciliation.json')))


def clone(repo):
    d = os.path.join(tempfile.mkdtemp(prefix='r001-c-'), 'r'); subprocess.run(['git', 'clone', '-q', repo, d], check=True)
    subprocess.run(['git', '-C', d, 'checkout', '-q', subprocess.run(['git', '-C', repo, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()], check=True)
    return d


def commit_change(repo, edit):
    d = clone(repo); edit(d)
    subprocess.run(['git', '-C', d, 'add', '-A'], check=True)
    subprocess.run(['git', '-C', d, '-c', 'user.name=t', '-c', 'user.email=t@t', 'commit', '-q', '-m', 'doctored'], check=True)
    return d


def repack(src, edit, extra=None):
    t = tempfile.mkdtemp(prefix='r001-a-'); x = os.path.join(t, 'x'); os.makedirs(x)
    with tarfile.open(src) as z: z.extractall(x, filter='data') if hasattr(tarfile, 'data_filter') else z.extractall(x)
    edit(x)
    out = os.path.join(t, 'a.tar.gz')
    with tarfile.open(out, 'w:gz') as z:
        for root, _, files in os.walk(x):
            for f in sorted(files):
                p = os.path.join(root, f); z.add(p, arcname=os.path.relpath(p, x))
        if extra: extra(z, t)
    return out


def jedit(x, rel, fn):
    p = os.path.join(x, rel); o = json.load(open(p)); fn(o); json.dump(o, open(p, 'w'))


def main():
    repo, outp = os.path.abspath(sys.argv[1]), sys.argv[2]
    sim = os.path.join(tempfile.mkdtemp(prefix='r001-s-'), 'sim.tar.gz')
    subprocess.run(PY + [os.path.join(HERE, 'simulate_archive.py'), repo, sim], check=True)
    hs = sha(sim); T = {}
    def put(i, pred, res, ok):
        T[i] = {'predicted': pred, 'observed': {'verdict': res['reconciliation_verdict'], 'failing': res['failing']}, 'as_predicted': bool(ok)}
    def fails(res, *ids):
        return res['reconciliation_verdict'] == 'NOT_RECONCILED' and all(any(f == i or f.startswith(i + '@') for f in res['failing']) for i in ids)
    # repository doctoring
    def w(path, text, mode='a'):
        def e(d):
            p = os.path.join(d, path); os.makedirs(os.path.dirname(p), exist_ok=True); open(p, mode).write(text)
        return e
    r = reconcile(commit_change(repo, w('Scripts/A_withdrawal.py', '\n# doctored\n')), sim, hs); put('RC-1', 'Q-5 fails', r, fails(r, 'Q-5'))
    r = reconcile(commit_change(repo, w('RLT-RL-004C/notes.md', 'unauthorized\n', 'w')), sim, hs); put('RC-2', 'Q-5 fails', r, fails(r, 'Q-5'))
    r = reconcile(commit_change(repo, w('RLT-RL-004B/RESULTS.md', ' ')), sim, hs); put('RC-3', 'Q-4 fails', r, fails(r, 'Q-4'))
    def e4(d):
        f = os.path.join(d, 'RLT-RL-004B-ACCEPT', 'RESULTS-H001.md'); open(f, 'a').write(' ')
        m = os.path.join(d, 'RLT-RL-004B-ACCEPT', 'SHA256SUMS'); lines = open(m).read().splitlines()
        lines = [('%s  ./RESULTS-H001.md' % sha(f)) if l.endswith('./RESULTS-H001.md') else l for l in lines]
        open(m, 'w').write('\n'.join(lines) + '\n')
    r = reconcile(commit_change(repo, e4), sim, hs); put('RC-4', 'Q-6 fails (pinned manifest hash)', r, fails(r, 'Q-6') and any('pinned' in p for k, v in r['checks'].items() if k.startswith('Q-6@') for p in v['problems']))
    r = reconcile(commit_change(repo, w('RLT-RL-004B-ACCEPT/extra.txt', 'unlisted\n', 'w')), sim, hs); put('RC-5', 'Q-6 fails', r, fails(r, 'Q-6'))
    def e6(d):
        m = os.path.join(d, 'RLT-RL-004A', 'SHA256SUMS'); s = open(m).read(); open(m, 'w').write(('0' * 64) + s[64:])
    r = reconcile(commit_change(repo, e6), sim, hs); put('RC-6', 'Q-5 fails', r, fails(r, 'Q-5'))
    def e7(d):
        m = os.path.join(d, 'RLT-RL-001A', 'baseline', 'SOURCE-SHA256SUMS'); s = open(m).read(); open(m, 'w').write(('f' * 64) + s[64:])
    r = reconcile(commit_change(repo, e7), sim, hs); put('RC-7', 'Q-5 fails', r, fails(r, 'Q-5'))
    # archive doctoring
    r = reconcile(repo, sim, '0' * 64); put('RC-8', 'Q-0 fails', r, fails(r, 'Q-0'))
    a = repack(sim, lambda x: open(os.path.join(x, 'accept-h.txt'), 'w').write('== clone 5909125c80a85c9c082522ce3399cabeed8158fb\n'))
    r = reconcile(repo, a, sha(a)); put('RC-9', 'Q-0 fails', r, fails(r, 'Q-0'))
    def e10(x):
        p = os.path.join(x, 'run', 'runs.jsonl'); L = open(p).read().splitlines(); i = next(i for i, l in enumerate(L) if '"out_sha256"' in l)
        o = json.loads(L[i]); o['out_sha256'] = '1' * 64; L[i] = json.dumps(o, sort_keys=True); open(p, 'w').write('\n'.join(L) + '\n')
    a = repack(sim, e10); r = reconcile(repo, a, sha(a)); put('RC-10', 'Q-1 and Q-2 fail', r, fails(r, 'Q-1', 'Q-2'))
    a = repack(sim, lambda x: jedit(x, 'run/compare_h.json', lambda o: o.update(verdict='EXACT_REPRODUCTION'))); r = reconcile(repo, a, sha(a)); put('RC-11', 'Q-1 fails', r, fails(r, 'Q-1'))
    a = repack(sim, lambda x: jedit(x, 'run/controls.json', lambda o: o['controls']['N-12'].update(as_predicted=False))); r = reconcile(repo, a, sha(a)); put('RC-12', 'Q-2 fails', r, fails(r, 'Q-2'))
    a = repack(sim, lambda x: jedit(x, 'run/hypotheses.json', lambda o: o['H-12'].update(verdict='REFUTED'))); r = reconcile(repo, a, sha(a)); put('RC-13', 'Q-2 fails', r, fails(r, 'Q-2'))
    def e14(o):
        m = sorted(o['controls']['P-1']['detail']['manifests'])[0]; o['controls']['P-1']['detail']['manifests'][m]['failing'] = ['./forged']
    a = repack(sim, lambda x: jedit(x, 'run/controls.json', e14)); r = reconcile(repo, a, sha(a)); put('RC-14', 'Q-3 fails', r, fails(r, 'Q-3'))
    def e15(o):
        p = o['controls']['P-1']; p['as_predicted'] = True; p['detail']['outside_004B_unchanged_since_base'] = True; p['detail']['pass'] = True
    a = repack(sim, lambda x: jedit(x, 'run/controls.json', e15)); r = reconcile(repo, a, sha(a))
    put('RC-15', 'Q-1 or Q-2 fails', r, r['reconciliation_verdict'] == 'NOT_RECONCILED' and ('Q-1' in r['failing'] or 'Q-2' in r['failing']))
    def ev(z, t):
        p = os.path.join(t, 'evil'); open(p, 'w').write('x'); z.add(p, arcname='../evil')
    a = repack(sim, lambda x: None, ev); r = reconcile(repo, a, sha(a)); put('RC-16', 'Q-0 fails (unsafe member)', r, fails(r, 'Q-0'))
    r1 = reconcile(repo, sim, hs); r2 = reconcile(repo, sim, hs)
    put('RC-P1', 'RECONCILED; preserved verdict NOT_REPRODUCED and the failed P-1 record reported', r1,
        r1['reconciliation_verdict'] == 'RECONCILED' and r1['preserved']['verdict'] == 'NOT_REPRODUCED' and r1['preserved']['P-1_record']['as_predicted'] is False)
    put('RC-P2', 'two runs give identical records', r2, json.dumps(r1, sort_keys=True) == json.dumps(r2, sort_keys=True))
    out = {'archive': 'SIMULATED', 'simulated_archive_sha256': hs, 'tests': T, 'all_as_predicted': all(v['as_predicted'] for v in T.values()),
           'otherwise': sorted(k for k, v in T.items() if not v['as_predicted'])}
    json.dump(out, open(outp, 'w'), sort_keys=True, indent=1)
    for k in sorted(T, key=lambda s: (s.startswith('RC-P'), int(''.join(c for c in s if c.isdigit())))):
        print('%-6s %s  %s' % (k, 'AS PREDICTED' if T[k]['as_predicted'] else 'OTHERWISE', json.dumps(T[k]['observed'])[:160]))


if __name__ == '__main__':
    main()

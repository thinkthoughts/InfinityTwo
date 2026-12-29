"""RLT-RL-004B acceptance reconciliation 001 (ADDENDUM-001.md §4): checks Q-0 to Q-7, read-only.
usage: python3 -I -B reconcile_r001.py REPO ARCHIVE ARCHIVE_SHA256 OUTDIR [COMMIT ...]
REPO is a clone; repository checks read git objects of each named commit (default: c9706bb and REPO's HEAD), never the
worktree. ARCHIVE is acceptance-h001.tar.gz from the VPS, opened in a temporary extraction. The hardened comparator is
run unchanged from the pinned hardening folder. Writes OUTDIR/reconciliation.json and OUTDIR/reconciliation.tsv."""
import hashlib, json, os, subprocess, sys, tarfile, tempfile
sys.dont_write_bytecode = True

BASE = '154b03662948aa7af94952a0f4930b409d94a7a8'
UPSTREAM = 'b79c4275c2fe1aa81ced189aba3a7786e02d363b'
CANDIDATE = '5909125c80a85c9c082522ce3399cabeed8158fb'
CANDIDATE_MANIFEST = '04e248ff5441b65d347b84a0a2d47ecb563bcfec37619031c90e70f364f7bdcb'
ACCEPT_COMMIT = 'c9706bb05ccf7c7a79deaa88c5f00225bd0ee5b9'
ACCEPT_MANIFEST = '191872fd2bb41613d5460128e29ea4a25adb6d2c4cbbe24fcc11a7223c052d96'
ALLOWED = ('RLT-RL-004B/', 'RLT-RL-004B-ACCEPT/', 'RLT-RL-004B-RECONCILE/')
ROOT_RELATIVE = {'RLT-RL-001BD-ACCEPTANCE/SHA256SUMS'}
KNOWN = {('RLT-RL-003A/SHA256SUMS', './tools/__pycache__/pvnp_prim.cpython-313.pyc')}   # Amendment 002 B-15
SOURCE_PIN = 'RLT-RL-001A/baseline/SOURCE-SHA256SUMS'
REQUIRED = ['accept-h.txt', 'run/stages.txt', 'run/runs.jsonl', 'run/compare_h.json', 'run/controls.json', 'run/hypotheses.json',
            'run/e0.json', 'run/exhaustive.json', 'run/transfer.json', 'run/ranks.json', 'run/graphs.json', 'run/lean.json']


def git(repo, *a, binary=False):
    p = subprocess.run(['git', '-C', repo] + list(a), capture_output=True)
    if p.returncode != 0: raise RuntimeError('git %s: %s' % (' '.join(a), p.stderr.decode()[:200]))
    return p.stdout if binary else p.stdout.decode()


_CAT = {}


def blob(repo, commit, path):
    """Object content by one persistent `git cat-file --batch` per repository; None when the path is absent."""
    if repo not in _CAT:
        _CAT[repo] = subprocess.Popen(['git', '-C', repo, 'cat-file', '--batch'], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
    p = _CAT[repo]
    p.stdin.write(('%s:%s\n' % (commit, path)).encode()); p.stdin.flush()
    head = p.stdout.readline().decode().split()
    if len(head) < 3 or head[1] == 'missing': return None
    data = p.stdout.read(int(head[2])); p.stdout.read(1)
    return data if head[1] == 'blob' else None


def blob_sha(repo, commit, path):
    b = blob(repo, commit, path)
    return hashlib.sha256(b).hexdigest() if b is not None else None


def tree(repo, commit, prefix=''):
    return [p for p in git(repo, 'ls-tree', '-r', '--name-only', commit, '--', prefix or '.').splitlines() if p]


def manifest_entries(repo, commit, path):
    raw = blob(repo, commit, path)
    if raw is None: raise RuntimeError('absent: ' + path)
    txt = raw.decode()
    out = []
    for ln in txt.splitlines():
        if not ln.strip(): continue
        h, p = ln.split(None, 1); out.append((h, p.strip()))
    return out, hashlib.sha256(txt.encode()).hexdigest()


def norm(p): return p[2:] if p.startswith('./') else p


def sealed_folder(repo, commit, folder, pinned_hash=None):
    """A folder sealed by its own SHA256SUMS (paths relative to the folder): pinned manifest hash, every entry verifies
    against the commit's blobs, and the folder holds exactly the listed files plus the manifest."""
    prob = []
    try: ents, mh = manifest_entries(repo, commit, folder + 'SHA256SUMS')
    except RuntimeError: return ['%s: no manifest at %s' % (folder, commit[:7])]
    if pinned_hash and mh != pinned_hash: prob.append('%s: manifest SHA-256 %s, pinned %s' % (folder, mh, pinned_hash))
    listed = set()
    for h, p in ents:
        fp = folder + norm(p); listed.add(fp)
        if blob_sha(repo, commit, fp) != h: prob.append('%s: entry fails: %s' % (folder, norm(p)))
    files = set(tree(repo, commit, folder)) - {folder + 'SHA256SUMS'}
    for f in sorted(files - listed): prob.append('%s: file outside its manifest: %s' % (folder, f[len(folder):]))
    for f in sorted(listed - files): prob.append('%s: listed file absent: %s' % (folder, f[len(folder):]))
    return prob


def q4(repo, commit):
    prob = []
    if git(repo, 'diff', '--name-only', CANDIDATE, commit, '--', 'RLT-RL-004B').strip(): prob.append('RLT-RL-004B/ differs from %s' % CANDIDATE[:7])
    prob += sealed_folder(repo, commit, 'RLT-RL-004B/', CANDIDATE_MANIFEST)
    return prob


def q5(repo, commit):
    prob = []
    changed = [p for p in git(repo, 'diff', '--name-only', BASE, commit).splitlines() if p]
    for p in changed:
        if not p.startswith(ALLOWED): prob.append('changed outside the allowed folders: ' + p)
    mans = [p for p in tree(repo, commit) if os.path.basename(p) == 'SHA256SUMS' and not p.startswith(ALLOWED)]
    if not mans: prob.append('no earlier manifest found')
    for m in mans:
        ents, _ = manifest_entries(repo, commit, m)
        base = '' if m in ROOT_RELATIVE else os.path.dirname(m) + '/'
        for h, p in ents:
            if (m, p) in KNOWN: continue
            if blob_sha(repo, commit, base + norm(p)) != h: prob.append('%s: entry fails: %s' % (m, p))
    ents, _ = manifest_entries(repo, commit, SOURCE_PIN)
    for h, p in ents:
        if blob_sha(repo, UPSTREAM, p) != h: prob.append('source pin fails against %s: %s' % (UPSTREAM[:7], p))
    return prob, len(mans)


def q6(repo, commit):
    prob = []
    if git(repo, 'diff', '--name-only', ACCEPT_COMMIT, commit, '--', 'RLT-RL-004B-ACCEPT').strip(): prob.append('RLT-RL-004B-ACCEPT/ differs from %s' % ACCEPT_COMMIT[:7])
    prob += sealed_folder(repo, commit, 'RLT-RL-004B-ACCEPT/', ACCEPT_MANIFEST)
    return prob


def q7(repo):
    outside = sorted(p for p in git(repo, 'diff', '--name-only', BASE, ACCEPT_COMMIT).splitlines() if p and not p.startswith('RLT-RL-004B/'))
    accept = sorted(tree(repo, ACCEPT_COMMIT, 'RLT-RL-004B-ACCEPT/'))
    return ([] if outside == accept else ['outside RLT-RL-004B/ since the base: %d paths; RLT-RL-004B-ACCEPT/ files: %d' % (len(outside), len(accept))]), len(outside)


def q0(archive, want, dest):
    prob = []
    h = hashlib.sha256(open(archive, 'rb').read()).hexdigest()
    if h != want: prob.append('archive SHA-256 %s, supplied %s' % (h, want)); return prob, h
    with tarfile.open(archive, 'r:gz') as t:
        for m in t.getmembers():
            n = m.name
            if n.startswith('/') or '..' in n.split('/') or m.issym() or m.islnk() or not (m.isfile() or m.isdir()):
                prob.append('unsafe archive member: ' + n)
        if prob: return prob, h
        t.extractall(dest, filter='data') if hasattr(tarfile, 'data_filter') else t.extractall(dest)
    for f in REQUIRED:
        if not os.path.isfile(os.path.join(dest, f)): prob.append('archive lacks ' + f)
    if not prob:
        first = open(os.path.join(dest, 'accept-h.txt')).read()
        if ('clone %s' % ACCEPT_COMMIT) not in first: prob.append('accept-h.txt names no clone of %s' % ACCEPT_COMMIT[:7])
    return prob, h


def main():
    repo, archive, want, out = sys.argv[1:5]; commits = sys.argv[5:] or [ACCEPT_COMMIT, git(repo, 'rev-parse', 'HEAD').strip()]
    os.makedirs(out, exist_ok=True)
    Q = {}
    def put(i, prob, **kw): Q[i] = dict(id=i, passed=not prob, problems=prob, **kw)
    for c in commits:
        put('Q-4@%s' % c[:7], q4(repo, c))
        p, n = q5(repo, c); put('Q-5@%s' % c[:7], p, earlier_manifests=n)
        put('Q-6@%s' % c[:7], q6(repo, c))
    head = git(repo, 'rev-parse', 'HEAD').strip()
    put('Q-W', [] if not git(repo, 'status', '--porcelain', '--ignored').strip() else ['the clone\'s worktree differs from HEAD'], note='the comparator reads the clone\'s worktree, so it must equal HEAD')
    put('Q-6r@%s' % head[:7], sealed_folder(repo, head, 'RLT-RL-004B-RECONCILE/'), note='the reconciliation folder\'s own seal')
    p, n = q7(repo); put('Q-7', p, paths_outside_candidate=n)
    tmp = tempfile.mkdtemp(prefix='r001-'); ex = os.path.join(tmp, 'x'); os.makedirs(ex)
    p, h = q0(archive, want, ex); put('Q-0', p, archive_sha256=h)
    preserved = None
    if Q['Q-0']['passed'] and Q['Q-W']['passed'] and not Q.get('Q-6@%s' % head[:7], {'problems': ['not checked']})['problems']:
        run = os.path.join(ex, 'run'); rec = os.path.join(tmp, 'compare_h.recomputed.json')
        tools = os.path.join(repo, 'RLT-RL-004B-ACCEPT', 'tools')
        r = subprocess.run([sys.executable, '-I', '-B', os.path.join(tools, 'compare_h.py'), os.path.join(repo, 'RLT-RL-004B', 'evidence', 'dev'), run,
                            os.path.join(repo, 'RLT-RL-004B', 'plan'), rec], capture_output=True, text=True)
        arch = json.load(open(os.path.join(run, 'compare_h.json')))
        preserved = {'verdict': arch.get('verdict'), 'compare_h_sha256': hashlib.sha256(open(os.path.join(run, 'compare_h.json'), 'rb').read()).hexdigest(),
                     'P-1_record': json.load(open(os.path.join(run, 'controls.json')))['controls'].get('P-1')}
        if r.returncode != 0: put('Q-1', ['compare_h.py exit %d: %s' % (r.returncode, r.stderr[-200:])])
        else:
            recm = json.load(open(rec))
            put('Q-1', [] if recm == arch else ['recomputed comparison differs from the archive\'s record in: %s' % sorted(k for k in set(recm) | set(arch) if recm.get(k) != arch.get(k))],
                recomputed_verdict=recm['verdict'], archive_verdict=arch.get('verdict'))
            n_ = recm['runs']['counts']; p2 = []
            if n_['EXACT'] != recm['runs']['roster_keys'] or any(n_[k] for k in ('MACHINE_DEPENDENT', 'MISMATCH', 'MISSING', 'DUPLICATE', 'EXTRA')): p2.append('runs not all EXACT: %s' % n_)
            if recm['runs']['roster_keys'] != 3654: p2.append('roster keys %d, full mode has 3654' % recm['runs']['roster_keys'])
            for k, v in recm['experiments'].items():
                if not v.get('same'): p2.append('experiment file differs: ' + k)
            if not recm['derived']['hypotheses (hardened)']['same']: p2.append('hardened hypotheses differ: %s' % recm['derived']['hypotheses (hardened)']['differing'][:5])
            if recm['derived']['controls.json']['differing'] != ['P-1']: p2.append('controls differ in %s, expected exactly [P-1]' % recm['derived']['controls.json']['differing'])
            put('Q-2', p2, counts=n_)
        e = (preserved or {}).get('P-1_record') or {}
        d = e.get('detail', {}); p3 = []
        if e.get('as_predicted') is not False: p3.append('the archive\'s P-1 entry did not fail')
        for m, v in d.get('manifests', {}).items():
            if v.get('failing'): p3.append('manifest %s failing %s' % (m, v['failing']))
        if not d.get('manifests'): p3.append('no manifest results in the P-1 entry')
        if d.get('source_pin', {}).get('failing') != []: p3.append('source pin not verified in the P-1 entry')
        if d.get('worktree_outside_004B') != '': p3.append('worktree outside RLT-RL-004B/ not clean in the P-1 entry')
        if d.get('outside_004B_unchanged_since_base') is not False: p3.append('the P-1 entry does not show the change outside RLT-RL-004B/ as its failing condition')
        put('Q-3', p3)
    else:
        for i in ('Q-1', 'Q-2', 'Q-3'): put(i, ['not run: Q-0 or the hardening folder failed'])
    ok = all(v['passed'] for v in Q.values())
    res = {'reconciliation_verdict': 'RECONCILED' if ok else 'NOT_RECONCILED', 'failing': sorted(k for k, v in Q.items() if not v['passed']),
           'preserved': preserved, 'commits': commits, 'checks': Q,
           'meaning': 'RECONCILED: every experiment record reproduced exactly and the one discrepancy is P-1 reporting the registered hardening folder; the preserved verdict is unchanged'}
    json.dump(res, open(os.path.join(out, 'reconciliation.json'), 'w'), sort_keys=True, indent=1, ensure_ascii=False)
    with open(os.path.join(out, 'reconciliation.tsv'), 'w') as f:
        f.write('PRESERVED\tverdict\t%s\n' % (preserved or {}).get('verdict'))
        for k in sorted(Q): f.write('%s\t%s\t%s\n' % (k, 'PASS' if Q[k]['passed'] else 'FAIL', '; '.join(Q[k]['problems'])[:300]))
        f.write('RECONCILIATION\t%s\t%s\n' % (res['reconciliation_verdict'], ','.join(res['failing'])))
    print(open(os.path.join(out, 'reconciliation.tsv')).read(), end='')


if __name__ == '__main__':
    main()

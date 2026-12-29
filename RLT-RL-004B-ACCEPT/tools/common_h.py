"""RLT-RL-004B acceptance hardening 001: shared helpers. The candidate folder is only read, after its seal is verified."""
import gzip, hashlib, json, os, shutil, sys, tempfile
sys.dont_write_bytecode = True

CANDIDATE = '5909125c80a85c9c082522ce3399cabeed8158fb'
CANDIDATE_MANIFEST_SHA256 = '04e248ff5441b65d347b84a0a2d47ecb563bcfec37619031c90e70f364f7bdcb'


class SealError(Exception): pass


def sha(p): return hashlib.sha256(open(p, 'rb').read()).hexdigest()


def verify_candidate(root):
    """The candidate's manifest has its sealed hash, and every file it lists verifies."""
    d = os.path.join(root, 'RLT-RL-004B'); m = os.path.join(d, 'SHA256SUMS')
    if sha(m) != CANDIDATE_MANIFEST_SHA256: raise SealError('candidate manifest differs from the sealed one')
    for ln in open(m):
        h, p = ln.split(None, 1); p = p.strip()
        if sha(os.path.join(d, p)) != h: raise SealError('candidate file differs from its seal: ' + p)
    return True


def candidate_tool(root, name):
    p = os.path.join(root, 'RLT-RL-004B', 'tools', name)
    want = next(l.split()[0] for l in open(os.path.join(root, 'RLT-RL-004B', 'SHA256SUMS')) if l.split()[1] == './tools/' + name)
    if sha(p) != want: raise SealError(name)
    return p


def opener(p): return gzip.open(p, 'rt') if p.endswith('.gz') else open(p)


def find(d, name):
    for n in (name, name + '.gz'):
        if os.path.exists(os.path.join(d, n)): return os.path.join(d, n)
    return None


def read_runs(p): return [json.loads(l) for l in opener(p)]


def write_runs(p, recs):
    with (gzip.open(p, 'wt') if p.endswith('.gz') else open(p, 'w')) as f:
        for r in recs: f.write(json.dumps(r, sort_keys=True) + '\n')


def key(r): return '%s|%s|%s' % (r['cell'], r['method'], r['mode'])


def copy_dir(src):
    d = os.path.join(tempfile.mkdtemp(prefix='h001-'), 'w'); shutil.copytree(src, d); return d


def load_json(d, name, default=None):
    p = find(d, name)
    return json.load(opener(p)) if p else default

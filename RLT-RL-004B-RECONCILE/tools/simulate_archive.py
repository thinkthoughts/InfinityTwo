"""RLT-RL-004B reconciliation 001: build the SIMULATED archive the adversarial controls use (ADDENDUM-001.md §5), without
measuring. usage: python3 -I -B simulate_archive.py REPO OUT.tar.gz
The sealed developer evidence, with controls.json from the candidate's own controls4b.py evaluated in a clone at c9706bb
(so P-1 fails as on the VPS), compare_h.json from the unchanged hardened comparator, laid out as accept-h001.sh writes."""
import gzip, os, shutil, subprocess, sys, tarfile, tempfile
sys.dont_write_bytecode = True
ACCEPT = 'c9706bb05ccf7c7a79deaa88c5f00225bd0ee5b9'


def main():
    repo, out = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
    t = tempfile.mkdtemp(prefix='r001-sim-'); clone = os.path.join(t, 'repo')
    subprocess.run(['git', 'clone', '-q', repo, clone], check=True); subprocess.run(['git', '-C', clone, 'checkout', '-q', ACCEPT], check=True)
    dev = os.path.join(clone, 'RLT-RL-004B', 'evidence', 'dev'); run = os.path.join(t, 'a', 'run'); os.makedirs(run)
    for f in os.listdir(dev):
        p = os.path.join(dev, f)
        if os.path.isdir(p): continue
        if f.endswith('.gz') and f[:-3].endswith(('.json', '.jsonl')):
            with gzip.open(p, 'rb') as a, open(os.path.join(run, f[:-3]), 'wb') as b: b.write(a.read())
        elif f.endswith('.json') or f in ('stages.txt',): shutil.copy(p, run)
    os.remove(os.path.join(run, 'controls.json'))
    py = [sys.executable, '-I', '-B']; plan = os.path.join(clone, 'RLT-RL-004B', 'plan')
    subprocess.run(py + [os.path.join(clone, 'RLT-RL-004B', 'tools', 'controls4b.py'), plan, run, clone], check=True, capture_output=True)
    for f in ('receipt.json', 'receipt.tsv', 'verify.json'):
        if os.path.exists(os.path.join(run, f)) and f != 'verify.json': os.remove(os.path.join(run, f))
    subprocess.run(py + [os.path.join(clone, 'RLT-RL-004B-ACCEPT', 'tools', 'compare_h.py'), dev, run, plan, os.path.join(run, 'compare_h.json')], check=True, capture_output=True)
    assert not subprocess.run(['git', '-C', clone, 'status', '--porcelain', '--ignored'], capture_output=True, text=True).stdout.strip()
    open(os.path.join(t, 'a', 'accept-h.txt'), 'w').write('== SIMULATED clone %s\nSIMULATED archive for the reconciliation controls; built from the sealed developer evidence without measuring\n' % ACCEPT)
    with tarfile.open(out, 'w:gz') as z:
        for n in ['accept-h.txt'] + ['run/' + f for f in sorted(os.listdir(run))]:
            z.add(os.path.join(t, 'a', n), arcname=n)
    shutil.rmtree(t)


if __name__ == '__main__':
    main()

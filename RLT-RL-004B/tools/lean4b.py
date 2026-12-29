"""RLT-RL-004B O-7: kernel checks of RLT-RL-004B/lean/RL4B.lean (core Lean 4, no Mathlib), with #print axioms.
usage: python3 -I -B lean4b.py OUT.json        (LEAN: path of the lean binary; default lean on PATH, then ~/.elan/bin/lean)
A timeout (30 min) or a failed check leaves the statement PROOF_OPEN."""
import hashlib, json, os, re, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__)); B4 = os.path.dirname(HERE)
THEOREMS = ['positions_length', 'positions_det', 'iter_scale', 'reading_scale', 'step_p', 'step_q', 'unique_of_acyclic', 'cu1', 'cm1']
ALLOWED = {'propext', 'Classical.choice', 'Quot.sound'}


def main():
    out = sys.argv[1]; src = os.path.join(B4, 'lean', 'RL4B.lean')
    lean = os.environ.get('LEAN') or shutil.which('lean') or os.path.expanduser('~/.elan/bin/lean')
    tc = open(os.path.join(B4, 'lean', 'lean-toolchain')).read().strip()
    res = {'source_sha256': hashlib.sha256(open(src, 'rb').read()).hexdigest(), 'toolchain': tc, 'theorems': {}}
    try:
        v = subprocess.run([lean, '--version'], capture_output=True, text=True, timeout=60, cwd=os.path.join(B4, 'lean')).stdout.strip()
        res['lean_version'] = v
        p = subprocess.run([lean, 'RL4B.lean'], capture_output=True, text=True, timeout=1800, cwd=os.path.join(B4, 'lean'))
        res['exit'] = p.returncode; txt = p.stdout + p.stderr
        res['errors'] = [l for l in txt.splitlines() if 'error' in l.lower()][:20]
        for t in THEOREMS:
            m = re.search(r"'RL4B\.%s' (does not depend on any axioms|depends on axioms: \[([^\]]*)\])" % re.escape(t), txt)
            ax = [] if m and m.group(2) is None else ([a.strip() for a in m.group(2).split(',')] if m else None)
            res['theorems'][t] = {'checked': bool(m) and p.returncode == 0 and not res['errors'] and set(ax or []) <= ALLOWED, 'axioms': ax}
    except (subprocess.TimeoutExpired, FileNotFoundError) as e:
        res['exit'] = None; res['errors'] = [type(e).__name__]
        for t in THEOREMS: res['theorems'][t] = {'checked': False, 'axioms': None, 'status': 'PROOF_OPEN'}
    json.dump(res, open(out, 'w'), sort_keys=True, indent=0)
    print('LEAN', 'PASS' if all(v['checked'] for v in res['theorems'].values()) else 'OPEN', res.get('lean_version'))


if __name__ == '__main__':
    main()

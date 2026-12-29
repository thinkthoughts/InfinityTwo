"""RLT-RL-004B controls P-1 to P-11 and N-1 to N-20: each with its predicted outcome and the observed one.
usage: python3 -I -B controls4b.py PLANDIR WORKDIR REPOROOT      writes WORKDIR/controls.json
A control that behaves otherwise than predicted is reported as a finding (registration §13.4), never hidden."""
import copy, glob, hashlib, json, os, shutil, subprocess, sys, tempfile
sys.dont_write_bytecode = True
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import verify4b as VF
import common4b as CM

KNOWN = {('RLT-RL-003A/SHA256SUMS', './tools/__pycache__/pvnp_prim.cpython-313.pyc'):
         'documented in RLT-RL-ACCEPT-003A/CORRECTION-002.md: an untracked bytecode file listed in the developer seal'}
ROOT_RELATIVE = {'RLT-RL-001BD-ACCEPTANCE/SHA256SUMS'}


def manifests(root):
    out = subprocess.run(['git', '-C', root, 'ls-files'], capture_output=True, text=True, check=True).stdout.split()
    return sorted(f for f in out if os.path.basename(f) == 'SHA256SUMS' and not f.startswith('RLT-RL-004B/'))


def source_pin(root, rel='RLT-RL-001A/baseline/SOURCE-SHA256SUMS', commit='b79c4275c2fe1aa81ced189aba3a7786e02d363b'):
    """A pin of the upstream source bytes at the upstream commit, verified against that commit's blobs."""
    bad = []; n = 0
    for ln in open(os.path.join(root, rel)):
        if not ln.strip(): continue
        h, p = ln.split(None, 1); p = p.strip(); n += 1
        blob = subprocess.run(['git', '-C', root, 'show', '%s:%s' % (commit, p)], capture_output=True).stdout
        if hashlib.sha256(blob).hexdigest() != h: bad.append(p)
    return {'entries': n, 'failing': bad, 'against': commit}


def check_manifest(root, rel):
    base = root if rel in ROOT_RELATIVE else os.path.join(root, os.path.dirname(rel))
    bad, known, n = [], [], 0
    for ln in open(os.path.join(root, rel)):
        if not ln.strip(): continue
        h, p = ln.split(None, 1); p = p.strip(); n += 1
        fp = os.path.join(base, p)
        ok = os.path.isfile(fp) and hashlib.sha256(open(fp, 'rb').read()).hexdigest() == h
        if not ok:
            (known if (rel, p) in KNOWN else bad).append(p)
    return {'entries': n, 'failing': bad, 'known_documented': known}


def p1(root):
    res = {m: check_manifest(root, m) for m in manifests(root)}
    diff = subprocess.run(['git', '-C', root, 'diff', '--quiet', '154b03662948aa7af94952a0f4930b409d94a7a8', '--', '.', ':!RLT-RL-004B'], capture_output=True).returncode
    status = subprocess.run(['git', '-C', root, 'status', '--porcelain', '--ignored', '--', '.', ':!RLT-RL-004B'], capture_output=True, text=True).stdout.strip()
    sp = source_pin(root)
    return {'manifests': res, 'source_pin': sp, 'outside_004B_unchanged_since_base': diff == 0, 'worktree_outside_004B': status,
            'pass': all(not v['failing'] for v in res.values()) and not sp['failing'] and diff == 0 and not status}


def n11(root):
    """Alter one sealed 004A file in a copy and check that the manifest verification catches it."""
    tmp = tempfile.mkdtemp(prefix='rlt004b-n11-')
    dst = os.path.join(tmp, 'RLT-RL-004A'); shutil.copytree(os.path.join(root, 'RLT-RL-004A'), dst)
    with open(os.path.join(dst, 'RESULTS.md'), 'ab') as f: f.write(b' ')
    r = check_manifest(tmp, 'RLT-RL-004A/SHA256SUMS'); shutil.rmtree(tmp)
    return {'caught': bool(r['failing']), 'failing': r['failing']}


def main():
    plan, work, root = sys.argv[1], sys.argv[2], sys.argv[3]
    ld = lambda n, d=None: json.load(open(os.path.join(work, n))) if os.path.exists(os.path.join(work, n)) else d
    e0, X, TR, RK, GR = ld('e0.json', {}), ld('exhaustive.json', []), ld('transfer.json', {}), ld('ranks.json', {}), ld('graphs.json', {})
    vf = ld('verify.json', {}); tb = ld('tables.json', {})
    Xd = {x['id']: x for x in X}
    C = {}
    def put(cid, predicted, observed, ok, **kw):
        C[cid] = dict(predicted=predicted, observed=observed, as_predicted=bool(ok), **kw)
    r = p1(root); put('P-1', 'every earlier manifest verifies; nothing outside RLT-RL-004B changed', 'see manifests', r['pass'], detail=r)
    put('P-2', 'the 972 frozen 004A MODEL records reproduce exactly', e0.get('H-17', {}).get('differences'), e0.get('H-17', {}).get('pass'))
    put('P-3', 'R-PUB (RL in the 004B harness) equals 004A RL on the 108 cells', e0.get('P-3', {}).get('differences'), e0.get('P-3', {}).get('pass'))
    x4 = Xd.get('X-P4:M4:k1', {})
    put('P-4', 'hand count N = 9 for M = 4, V in {0,1}^4, k = 1 (registered in Amendment 002 before the counters ran)',
        [x4.get('N_O5a'), x4.get('N_O5b')], x4.get('N_O5a') == 9 and x4.get('N_O5b') == 9 and VF.gate(x4))
    put('P-5', 'every E-SD and E-RANK Kraft sum <= 1 on every exhaustive cell', {x['id']: x.get('P-5') for x in X}, X and all(x.get('P-5') for x in X))
    g = [c for c in GR.get('cells', []) if c.get('status') == 'OK']
    put('P-6', 'the acyclicity checker accepts every H-20 graph', sum(1 for c in g for v in c['graphs'].values() if v['acyclic']), g and all(v['acyclic'] for c in g for v in c['graphs'].values()))
    p7 = TR.get('instrument', {}).get('P-7', {})
    put('P-7', 'Boundary.used records exactly M, P, Q, V, k on a crafted boundary carrying an extra key', p7.get('used'), p7.get('pass'))
    sl = {k: v for k, v in TR.items() if '/' in k}
    put('P-8', 'upstream and base cores agree on every frozen transfer case', {k: v.get('P8_upstream_disagree') for k, v in sl.items()}, sl and all(v.get('P8_upstream_disagree') == 0 for v in sl.values()))
    put('P-9', 'every smaller grid cell equals the prefix of the largest cell of its series (MODEL tiers)', tb.get('P-9'), tb.get('P-9') == [])
    put('P-10', 'Huffman Kraft sum 1 and H <= mean < H + 1 on every exhaustive cell', {x['id']: x.get('P-10') for x in X}, X and all(x.get('P-10') for x in X if x.get('N')))
    put('P-11', 'hand ranks for M = 4 equal O-6', RK.get('P-11'), RK.get('P-11', {}).get('pass'))
    ctl = Xd.get('X-A:M5:k1', {}).get('controls', {})
    put('N-1', 'dropping V0 (4 does not divide M) is caught by O-8, with a witness pair', ctl.get('N-1'), ctl.get('N-1', {}).get('enumerated_mismatches', 0) > 0 and 'V0_indispensable' in Xd.get('X-A:M5:k1', {}).get('witness', {}))
    n2 = ctl.get('N-2', {})
    put('N-2', 'the quotient by (1,-1,0,...) is caught by O-8 and missed by the sampled check', n2, n2.get('enumerated_mismatches', 0) > 0 and n2.get('sample_mismatches') == 0,
        note='registered prediction kept as written; a sampled catch is a finding')
    n20 = ctl.get('N-20', {})
    put('N-20', 'a scheme wrong on exactly one instance is caught by O-8 (one mismatch) and missed by the sampled check', n20, n20.get('enumerated_mismatches') == 1 and n20.get('sample_mismatches') == 0)
    # N-3, N-5, N-8, N-10: doctored copies of real records through the verifier rules
    recs = [json.loads(l) for l in open(os.path.join(work, 'runs.jsonl'))] if os.path.exists(os.path.join(work, 'runs.jsonl')) else []
    seen = {'%s|%s|%s' % (r['cell'], r['method'], r['mode']): r for r in recs}
    cells = {json.loads(l)['id']: json.loads(l) for l in open(os.path.join(plan, 'inputs.jsonl'))}
    ra = next((k for k, r in seen.items() if r['method'] == 'R-ANS' and r['mode'] == 'model' and r['status'] == 'OK'), None)
    if ra:
        d = copy.deepcopy(seen); d[ra]['model'] = [dict(q, COLD=[0, 0, 0]) for q in d[ra]['model']]
        put('N-3', 'R-ANS reported with zero construction charge is rejected by L-12', ra, ra in VF.l12(d) and ra not in VF.l12(seen))
    else: put('N-3', 'R-ANS reported with zero construction charge is rejected by L-12', None, False, status='NOT_MEASURED')
    put('N-5', 'a derivable component counted free in storage and reconstruction is rejected', 'doctored size record',
        (not VF.header_rule({'omitted': ['M', 'k'], 'header_bits': 0, 'reconstruction_charge': 0})) and VF.header_rule({'omitted': ['M', 'k'], 'header_bits': 12}))
    V = [1, 0, 2, 1, 0]; inst = CM.heat_parts('R-INT', 5, 1, 1, V)[2]
    sd = CM.sd(inst); fx = CM.fix({'V': V}, {'V': 3})
    put('N-6', 'a size computed under E-SD and labeled E-FIX is caught by recounting under each convention', [sd, fx], sd != fx)
    xs = copy.deepcopy(next((x for x in X if x['id'].startswith('X-A:M6')), {}))
    if xs:
        n7 = dict(xs, cases_ok=xs['expected_cases'] // 2); n7['G-1'] = n7['cases_ok'] == n7['expected_cases']
        put('N-7', 'a sampled class count (half the cases) reported as exact fails G-1', VF.gate(n7), not VF.gate(n7))
        n16 = dict(xs, **{'G-2': False}); put('N-16', 'one case forced to TIMEOUT gives INCOMPLETE (G-2)', VF.gate(n16), not VF.gate(n16))
        n17 = dict(xs, cases_ok=xs['cases_ok'] - 1); n17['G-1'] = n17['cases_ok'] == n17['expected_cases']
        put('N-17', 'an enumeration truncated by one case fails G-1 (count)', VF.gate(n17), not VF.gate(n17))
        n18 = dict(xs, o3_coverage=xs['o3_coverage'] - 1); n18['G-4'] = n18['G-2'] and n18['o3_coverage'] == n18['expected_cases']
        put('N-18', 'O-3 coverage removed from one instance gives INCOMPLETE (G-4)', VF.gate(n18), not VF.gate(n18))
    else:
        for k in ('N-7', 'N-16', 'N-17', 'N-18'): put(k, '', None, False, status='NOT_MEASURED')
    put('N-19', 'one family member incomplete in a cell claimed minimal gives INCOMPLETE (G-5)',
        [VF.minimality(['OK', 'OK', 'TIMEOUT']), VF.minimality(['OK', 'OK'])], VF.minimality(['OK', 'OK', 'TIMEOUT']) == 'INCOMPLETE' and VF.minimality(['OK', 'OK']) == 'CERTIFIABLE',
        note='the same function decides every H-13 and H-13\' cell')
    pp = next((k for k, r in seen.items() if r['method'] == 'CD-MC' and r['mode'] == 'model' and r['status'] == 'OK' and cells[r['cell']]['regime'] == 'PP'), None)
    if pp:
        d = copy.deepcopy(seen); d[pp]['model'][0] = dict(d[pp]['model'][0], CACHE=[0, 0, 0])
        put('N-8', 'preprocessing charged to no instance is rejected by the PP accounting check', pp, pp in VF.pp_accounting(d, cells) and pp not in VF.pp_accounting(seen, cells))
    else: put('N-8', '', None, False, status='NOT_MEASURED')
    put('N-9', 'R-KER with 4 not dividing M: kernel {0}, the scheme stores M coordinates', RK.get('N-9'), RK.get('N-9', {}).get('caught'))
    if recs:
        jobs = set(seen); dup = recs + [recs[0]]; drop = recs[1:]
        r1, _ = VF.roster_check(jobs, dup, cells); r2, _ = VF.roster_check(jobs, drop, cells)
        put('N-10', 'a dropped or duplicated record is caught by the roster verifier', [len(r1), len(r2)], any('duplicate' in x for x in r1) and any('missing' in x for x in r2))
    r11 = n11(root); put('N-11', 'an altered earlier sealed file is caught by P-1', r11, r11['caught'])
    n12 = TR.get('instrument', {}).get('N-12', {})
    put('N-12', 'len(V) = M + 1 accepted by the published read_heat (truncation) and refused by R-INT', n12,
        n12.get('published_read_heat', {}).get('accepted') is True and str(n12.get('R-INT', '')).startswith('refused'))
    gc = GR.get('controls', {})
    put('N-4', 'a cyclic derivation graph is rejected', gc.get('N-4'), gc.get('N-4', {}).get('rejected'))
    put('N-13', 'sigma holding the tuple (M, k, Q, V) is caught by atomicity and invariance', gc.get('N-13'), gc.get('N-13', {}).get('caught') and not gc.get('N-13', {}).get('atomicity_passes'))
    put('N-14', 'sigma holding one integer encoding is caught by invariance and missed by atomicity', gc.get('N-14'), gc.get('N-14', {}).get('caught_by') == 'invariance' and gc.get('N-14', {}).get('atomicity_passes'))
    put('N-15', 'a task parameter hidden in a rule is caught by the schema check', gc.get('N-15'), gc.get('N-15', {}).get('caught'))
    out = {'controls': C, 'all_as_predicted': all(v['as_predicted'] for v in C.values()),
           'otherwise_than_predicted': sorted(k for k, v in C.items() if not v['as_predicted'])}
    json.dump(out, open(os.path.join(work, 'controls.json'), 'w'), sort_keys=True, indent=0, default=str)
    for k in sorted(C, key=lambda s: (s[0], int(s[2:]))): print('%-5s %s' % (k, 'AS PREDICTED' if C[k]['as_predicted'] else 'OTHERWISE (finding)'))


if __name__ == '__main__':
    main()

"""RLT-RL-004B acceptance hardening 001, rule R-3: the hardened receipt. Every roster is checked against its registered
source (the candidate's registration.json and plan), never against a file's own summary, and fails closed.
usage: python3 -I -B receipt_h.py WORKDIR PLANDIR REGISTRATION.json OUTDIR [COMPARE_H.json] [--quick]
WORKDIR holds a pipeline's outputs (a replay, or the developer evidence with its quick/ folder in quick mode).
Writes OUTDIR/receipt_h.json, OUTDIR/receipt_h.tsv and OUTDIR/hypotheses_h.json; exit 1 when any roster fails."""
import collections, json, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common_h as CH
import reevaluate_h as RE

SLICES = ['D-ADV/S1', 'D-ADV/S2', 'D-HEAT/S1', 'D-LAP/S1', 'D-POIS/S1', 'D-VISC/S1', 'D-WAVE/S1']
DOMAINS = ['D-ADV', 'D-HEAT', 'D-LAP', 'D-POIS', 'D-VISC', 'D-WAVE']
THEOREMS = ['cm1', 'cu1', 'iter_scale', 'positions_det', 'positions_length', 'reading_scale', 'step_p', 'step_q', 'unique_of_acyclic']
REG_M = [3, 4, 5, 6, 7, 8, 12, 16, 32, 64, 128]


def rosters(reg):
    hyp = [h['id'] for h in reg['hypotheses']] + [h['id'] for h in reg['amendment_001']['amended_hypotheses']] + \
          [h['id'] for h in reg['amendment_001']['new_hypotheses']] + [h['id'] for h in reg['amendment_002']['new_hypotheses']] + list(RE.SPLIT)
    ctl = [c['id'] for c in reg['positive_controls'] + reg['adversarial_controls'] + reg['amendment_001']['positive_controls'] +
           reg['amendment_001']['adversarial_controls'] + reg['amendment_002']['new_controls']]
    voc = set(reg['verdicts']) | set(reg['amendment_001']['verdicts_added']) | set(reg['amendment_002']['verdicts_added'])
    exps = {e['id']: e['hypotheses'] for e in reg['experiments'] + [reg['amendment_001']['new_experiment']]}
    exps['E-8'] = exps['E-8'] + ['H-25′', 'H-25″']
    return hyp, ctl, voc, exps


def check_hypotheses(H, hyp_ids, voc, exps):
    ph = []
    for h in hyp_ids:
        if h not in H: ph.append('missing: ' + h); continue
        e = H[h]
        if e.get('verdict') not in voc: ph.append('%s: verdict %r outside the registered vocabulary' % (h, e.get('verdict')))
        if not e.get('evidence_class'): ph.append('%s: no evidence class' % h)
    for h in set(H) - set(hyp_ids): ph.append('unregistered hypothesis: ' + h)
    for e, hs in exps.items():
        for h in hs:
            if h not in H: ph.append('%s: hypothesis %s absent' % (e, h))
    for base in ('H-20', 'H-25'):
        if sum(1 for h in H if h.startswith(base + ' (')) < 2: ph.append('%s: reported with fewer than its two criteria' % base)
    return ph


def section(name, problems, extra=None):
    d = {'section': name, 'status': 'COMPLETE' if not problems else 'FAIL', 'problems': problems}
    if extra: d.update(extra)
    return d


def main():
    args = [a for a in sys.argv[1:] if a != '--quick']; quick = '--quick' in sys.argv
    work, pd, regp, out = args[:4]; cmpf = args[4] if len(args) > 4 else None
    os.makedirs(out, exist_ok=True)
    reg = json.load(open(regp)); hyp_ids, ctl_ids, voc, exps = rosters(reg)
    cells = {}
    for ln in open(os.path.join(pd, 'inputs.jsonl')):
        c = json.loads(ln); cells[c['id']] = c
    jobs = json.load(open(os.path.join(pd, 'roster.json')))['jobs']
    if quick: jobs = [j for j in jobs if cells[j.split('|')[0]]['quick']]
    exp_x = [x for x in json.load(open(os.path.join(pd, 'exhaustive.json'))) if x['quick'] or not quick]
    ld = lambda n, d=None: CH.load_json(work, n, d)
    S = []
    # ---- runs roster and answer correctness, from the records themselves
    recs = CH.read_runs(CH.find(work, 'runs.jsonl')) if CH.find(work, 'runs.jsonl') else []
    by = collections.defaultdict(list)
    for r in recs: by[CH.key(r)].append(r)
    if quick: by = {k: v for k, v in by.items() if k in set(jobs) or cells.get(k.split('|')[0], {}).get('quick', True)}
    js = set(jobs)
    pr = ['missing: ' + k for k in jobs if k not in by] + ['duplicate: ' + k for k, v in by.items() if len(v) > 1] + ['outside roster: ' + k for k in by if k not in js]
    S.append(section('RUNS_ROSTER', pr[:50], {'expected': len(jobs), 'present': len(by), 'problem_count': len(pr)}))
    o3 = {k.split('|')[0]: v[0]['out_sha256'] for k, v in by.items() if k.split('|')[1] == 'O-3' and v[0]['status'] == 'OK'}
    agree = dis = no_or = 0; dl = []
    for k, v in by.items():
        r = v[0]
        if r['method'] == 'O-3' or r['status'] != 'OK': continue
        if r['cell'] not in o3: no_or += 1; dl.append('no oracle: ' + k)
        elif r['out_sha256'] == o3[r['cell']]: agree += 1
        else: dis += 1; dl.append('DISAGREE: ' + k)
    S.append(section('ANSWER_CORRECTNESS', dl[:50], {'agree': agree, 'disagree': dis, 'without_oracle': no_or}))
    # ---- experiments roster
    pe = []
    e0 = ld('e0.json', {})
    for k in ('H-17', 'P-3'):
        if not isinstance(e0.get(k), dict) or 'pass' not in e0[k]: pe.append('E-0: %s absent' % k)
    TR = ld('transfer.json', {})
    for s in SLICES:
        x = TR.get(s)
        if not isinstance(x, dict) or x.get('status') != 'OK': pe.append('E-9: slice %s absent or not OK' % s); continue
        want = next((t['cases'] for t in reg['amendment_001']['transfer_slices'] if '%s/%s' % (t['domain'], t['slice']) == s), None)
        if x.get('cases') != want: pe.append('E-9: slice %s has %s cases, frozen %s' % (s, x.get('cases'), want))
        if not x.get('complete') or x.get('disagree_count') != 0 or x.get('oracle_coverage') != want or x.get('N_O5a') != x.get('N_O5b'):
            pe.append('E-9: slice %s incomplete or disagreeing' % s)
    extra_s = sorted(k for k in TR if '/' in k and k not in SLICES)
    if extra_s: pe.append('E-9: unregistered slices %s' % extra_s)
    pub = TR.get('published', {})
    for d in DOMAINS:
        if not isinstance(pub.get(d), dict) or 'agrees_with_oracle' not in pub[d]: pe.append('E-1: published boundary %s absent' % d)
    if not isinstance(TR.get('instrument'), dict) or 'P-7' not in TR['instrument']: pe.append('E-1: instrument part absent')
    mt = TR.get('matched', {})
    for d in DOMAINS:
        if not isinstance(mt.get(d), dict) or 'PUB' not in mt[d] or 'STEP' not in mt[d]: pe.append('E-9: matched cell %s absent' % d)
    X = ld('exhaustive.json', []) or []
    ids = [x['id'] for x in X]; cnt = collections.Counter(ids)
    for x in exp_x:
        if cnt[x['id']] == 0: pe.append('E-2..E-4: exhaustive cell %s absent' % x['id'])
        elif cnt[x['id']] > 1: pe.append('E-2..E-4: exhaustive cell %s duplicated' % x['id'])
    for i in set(ids) - {x['id'] for x in exp_x}: pe.append('E-2..E-4: unregistered exhaustive cell %s' % i)
    for x in X:
        want = next((e['cases'] for e in exp_x if e['id'] == x['id']), None)
        if want is not None and not (x.get('G-1') and x.get('G-2') and x.get('G-3') and x.get('G-4') and x.get('cases_ok') == want == x.get('expected_cases') and x.get('N_O5a') == x.get('N_O5b')):
            pe.append('E-2..E-4: exhaustive cell %s fails the gate' % x['id'])
    G = ld('graphs.json', {}) or {}
    t1 = sorted(c['id'] for c in cells.values() if c['task'] == 'T-1' and (c['quick'] or not quick))
    gc = collections.Counter(c['cell'] for c in G.get('cells', []))
    for c in t1:
        if gc[c] != 1: pe.append('E-7: graph cell %s present %d times' % (c, gc[c]))
    for c in set(gc) - set(t1): pe.append('E-7: unregistered graph cell %s' % c)
    for k in ('H-22', 'controls'):
        if k not in G: pe.append('E-7: graphs.%s absent' % k)
    RK = ld('ranks.json', {}) or {}
    Ms = range(3, 33 if quick else 129)
    for M in Ms:
        if str(M) not in RK.get('H-5', {}): pe.append('E-7: rank H-5 M=%d absent' % M)
    for M in [m for m in REG_M if m <= 32 or not quick]:
        if str(M) not in RK.get('H-19p', {}): pe.append('E-7: rank H-19p M=%d absent' % M)
    for k in ('P-11', 'N-9'):
        if k not in RK: pe.append('E-7: ranks.%s absent' % k)
    LN = ld('lean.json', {}) or {}
    if sorted(LN.get('theorems', {})) != THEOREMS: pe.append('E-7: lean theorems %s, registered %s' % (sorted(LN.get('theorems', {})), THEOREMS))
    # ---- hypotheses roster (the hardened set, computed from this work directory's own records)
    H0 = ld('hypotheses.json', None)
    ph = []
    if H0 is None: ph.append('hypotheses.json absent'); H = {}
    else:
        qc = {c for c, v in cells.items() if v['quick']} if quick else None
        H = RE.hardened(H0, G, ld('tables.json', {}), qc) if 'H-20' in H0 and 'H-25' in H0 else dict(H0)
        json.dump(H, open(os.path.join(out, 'hypotheses_h.json'), 'w'), sort_keys=True, indent=0, ensure_ascii=False)
    ph += check_hypotheses(H, hyp_ids, voc, exps)
    S.append(section('EXPERIMENTS_ROSTER', pe, {'experiments': sorted(exps)}))
    S.append(section('HYPOTHESES_ROSTER', sorted(set(ph)), {'expected': len(hyp_ids), 'present': len(H)}))
    # ---- controls roster; the summary recomputed from the entries
    CF = ld('controls.json', {}) or {}
    C = CF.get('controls', {}); pc = []
    for c in ctl_ids:
        e = C.get(c)
        if not isinstance(e, dict): pc.append('missing: ' + c); continue
        if not isinstance(e.get('predicted'), str) or 'observed' not in e or type(e.get('as_predicted')) is not bool: pc.append('%s: malformed' % c)
    for c in set(C) - set(ctl_ids): pc.append('unregistered control: ' + c)
    findings = sorted(c for c in ctl_ids if isinstance(C.get(c), dict) and C[c].get('as_predicted') is False)
    claimed = CF.get('otherwise_than_predicted'); claimed_all = CF.get('all_as_predicted')
    consistent = sorted(claimed or []) == findings and bool(claimed_all) == (not findings)
    S.append(section('CONTROLS_ROSTER', pc, {'expected': len(ctl_ids), 'present': len(C)}))
    S.append({'section': 'CONTROL_COMPLETENESS', 'status': 'FAIL' if pc else ('FINDINGS' if findings else 'AS_PREDICTED'),
              'findings_recomputed': findings, 'file_summary_consistent': consistent, 'file_summary': {'all_as_predicted': claimed_all, 'otherwise_than_predicted': claimed}})
    # ---- reproduction
    if cmpf and os.path.exists(cmpf):
        cm = json.load(open(cmpf))
        S.append({'section': 'REPRODUCTION', 'status': cm['verdict'], 'counts': cm['runs']['counts'], 'review': cm.get('review')})
    else:
        S.append({'section': 'REPRODUCTION', 'status': 'NOT_RUN'})
    # ---- verdicts, by hypothesis, each with its class
    S.append({'section': 'VERDICTS', 'status': 'LISTED', 'verdicts': {h: [H[h].get('verdict'), H[h].get('evidence_class')] for h in hyp_ids if h in H}})
    S.append({'section': 'AUTHOR_SPECIFICATIONS', 'status': 'NOT_REGISTERED', 'items': 'C-1 to C-7; 004A B-1 to B-10; 003A S-1 to S-8'})
    ok = all(s['status'] != 'FAIL' for s in S)
    json.dump({'mode': 'quick' if quick else 'full', 'rosters_complete': ok, 'sections': S}, open(os.path.join(out, 'receipt_h.json'), 'w'), sort_keys=True, indent=0, ensure_ascii=False)
    with open(os.path.join(out, 'receipt_h.tsv'), 'w') as f:
        for s in S:
            if s['section'] == 'VERDICTS':
                for h, (v, c) in s['verdicts'].items(): f.write('VERDICT\t%s\t%s\t%s\n' % (h, v, c))
            else:
                f.write('%s\t%s\t%s\n' % (s['section'], s['status'], json.dumps({k: v for k, v in s.items() if k not in ('section', 'status')}, ensure_ascii=False, sort_keys=True)[:400]))
    for s in S:
        if s['section'] != 'VERDICTS': print(s['section'], s['status'], (s.get('problems') or s.get('findings_recomputed') or '')[:5] if isinstance(s.get('problems') or s.get('findings_recomputed'), list) else '')
    print('RECEIPT_H', 'ROSTERS COMPLETE' if ok else 'ROSTER FAILURE')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()

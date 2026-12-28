"""Agreement stage (condition AC-6): exact output agreement per cell, before any cost is compared.
usage: python3 -I -B agree.py PLANDIR OUTDIR [--quick]   (writes OUTDIR/agreement.json)

Per cell, every completed source is one output hash: each method in each mode, and each oracle (O-1, O-2, O-3).
A measured run whose output fails an O-4 invariant counts as a disagreeing source.
  CERTIFIED       one hash, and at least one oracle among its sources
  AGREEMENT_ONLY  one hash from two or more method runs, no completed oracle
  SINGLE          one hash from one source only
  DISAGREE        more than one hash, or an O-4 failure; INSTRUMENT_DIVERGENCE names a method whose two modes differ
  NO_OUTPUT       no source completed
Incomplete runs (TIMEOUT, OOM, STOPPED, ERROR, NONCANONICAL, REFUSED) are listed by status and never read as disagreement."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verify as VF


def main():
    plan, out = sys.argv[1], sys.argv[2]; quick = '--quick' in sys.argv
    cells = {}
    for ln in open(os.path.join(plan, 'inputs.jsonl')):
        c = json.loads(ln); cells[c['id']] = c
    roster = json.load(open(os.path.join(plan, 'roster.json')))['jobs']
    if quick: roster = [k for k in roster if cells[k.split('|')[0]]['quick']]
    reasons, recs = VF.verify(set(roster), open(os.path.join(out, 'runs.jsonl')).read().splitlines(),
                              {c: len(cells[c]['req']) for c in cells})
    if reasons:
        json.dump({'stage': 'FAILED', 'verify': reasons}, open(os.path.join(out, 'agreement.json'), 'w'), indent=1)
        print('AGREEMENT\tFAILED\troster verification:', len(reasons)); sys.exit(1)
    by = {}
    for r in recs.values():
        if r['method'] != 'NULL': by.setdefault(r['cell'], []).append(r)
    res = {}; tally = {}
    for cid in sorted(by):
        rs = by[cid]; src = {}; incomplete = {}; o4 = []; div = []
        for r in rs:
            s = '%s|%s' % (r['method'], r['mode'])
            if r['status'] == 'OK':
                src[s] = r['out_sha256']
                if r['mode'] == 'measured' and r.get('O4'): o4.append(s)
            else:
                incomplete.setdefault(r['status'], []).append(s)
        for m in {s.split('|')[0] for s in src}:
            a, b = src.get(m + '|measured'), src.get(m + '|model')
            if a and b and a != b: div.append(m)
        hashes = set(src.values())
        oracles = [s for s in src if s.split('|')[1] == 'oracle']
        if not hashes: v = 'NO_OUTPUT'
        elif len(hashes) > 1 or o4: v = 'DISAGREE'
        elif oracles: v = 'CERTIFIED'
        elif len(src) >= 2: v = 'AGREEMENT_ONLY'
        else: v = 'SINGLE'
        groups = {}
        for s, h in src.items(): groups.setdefault(h, []).append(s)
        res[cid] = {'verdict': v, 'consensus': (list(hashes)[0] if len(hashes) == 1 else None), 'oracles': sorted(oracles),
                    'sources': sorted(src), 'incomplete': {k: sorted(x) for k, x in incomplete.items()},
                    'o4_failures': sorted(o4), 'instrument_divergence': sorted(div),
                    'groups': ({h[:16]: sorted(g) for h, g in groups.items()} if len(groups) > 1 else {})}
        tally[v] = tally.get(v, 0) + 1
    st = {}
    for r in recs.values(): st[r['status']] = st.get(r['status'], 0) + 1
    doc = {'stage': 'COMPLETE', 'quick': quick, 'tally': tally, 'run_status': st, 'cells': res}
    json.dump(doc, open(os.path.join(out, 'agreement.json'), 'w'), indent=1, sort_keys=True)
    print('AGREEMENT\tCOMPLETE\t' + ' '.join('%s=%d' % kv for kv in sorted(tally.items())))
    print('RUN_STATUS\t' + ' '.join('%s=%d' % kv for kv in sorted(st.items())))


if __name__ == '__main__':
    main()

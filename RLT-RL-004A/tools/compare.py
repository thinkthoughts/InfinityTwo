"""Strict comparator for the independent replay (AMENDMENT-001 §7).
usage: python3 -I -B compare.py ROSTER.json DEV_RUNS.jsonl REPLAY_RUNS.jsonl OUT.json [--quick INPUTS.jsonl]

Both files must pass roster verification first. Then, per record:
  EXACT           every deterministic field equal
  MACHINE_DEPENDENT  status differs and one side is TIMEOUT, OOM or STOPPED (limits are machine properties);
                  no other field of that record is compared
  DIFFERENT       anything else
MEASURED fields are never part of the verdict; proc_cpu_s is reported against the band [1/4, 4] as WITHIN_BAND or
OUT_OF_BAND. REPRODUCTION = SAME iff no record is DIFFERENT."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import verify as VF

MEASURED = {'measured', 'proc_cpu_s', 'maxrss_kb', 'wall_s', 'runner_wall_s'}
STOP = {'TIMEOUT', 'OOM', 'STOPPED'}


def main():
    a = sys.argv
    roster = json.load(open(a[1]))['jobs']
    if '--quick' in a:
        cells = {json.loads(l)['id']: json.loads(l) for l in open(a[a.index('--quick') + 1])}
        roster = [k for k in roster if cells[k.split('|')[0]]['quick']]
    rs = set(roster)
    dl = open(a[2]).read().splitlines()
    if '--quick' in a:                                     # the developer run covers the full roster; keep its quick part
        def inq(l):
            try: r = json.loads(l); return '%s|%s|%s' % (r['cell'], r['method'], r['mode']) in rs
            except Exception: return True
        dl = [l for l in dl if inq(l)]
    r1, dev = VF.verify(rs, dl)
    r2, rep = VF.verify(rs, open(a[3]).read().splitlines())
    doc = {'verify_dev': r1[:20], 'verify_replay': r2[:20]}
    if r1 or r2:
        doc['REPRODUCTION'] = 'NOT_COMPARED'
        json.dump(doc, open(a[4], 'w'), indent=1); print('REPRODUCTION\tNOT_COMPARED\troster verification failed'); sys.exit(1)
    cat = {'EXACT': 0, 'MACHINE_DEPENDENT': 0, 'DIFFERENT': 0}; diffs = []; md = []; band = {'WITHIN_BAND': 0, 'OUT_OF_BAND': 0}; oob = []
    for k in sorted(rs):
        x, y = dev[k], rep[k]
        if x['status'] != y['status']:
            if x['status'] in STOP or y['status'] in STOP:
                cat['MACHINE_DEPENDENT'] += 1; md.append([k, x['status'], y['status']]); continue
            cat['DIFFERENT'] += 1; diffs.append([k, 'status', x['status'], y['status']]); continue
        if x['status'] in STOP:
            cat['EXACT'] += 1; continue
        fields = (set(x) | set(y)) - MEASURED - {'reason'} if x['status'] == 'OK' else {'status'}
        bad = sorted(f for f in fields if x.get(f) != y.get(f))
        if bad:
            cat['DIFFERENT'] += 1; diffs.append([k, 'fields', bad[:8]])
        else:
            cat['EXACT'] += 1
        if x['status'] == 'OK' and x.get('proc_cpu_s') and y.get('proc_cpu_s'):
            q = y['proc_cpu_s'] / max(x['proc_cpu_s'], 1e-9)
            if 0.25 <= q <= 4: band['WITHIN_BAND'] += 1
            else: band['OUT_OF_BAND'] += 1; oob.append([k, round(q, 3)])
    doc.update(REPRODUCTION=('SAME' if cat['DIFFERENT'] == 0 else 'DIFFERENT'), categories=cat, different=diffs[:200],
               machine_dependent=md, measured_band=band, out_of_band=oob[:200])
    json.dump(doc, open(a[4], 'w'), indent=1, sort_keys=True)
    print('REPRODUCTION\t%s\t%s' % (doc['REPRODUCTION'], ' '.join('%s=%d' % kv for kv in sorted(cat.items()))))
    print('MEASURED_BAND\t' + ' '.join('%s=%d' % kv for kv in sorted(band.items())))


if __name__ == '__main__':
    main()

"""Hardened strict comparator (HARDENING-001 R-2). Four categories, exactly one per roster record:
EXACT, MACHINE_DEPENDENT, EXECUTION_ERROR, DIFFERENT.
usage: python3 -I -B compare_h.py ROSTER.json INPUTS.jsonl DEV_RUNS.jsonl REPLAY_RUNS.jsonl OUT.json [--quick]"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), 'RLT-RL-004A', 'tools'))
import verify as VF                                    # the frozen candidate's roster verifier, unchanged

MEASURED = {'measured', 'proc_cpu_s', 'maxrss_kb', 'wall_s', 'runner_wall_s'}
RESOURCE = {'TIMEOUT', 'OOM', 'STOPPED'}
ERRORS = {'ERROR', 'NONCANONICAL', 'REFUSED'}
SERIES = re.compile(r'^series stopped after (\S+): (TIMEOUT|OOM)$')


def stop_supported(rec, side, cells):
    """A STOPPED record is supported by the budget, or by an earlier TIMEOUT/OOM of the same series, method and mode."""
    reason = rec.get('reason') or ''
    if reason.startswith('developer runtime budget'): return True
    m = SERIES.match(reason)
    if not m: return False
    prior = m.group(1); c, p = cells.get(rec['cell']), cells.get(prior)
    if not c or not p or c['series'] is None or c['series'] != p['series'] or p['order'] >= c['order']: return False
    pr = side.get('%s|%s|%s' % (prior, rec['method'], rec['mode']))
    return bool(pr) and pr['status'] == m.group(2)


def classify(x, y, dev, rep, cells):
    sx, sy = x['status'], y['status']
    for s, r, side in ((sx, x, dev), (sy, y, rep)):
        if s in ERRORS: return 'EXECUTION_ERROR', '%s %s' % ('developer' if r is x else 'replay', s)
        if s == 'STOPPED' and not stop_supported(r, side, cells):
            return 'EXECUTION_ERROR', '%s STOPPED without a supporting stop' % ('developer' if r is x else 'replay')
    if sx != sy:
        return 'MACHINE_DEPENDENT', '%s -> %s' % (sx, sy)          # both in {OK} | RESOURCE, at least one not OK
    if sx != 'OK':
        return 'EXACT', sx
    bad = sorted(f for f in (set(x) | set(y)) - MEASURED - {'reason'} if x.get(f) != y.get(f))
    return ('DIFFERENT', ','.join(bad[:8])) if bad else ('EXACT', 'OK')


def main():
    a = sys.argv
    roster = json.load(open(a[1]))['jobs']
    cells = {json.loads(l)['id']: json.loads(l) for l in open(a[2])}
    if '--quick' in a: roster = [k for k in roster if cells[k.split('|')[0]]['quick']]
    rs = set(roster)
    dl = open(a[3]).read().splitlines()
    if '--quick' in a:
        def inq(l):
            try: r = json.loads(l); return '%s|%s|%s' % (r['cell'], r['method'], r['mode']) in rs
            except Exception: return True
        dl = [l for l in dl if inq(l)]
    r1, dev = VF.verify(rs, dl)
    r2, rep = VF.verify(rs, open(a[4]).read().splitlines())
    doc = {'rules': 'HARDENING-001 R-2', 'verify_dev': r1[:20], 'verify_replay': r2[:20]}
    if r1 or r2:
        doc['REPRODUCTION'] = 'NOT_COMPARED'
        json.dump(doc, open(a[5], 'w'), indent=1, sort_keys=True)
        print('REPRODUCTION\tNOT_COMPARED\troster verification failed (%d developer, %d replay reasons)' % (len(r1), len(r2))); return
    cat = {'EXACT': 0, 'MACHINE_DEPENDENT': 0, 'EXECUTION_ERROR': 0, 'DIFFERENT': 0}; lists = {k: [] for k in cat}
    band = {'WITHIN_BAND': 0, 'OUT_OF_BAND': 0}; oob = []
    for k in sorted(rs):
        x, y = dev[k], rep[k]
        c, why = classify(x, y, dev, rep, cells)
        cat[c] += 1
        if c != 'EXACT': lists[c].append([k, why])
        if x['status'] == 'OK' and y['status'] == 'OK' and x.get('proc_cpu_s') and y.get('proc_cpu_s'):
            q = y['proc_cpu_s'] / max(x['proc_cpu_s'], 1e-9)
            if 0.25 <= q <= 4: band['WITHIN_BAND'] += 1
            else: band['OUT_OF_BAND'] += 1; oob.append([k, round(q, 3)])
    v = 'DIFFERENT' if cat['DIFFERENT'] else ('EXECUTION_ERRORS' if cat['EXECUTION_ERROR'] else 'SAME')
    doc.update(REPRODUCTION=v, categories=cat, machine_dependent=lists['MACHINE_DEPENDENT'], execution_error=lists['EXECUTION_ERROR'],
               different=lists['DIFFERENT'][:500], measured_band=band, out_of_band=oob[:500])
    json.dump(doc, open(a[5], 'w'), indent=1, sort_keys=True)
    print('REPRODUCTION\t%s\t%s' % (v, ' '.join('%s=%d' % kv for kv in sorted(cat.items()))))
    print('MEASURED_BAND\t' + ' '.join('%s=%d' % kv for kv in sorted(band.items())))


if __name__ == '__main__':
    main()

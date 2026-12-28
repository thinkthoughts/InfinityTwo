"""Roster verification of a runs file (lesson L-9). Fails closed with a named reason for every defect:
malformed line, missing field, unknown status, record outside the roster, duplicate, missing record, or an OK record
without the fields its mode requires.
usage: python3 -I -B verify.py ROSTER.json RUNS.jsonl [--quick INPUTS.jsonl]"""
import json, sys

STATUSES = {'OK', 'TIMEOUT', 'OOM', 'ERROR', 'NONCANONICAL', 'REFUSED', 'STOPPED'}
NEED = {'measured': ('out_sha256', 'measured', 'O4', 'proc_cpu_s', 'maxrss_kb'),
        'model': ('out_sha256', 'model', 'kinds', 'gcd_events', 'peak_live_bits', 'cum_alloc_bits', 'persist_bits', 'accounting_fail', 'lint'),
        'oracle': ('out_sha256',)}


def verify(roster_keys, lines, nreq=None):
    reasons = []; seen = {}
    for n, ln in enumerate(lines, 1):
        try:
            r = json.loads(ln)
        except Exception:
            reasons.append('malformed line %d' % n); continue
        if not isinstance(r, dict) or any(f not in r for f in ('cell', 'method', 'mode', 'status')):
            reasons.append('missing field at line %d' % n); continue
        k = '%s|%s|%s' % (r['cell'], r['method'], r['mode'])
        if r['status'] not in STATUSES: reasons.append('status %r at %s' % (r['status'], k))
        if k not in roster_keys: reasons.append('outside roster: %s' % k)
        if k in seen: reasons.append('duplicate: %s' % k)
        seen[k] = r
        if r['status'] == 'OK' and r['method'] != 'NULL':
            for f in NEED.get(r['mode'], ()):
                if f not in r: reasons.append('OK record without %s: %s' % (f, k))
            if nreq and r['mode'] == 'model' and 'model' in r and len(r['model']) != nreq.get(r['cell'], -1):
                reasons.append('request count: %s' % k)
    for k in roster_keys:
        if k not in seen: reasons.append('missing: %s' % k)
    return reasons, seen


def main():
    roster = json.load(open(sys.argv[1]))['jobs']
    if '--quick' in sys.argv:
        cells = {json.loads(l)['id']: json.loads(l) for l in open(sys.argv[sys.argv.index('--quick') + 1])}
        roster = [k for k in roster if cells[k.split('|')[0]]['quick']]
    reasons, _ = verify(set(roster), open(sys.argv[2]).read().splitlines())
    print('VERIFY\t%s\t%d reasons' % ('PASS' if not reasons else 'FAIL', len(reasons)))
    for r in reasons[:50]: print('REASON\t' + r)
    sys.exit(0 if not reasons else 1)


if __name__ == '__main__':
    main()

"""RLT-RL-004B plan: axis inputs, job roster and exhaustive-domain specifications (Amendment 002, B-10 to B-12).
usage: python3 -I -B plan4b.py OUTDIR
Deterministic: one random.Random(20261229) stream, drawn in the order of the frozen axis cell list
(plan/baseline_roster.json); a series (B3, B4) draws its largest cell's data at its first cell, smaller cells take
prefixes. Writes OUTDIR/{inputs.jsonl, roster.json, exhaustive.json}."""
import json, math, os, random, sys

HERE = os.path.dirname(os.path.abspath(__file__))
B4 = os.path.dirname(HERE)
BASELINE = ['RL', 'RL-R', 'CD-B', 'CD-MD', 'CD-MC', 'IT-F:streaming', 'IT-F:retaining', 'IT-N:streaming', 'IT-N:retaining']
NEW = ['R-INT', 'R-RED', 'R-KER', 'R-W', 'R-ANS']
APPLIES = {'R-INT': {'T-1', 'T-2', 'T-3', 'T-5'}, 'R-RED': {'T-1', 'T-2', 'T-3', 'T-5'}, 'R-KER': {'T-1', 'T-3'},
           'R-W': {'T-1', 'T-3', 'T-5'}, 'R-ANS': {'T-1', 'T-3'}}


def vec(rng, M, b):
    return [rng.randrange(-2 ** (b - 1), 2 ** (b - 1)) for _ in range(M)]


def parse(cid):
    p = cid.split(':'); return p[0], p[1:]


def quick(c):
    a = c['axis']; M = c['M']; ks = [k for _, k in c['req']]
    if a == 'B1': return M <= 16
    if a == 'B2': return M in (6, 8) and max(ks) <= 233
    if a in ('B3', 'B4'): return M == 6
    if a == 'B5': return M in (6, 8) and c['b'] <= 16
    return False


def build_cells(ids):
    rng = random.Random(20261229)
    series = {}; cells = []
    for order, cid in enumerate(ids):
        ax, parts = parse(cid)
        c = {'id': cid, 'axis': ax, 'Q': 1, 'sites': None, 'order': order}
        if ax == 'B1':
            kf, M = parts[0][2:], int(parts[1][1:])
            k = {'1': 1, '3': 3, 'M': M, '2M': 2 * M}[kf]
            c.update(M=M, b=4, V=[vec(rng, M, 4)], req=[[0, k]], task='T-1', regime='S', series='B1:k=%s' % kf, sorder=M)
        elif ax == 'B2':
            M, k = int(parts[0][1:]), int(parts[1][1:])
            c.update(M=M, b=4, V=[vec(rng, M, 4)], req=[[0, k]], task='T-1', regime='S', series='B2:M%d' % M, sorder=k)
        elif ax == 'B3':
            M, shape, R = int(parts[0][1:]), parts[1], int(parts[2][1:])
            sk = 'B3:M%d:%s' % (M, shape)
            if sk not in series:
                V = vec(rng, M, 4)
                if shape == 'T-2':
                    series[sk] = {'V': V, 'req': [[0, r] for r in range(64)], 'sites': None}
                else:
                    s = -(-M // 4)
                    series[sk] = {'V': V, 'req': [[0, M] for _ in range(64)], 'sites': [sorted(rng.sample(range(M), s)) for _ in range(64)]}
            d = series[sk]
            c.update(M=M, b=4, V=[d['V']], req=d['req'][:R], sites=(d['sites'][:R] if d['sites'] else None),
                     task=shape, regime='RR', series=sk, sorder=R)
        elif ax == 'B4':
            M, N = int(parts[0][1:]), int(parts[1][1:])
            sk = 'B4:M%d' % M
            if sk not in series:
                series[sk] = {'V': [vec(rng, M, 4) for _ in range(64)]}
            c.update(M=M, b=4, V=series[sk]['V'][:N], req=[[n, M] for n in range(N)], task='T-3', regime='PP', series=sk, sorder=N)
        elif ax == 'B5':
            M, k, b = int(parts[0][1:]), int(parts[1][1:]), int(parts[2][1:])
            c.update(M=M, b=b, V=[vec(rng, M, b)], req=[[0, k]], task='T-1', regime='S', series='B5:M%d:k%d' % (M, k), sorder=b)
        c['quick'] = quick(c)
        cells.append(c)
    return cells


def applicable(c, m):
    if m in BASELINE: return True
    if c['task'] not in APPLIES[m]: return False
    if m == 'R-KER': return c['M'] % 4 == 0 and all(k >= 1 for _, k in c['req'])
    return True


def exhaustive():
    out = []
    def add(dom, task, M, ks, lo, hi, Qs=(1,), quick=True):
        for k in ks:
            out.append({'id': '%s:M%d:k%s' % (dom, M, k if not isinstance(k, list) else 'all'), 'domain': dom, 'task': task, 'M': M,
                        'k': k, 'lo': lo, 'hi': hi, 'Q': list(Qs), 'cases': (hi - lo + 1) ** M * len(Qs) * (len(k) if isinstance(k, list) else 1),
                        'quick': quick})
    for M in range(3, 9):
        add('X-A', 'T-1', M, sorted({0, 1, 2, 3, M}), 0, 2, quick=M <= 6)
    add('X-B', 'T-1', 12, [0, 1, 3], 0, 1, quick=False)
    for M in (4, 8):
        add('X-C', 'T-1', M, [1, 2], -2, 1, quick=M == 4)
    add('X-D', 'T-6', 6, [[0, 1, 2, 3]], 0, 2)
    for M in (3, 4):
        add('X-F', 'T-4', M, [1, 2], 0, 2, Qs=(1, 2, 3, 4))
    add('X-P4', 'T-1', 4, [1], 0, 1)
    return out


def main():
    od = sys.argv[1]; os.makedirs(od, exist_ok=True)
    ids = json.load(open(os.path.join(B4, 'plan', 'baseline_roster.json')))['axis_cells']['cells']
    cells = build_cells(ids)
    with open(os.path.join(od, 'inputs.jsonl'), 'w') as f:
        for c in cells: f.write(json.dumps(c, sort_keys=True) + '\n')
    jobs = []
    for c in cells:
        for m in BASELINE + NEW:
            for mode in ('model', 'measured'):
                jobs.append('%s|%s|%s' % (c['id'], m, mode if applicable(c, m) else 'NOT_APPLICABLE:' + mode))
        jobs.append('%s|O-3|oracle' % c['id'])
    json.dump({'cells': len(cells), 'jobs': jobs}, open(os.path.join(od, 'roster.json'), 'w'), indent=0, sort_keys=True)
    open(os.path.join(od, 'roster.json'), 'a').write('\n')
    json.dump(exhaustive(), open(os.path.join(od, 'exhaustive.json'), 'w'), indent=0, sort_keys=True)
    open(os.path.join(od, 'exhaustive.json'), 'a').write('\n')
    print(len(cells), 'cells', len(jobs), 'jobs', sum(1 for j in jobs if 'NOT_APPLICABLE' not in j), 'applicable')


if __name__ == '__main__':
    main()

"""RLT-RL-004B derivation graphs (E-7: H-18', H-20, H-22, H-22'; controls P-6, N-4, N-13, N-14, N-15).
usage: python3 -I -B graphs4b.py run PLANDIR OUTDIR [--quick]
       python3 -I -B graphs4b.py cell CELL.json OUT.json       (internal)
A graph is a list of nodes (id, rule, inputs). Roots have rule 'root' and a schema kind: sigma, header or instance.
The registered extractor builds, for one T-1 cell, the scalar derivation graphs of RL (path weights folded by
residue, then weighted sums), CD-B (binomial chain, then weighted sums), CD-MC (circulant square-and-multiply, then
weighted sums) and IT-N streaming (stage-by-stage numerators). The checker sorts a graph topologically (Kahn) and
rejects any cycle; the evaluator computes each node once in that order; the schema check requires the roots to be
exactly sigma, one atomic root per task parameter, and one atomic root per instance coordinate."""
import json, os, random, resource, signal, subprocess, sys, tempfile, time
sys.dont_write_bytecode = True
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
if hasattr(sys, 'set_int_max_str_digits'): sys.set_int_max_str_digits(0)
CPU_S, AS_BYTES, WALL_S = 120, 2 * 1024 ** 3, 300
SIGMA0 = 1


class G:
    def __init__(self): self.nodes = []
    def add(self, rule, inputs=(), kind=None, arg=None):
        self.nodes.append({'id': len(self.nodes), 'rule': rule, 'in': list(inputs), 'kind': kind, 'arg': arg}); return len(self.nodes) - 1


def toposort(nodes):
    """Kahn's algorithm. Returns (order, None) or (None, nodes left on a cycle)."""
    n = len(nodes); indeg = [0] * n; out = [[] for _ in range(n)]
    for nd in nodes:
        for i in nd['in']: indeg[nd['id']] += 1; out[i].append(nd['id'])
    q = [i for i in range(n) if indeg[i] == 0]; order = []
    while q:
        i = q.pop(); order.append(i)
        for j in out[i]:
            indeg[j] -= 1
            if indeg[j] == 0: q.append(j)
    if len(order) != n: return None, [i for i in range(n) if indeg[i] > 0][:10]
    return order, None


def evaluate(nodes, roots):
    order, cyc = toposort(nodes)
    if order is None: return None, 'CYCLE'
    val = [None] * len(nodes)
    for i in order:
        nd = nodes[i]; a = [val[j] for j in nd['in']]; r = nd['rule']
        if r == 'root': v = roots[(nd['kind'], nd['arg'])]
        elif r == 'const': v = nd['arg']
        elif r == 'add': v = a[0] + a[1]
        elif r == 'mul': v = a[0] * a[1]
        elif r == 'pow': v = a[0] ** a[1]
        elif r == 'frac': v = Fraction(a[0], a[1])
        elif r == 'binstep': v = a[0] * (a[1] - nd['arg']) // (nd['arg'] + 1)
        elif r == 'dot': v = sum(x * y for x, y in zip(a[:len(a) // 2], a[len(a) // 2:]))
        elif r == 'positions': v = [a[1] * i + a[2] for i in range(a[0])]
        elif r == 'length': v = len(a[0]) if isinstance(a[0], list) else a[0]
        elif r == 'copy': v = a[0]
        elif r == 'list': v = list(a)
        elif r == 'eq': v = a[0] == a[1]
        elif r == 'tag': v = Fraction(a[0])
        elif r == 'kconst': v = nd['arg']
        else: raise ValueError(r)
        val[i] = v
    return val, None


def roots_common(g, M, V):
    s = g.add('root', kind='sigma', arg='sigma')
    hM = g.add('root', kind='header', arg='M'); hk = g.add('root', kind='header', arg='k'); hQ = g.add('root', kind='header', arg='Q')
    iv = [g.add('root', kind='instance', arg='V%d' % i) for i in range(M)]
    return s, hM, hk, hQ, iv


def den_nodes(g, s, hk, hQ):
    two = g.add('const', [s], arg=2)
    return g.add('mul', [g.add('pow', [two, hk]), hQ])


def graph_itn(M, k):
    g = G(); s, hM, hk, hQ, iv = roots_common(g, M, None)
    cur = iv
    for _ in range(k):
        cur = [g.add('add', [cur[(i - 1) % M], cur[(i + 1) % M]]) for i in range(M)]
    den = den_nodes(g, s, hk, hQ)
    outs = [g.add('frac', [cur[i], den]) for i in range(M)]
    return g, outs


def weighted(g, M, coef, iv, den, offs):
    """out_i = (sum_d coef_d * V_{(i + offs(d)) % M}) / den, as one dot node per site."""
    outs = []
    for i in range(M):
        cs = [c for c, _ in coef]; vs = [iv[(i + o) % M] for _, o in coef]
        outs.append(g.add('frac', [g.add('dot', cs + vs), den]))
    return outs


def graph_cdb(M, k):
    g = G(); s, hM, hk, hQ, iv = roots_common(g, M, None)
    b = [g.add('const', [s], arg=1)]
    for j in range(k): b.append(g.add('binstep', [b[-1], hk], arg=j))
    den = den_nodes(g, s, hk, hQ)
    return g, weighted(g, M, [(b[j], 2 * j - k) for j in range(k + 1)], iv, den, None)


def graph_cdmc(M, k):
    g = G(); s, hM, hk, hQ, iv = roots_common(g, M, None)
    z = g.add('const', [s], arg=0); one = g.add('const', [s], arg=1)
    base = [z] * M
    base[1] = one
    base[M - 1] = one
    r = [one] + [z] * (M - 1)
    def mul(a, c):
        return [g.add('dot', [a[i] for i in range(M)] + [c[(t - i) % M] for i in range(M)]) for t in range(M)]
    e = k
    while e > 0:
        if e % 2 == 1: r = mul(r, base)
        e //= 2
        if e > 0: base = mul(base, base)
    den = den_nodes(g, s, hk, hQ)
    return g, weighted(g, M, [(r[d], d) for d in range(M)], iv, den, None)


def graph_rl(M, k):
    """path_weights as the published loop folds them: c_d accumulates the binomials whose displacement is d mod M."""
    g = G(); s, hM, hk, hQ, iv = roots_common(g, M, None)
    b = [g.add('const', [s], arg=1)]
    for j in range(k): b.append(g.add('binstep', [b[-1], hk], arg=j))
    cd = []
    for d in range(M):
        acc = g.add('const', [s], arg=0)
        for j in range(k + 1):
            if (2 * j - k) % M == d: acc = g.add('add', [acc, b[j]])
        cd.append(acc)
    den = den_nodes(g, s, hk, hQ)
    return g, weighted(g, M, [(cd[d], d) for d in range(M)], iv, den, None)


GRAPHS = {'RL': graph_rl, 'CD-B': graph_cdb, 'CD-MC': graph_cdmc, 'IT-N:streaming': graph_itn}


def canon(xs): return ' '.join('%d/%d' % (x.numerator, x.denominator) for x in xs)


def roots_for(M, k, Q, V, sigma=SIGMA0):
    r = {('sigma', 'sigma'): sigma, ('header', 'M'): M, ('header', 'k'): k, ('header', 'Q'): Q}
    for i in range(M): r[('instance', 'V%d' % i)] = V[i]
    return r


def schema_check(nodes, M, task_params=('M', 'k', 'Q')):
    roots = [nd for nd in nodes if nd['rule'] == 'root']
    want = {('sigma', 'sigma')} | {('header', p) for p in task_params} | {('instance', 'V%d' % i) for i in range(M)}
    have = [(nd['kind'], nd['arg']) for nd in roots]
    return sorted(set(have)) == sorted(want) and len(have) == len(want)


def atomic(roots):
    return all(type(v) is int for v in roots.values())


def ancestors(nodes):
    anc = [None] * len(nodes); order, _ = toposort(nodes)
    for i in order:
        nd = nodes[i]
        anc[i] = {(nd['kind'], nd['arg'])} if nd['rule'] == 'root' else set().union(*[anc[j] for j in nd['in']]) if nd['in'] else set()
    return anc


# ---------------- H-22 / H-22': the heat boundary's derivation from schema roots ----------------
def boundary_graph(M):
    g = G(); s, hM, hk, hQ, iv = roots_common(g, M, None)
    two = g.add('const', [s], arg=2); one = g.add('const', [s], arg=1)
    half = g.add('frac', [one, two])
    P = g.add('positions', [hM, two, one])
    Mlen = g.add('length', [g.add('list', iv)])
    Vt = [g.add('tag', [v]) for v in iv]
    comp = {'M': g.add('copy', [hM]), 'P': P, 'V': g.add('list', Vt), 'Q': g.add('copy', [hQ]), 'k': g.add('copy', [hk])}
    return g, comp, {'two': two, 'one': one, 'half': half, 'M_from_len_V': Mlen}


def h22(cells_X):
    """cells_X: list of (M, k, Q, [V...]) over the registered instances used for the invariance check. sigma-closure
    values are compared across every task (every M) and instance, keyed by the node's rule and argument."""
    out = {}; glob = {}
    for M in sorted({c[0] for c in cells_X}):
        g, comp, aux = boundary_graph(M)
        order, cyc = toposort(g.nodes)
        anc = ancestors(g.nodes)
        sig_only = [i for i in range(len(g.nodes)) if anc[i] and anc[i] <= {('sigma', 'sigma')}]
        insts = [(k, Q, V) for (MM, k, Q, Vs) in cells_X if MM == M for V in Vs]
        mism = 0; compvals = {nm: set() for nm in comp}
        for k, Q, V in insts:
            val, _ = evaluate(g.nodes, roots_for(M, k, Q, V))
            for i in sig_only: glob.setdefault('%s:%s' % (g.nodes[i]['rule'], g.nodes[i]['arg']), set()).add(repr(val[i]))
            for nm, i in comp.items(): compvals[nm].add(repr(val[i]))
            if val[aux['M_from_len_V']] != M: mism += 1
        out[str(M)] = {'acyclic': order is not None, 'nodes': len(g.nodes), 'schema_ok': schema_check(g.nodes, M),
                       'sigma_closure_nodes': sorted('%s:%s' % (g.nodes[i]['rule'], g.nodes[i]['arg']) for i in sig_only),
                       'component_ancestors': {nm: sorted('%s:%s' % a for a in anc[i]) for nm, i in comp.items()},
                       'component_sigma_determined': {nm: anc[comp[nm]] <= {('sigma', 'sigma')} for nm in comp},
                       'component_distinct_values': {nm: len(v) for nm, v in compvals.items()}, 'M_equals_len_V_failures': mism,
                       'root_count': 1 + 3 + M, 'instances_checked': len(insts)}
    out['sigma_closure_invariant_across_tasks_and_instances'] = all(len(v) == 1 for v in glob.values())
    out['sigma_closure_values'] = {k: sorted(v) for k, v in glob.items()}
    return out


def packaging_controls():
    M = 4; insts = [(1, 1, [1, 0, 2, 0]), (1, 1, [0, 1, 1, 2]), (2, 1, [2, 2, 0, 1])]
    res = {}
    # N-13: sigma holds the tuple (M, k, Q, V)
    ok_atomic = all(atomic({('sigma', 'sigma'): (M, k, Q, tuple(V))}) for k, Q, V in insts)
    inv = len({repr((M, k, Q, tuple(V))) for k, Q, V in insts}) == 1
    res['N-13'] = {'atomicity_passes': ok_atomic, 'invariance_passes': inv, 'caught': (not ok_atomic) or (not inv)}
    # N-14: sigma holds one integer encoding (M, k, Q, V) in base 8
    enc = lambda k, Q, V: int(''.join(str(x) for x in [M, k, Q] + V), 8)
    ok_atomic = all(type(enc(k, Q, V)) is int for k, Q, V in insts)
    inv = len({enc(k, Q, V) for k, Q, V in insts}) == 1
    res['N-14'] = {'atomicity_passes': ok_atomic, 'invariance_passes': inv, 'caught': (not ok_atomic) or (not inv),
                   'caught_by': 'invariance' if not inv else None}
    # N-15: k supplied as a constant inside a rule instead of as a root
    g = G(); s = g.add('root', kind='sigma', arg='sigma'); hM = g.add('root', kind='header', arg='M'); hQ = g.add('root', kind='header', arg='Q')
    for i in range(M): g.add('root', kind='instance', arg='V%d' % i)
    g.add('kconst', [s], arg=1)
    res['N-15'] = {'schema_ok': schema_check(g.nodes, M), 'caught': not schema_check(g.nodes, M)}
    # N-4: P computed from M and M from P
    g = G(); a = g.add('positions', [1, 0, 0]); b = g.add('length', [0]); g.nodes[0]['in'] = [1, 1, 1]
    order, cyc = toposort(g.nodes)
    res['N-4'] = {'rejected': order is None, 'cycle_nodes': cyc}
    return res


def run_cell(c, o3bin):
    sys.path.insert(0, HERE); import child4b as CH
    M, Q = c['M'], c['Q']; V = c['V'][0]; k = c['req'][0][1]
    ref = CM_canon(CH.o3_table(o3bin, M, Q, [V], [[0, k]])[(0, k)])
    rec = {'cell': c['id'], 'graphs': {}}
    for nm, fn in GRAPHS.items():
        t0 = time.process_time()
        g, outs = fn(M, k)
        order, cyc = toposort(g.nodes)
        val, err = evaluate(g.nodes, roots_for(M, k, Q, V))
        s = canon([val[o] for o in outs]) if val else None
        rec['graphs'][nm] = {'nodes': len(g.nodes), 'edges': sum(len(n['in']) for n in g.nodes), 'acyclic': order is not None,
                             'schema_ok': schema_check(g.nodes, M), 'agrees_with_O3': s == ref, 'cpu_s': round(time.process_time() - t0, 3)}
    return rec


def CM_canon(xs): return canon(xs)


def limits():
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_S, CPU_S + 5)); resource.setrlimit(resource.RLIMIT_AS, (AS_BYTES, AS_BYTES))


def main_run(plan, out, quick):
    import itertools
    sys.path.insert(0, HERE); import load4b as L
    os.makedirs(out, exist_ok=True); tmp = tempfile.mkdtemp(prefix='rlt004b-g-')
    o3bin = os.path.join(tmp, 'o3'); subprocess.run(['gcc', '-O2', '-o', o3bin, L.a4_path('tools/o3.c'), '-lgmp'], check=True)
    cells = [json.loads(l) for l in open(os.path.join(plan, 'inputs.jsonl'))]
    cells = [c for c in cells if c['task'] == 'T-1' and (c['quick'] or not quick)]
    res = {'cells': []}
    for c in cells:
        cf = os.path.join(tmp, 'c.json'); of = os.path.join(tmp, 'o.json'); json.dump({'cell': c, 'o3': o3bin}, open(cf, 'w'))
        p = subprocess.Popen([sys.executable, '-I', '-B', os.path.abspath(__file__), 'cell', cf, of], stdout=subprocess.PIPE, stderr=subprocess.PIPE, preexec_fn=limits)
        try:
            _, err = p.communicate(timeout=WALL_S); rc = p.returncode
            r = json.load(open(of)) if rc == 0 else {'cell': c['id'], 'status': 'TIMEOUT' if rc in (-signal.SIGXCPU, -signal.SIGKILL) else 'ERROR', 'reason': err[-200:].decode(errors='replace')}
        except subprocess.TimeoutExpired:
            p.kill(); p.communicate(); r = {'cell': c['id'], 'status': 'TIMEOUT'}
        r.setdefault('status', 'OK'); res['cells'].append(r)
        sys.stderr.write('graph %s %s\n' % (c['id'], r['status']))
    # H-22: instances of X-A (every M 3..8, k in {0,1,2,3}, V in {0,1,2}^M) for the invariance check
    X = []
    for M in range(3, 9 if not quick else 7):
        for k in (0, 1, 2, 3):
            X.append((M, k, 1, [list(v) for v in itertools.product(range(3), repeat=M)]))
    res['H-22'] = h22(X)
    res['controls'] = packaging_controls()
    json.dump(res, open(os.path.join(out, 'graphs.json'), 'w'), sort_keys=True, indent=0)


if __name__ == '__main__':
    if sys.argv[1] == 'cell':
        j = json.load(open(sys.argv[2])); json.dump(run_cell(j['cell'], j['o3']), open(sys.argv[3], 'w'), sort_keys=True)
    else:
        main_run(sys.argv[2], sys.argv[3], '--quick' in sys.argv)

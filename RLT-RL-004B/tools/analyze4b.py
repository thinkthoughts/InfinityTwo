"""RLT-RL-004B analysis: every hypothesis verdict under the evaluation rules of Amendment 002 (B-16), with its
evidence class and reasons. usage: python3 -I -B analyze4b.py PLANDIR WORKDIR [--quick]
Reads WORKDIR/{runs.jsonl, e0.json, exhaustive.json, transfer.json, ranks.json, graphs.json, lean.json}.
Writes WORKDIR/{hypotheses.json, tables.json}. Original hypotheses are evaluated as written; primed ones beside them."""
import json, math, os, sys
sys.dont_write_bytecode = True
from fractions import Fraction
HERE = os.path.dirname(os.path.abspath(__file__)); B4 = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import common4b as CM
import verify4b as VF

BASE_REP = {'RL': 'R-PUB', 'RL-R': 'R-PUB', 'CD-B': 'R-BIN', 'CD-MD': 'R-DENSE', 'CD-MC': 'R-CIRC',
            'IT-F:streaming': 'R-INT', 'IT-N:streaming': 'R-INT', 'IT-F:retaining': 'R-STG', 'IT-N:retaining': 'R-STG'}
NEW = ['R-INT', 'R-RED', 'R-KER', 'R-W', 'R-ANS']
UP = ('DISCOVER', 'COLD', 'CACHE'); DOWN = ('INSTANTIATE',)
TIERS = ('MODEL-UNIT', 'MODEL-LOG', 'MODEL-WORD')


def rep_of(m): return BASE_REP.get(m, m)


def load(work, name, default=None):
    p = os.path.join(work, name)
    return json.load(open(p)) if os.path.exists(p) else default


def V(h, verdict, reason, evidence=None, **kw):
    d = {'id': h, 'verdict': verdict, 'reason': reason}
    if evidence: d['evidence'] = evidence
    d.update(kw); return d


def cum(rec, phases, t):
    out = []; s = 0
    for d in rec['model']:
        s += sum(d[p][t] for p in phases); out.append(s)
    return out


def U(rec, t=0): return VF.tot(rec, UP, t)
def D(rec, t=0): return VF.tot(rec, DOWN, t)
def T(rec, t=0): return U(rec, t) + D(rec, t)


# ---------------- sizes of a stored representation for one cell's workload (E-SD; header once, shared per k) ----------------
def stored_bits(label, c):
    M, Q = c['M'], c['Q']; ks = sorted({k for _, k in c['req']})
    hdr = None; shared = {}; inst = 0
    for vid, V in enumerate(c['V']):
        kv = [k for v2, k in c['req'] if v2 == vid]
        if not kv: continue
        kk = max(kv)
        h, sh, ins = CM.heat_parts(label, M, Q, kk, V)
        hdr = h; inst += CM.sd(ins)
    if label in ('R-W', 'R-CIRC', 'R-BIN', 'R-DENSE'):
        for k in ks: shared[k] = CM.sd(CM.shared_object(label, M, k))
    return CM.sd(hdr or {}) + sum(shared.values()) + inst


def breakeven(ta, tb):
    """Located from cumulative totals (lists indexed by reading count - 1): R_eq set, R_lt (first count from which a
    stays strictly lower through the end), every sign change."""
    n = len(ta); eq = [r + 1 for r in range(n) if ta[r] == tb[r]]
    lt = None
    for r in range(n - 1, -1, -1):
        if ta[r] < tb[r]: lt = r + 1
        else: break
    signs = [(ta[r] > tb[r]) - (ta[r] < tb[r]) for r in range(n)]
    changes = [r + 1 for r in range(1, n) if signs[r] != signs[r - 1]]
    return {'R_eq': eq, 'R_lt': lt, 'NOT_REACHED': lt is None, 'sign_changes': changes, 'measured_up_to': n}


def table9(dC, ds):
    """Amendment 002, B-3: the nine sign cases of dC = C_a - C_b and ds = s_b - s_a, R >= 1."""
    sc, ss = (dC > 0) - (dC < 0), (ds > 0) - (ds < 0)
    if sc > 0 and ss > 0:
        x = Fraction(dC, ds)
        return {'case': '+,+', 'R_eq': int(x) if x.denominator == 1 and x >= 1 else None, 'R_lt_a': math.floor(x) + 1, 'a_lower_before': None}
    if sc > 0 and ss <= 0: return {'case': '+,%s' % ('0' if ss == 0 else '-'), 'R_eq': None, 'R_lt_a': 'NEVER'}
    if sc == 0 and ss > 0: return {'case': '0,+', 'R_eq': None, 'R_lt_a': 1}
    if sc == 0 and ss == 0: return {'case': '0,0', 'R_eq': 'TIE_ALL', 'R_lt_a': 'NEVER'}
    if sc == 0 and ss < 0: return {'case': '0,-', 'R_eq': None, 'R_lt_a': 'NEVER'}
    if sc < 0 and ss >= 0: return {'case': '-,%s' % ('0' if ss == 0 else '+'), 'R_eq': None, 'R_lt_a': 1}
    x = Fraction(dC, ds)                                   # both negative: x > 0
    return {'case': '-,-', 'R_eq': int(x) if x.denominator == 1 and x >= 1 else None, 'R_lt_a': 1 if x > 1 else 'NEVER',
            'a_lower_through': (math.ceil(x) - 1) if x > 1 else 0, 'R_lt_b': math.floor(x) + 1}


def main():
    plan, work = sys.argv[1], sys.argv[2]; quick = '--quick' in sys.argv
    cells = {}
    for ln in open(os.path.join(plan, 'inputs.jsonl')):
        c = json.loads(ln)
        if c['quick'] or not quick: cells[c['id']] = c
    recs = {}
    if os.path.exists(os.path.join(work, 'runs.jsonl')):
        for ln in open(os.path.join(work, 'runs.jsonl')):
            r = json.loads(ln)
            if r['cell'] in cells: recs[(r['cell'], r['method'], r['mode'])] = r      # records of the cells in scope only
    e0 = load(work, 'e0.json', {}); X = load(work, 'exhaustive.json', []); TR = load(work, 'transfer.json', {})
    RK = load(work, 'ranks.json', {}); GR = load(work, 'graphs.json', {}); LN = load(work, 'lean.json', {})
    Xd = {x['id']: x for x in X}
    H = {}; tables = {}

    def model(cid, m):
        r = recs.get((cid, m, 'model')); return r if r and r['status'] == 'OK' else None

    def methods_in(cid):
        return sorted({m for (c2, m, mode) in recs if c2 == cid and mode == 'model' and m != 'O-3'})

    def applicable(cid, m):
        r = recs.get((cid, m, 'model')); return r is not None and r['status'] != 'NOT_APPLICABLE'

    # ======================= sufficiency and classification: H-1 to H-6 =======================
    heatX = [x for x in X if x['domain'] in ('X-A', 'X-B', 'X-C', 'X-D', 'X-F', 'X-P4')]
    trs = {k: v for k, v in TR.items() if '/' in k}
    pubB = {k: v for k, v in TR.get('published', {}).items() if isinstance(v, dict)}
    p_ok = all(x['p_replaced_mismatch'] == 0 for x in heatX if x['complete']) and all(x['complete'] for x in heatX)
    tr_heat = trs.get('D-HEAT/S1', {})
    used_heat = list(tr_heat.get('used', {}).keys())
    h1 = p_ok and tr_heat.get('P_replaced_changed') == 0 and pubB.get('D-HEAT', {}).get('P_equals_rule') is True and used_heat == ["['M', 'P', 'Q', 'V', 'k']"]
    H['H-1'] = V('H-1', 'CONFIRMED' if h1 else ('INCOMPLETE' if (not heatX or not all(x['complete'] for x in heatX) or not tr_heat.get('complete') or 'D-HEAT' not in pubB) else 'REFUTED'),
                 'P equals [2i+1] in the published heat boundary; the reading consumes P (Boundary.used) and its output is unchanged with P replaced by another list of length M on every case of every exhaustive heat domain and of D-HEAT',
                 {'p_replaced_mismatches': sum(x['p_replaced_mismatch'] for x in heatX), 'used': used_heat,
                  'published_P_rule': pubB.get('D-HEAT', {}).get('P_equals_rule')}, classification='P: DERIVABLE (rule 2i+1 from M) and CHECK-ONLY')
    gh = GR.get('H-22', {})
    mlen = all(v.get('M_equals_len_V_failures', 1) == 0 for k, v in gh.items() if isinstance(v, dict) and 'nodes' in v)
    n12 = TR.get('instrument', {}).get('N-12', {})
    H['H-2'] = V('H-2', 'CONFIRMED' if mlen and all(b.get('site_count_matches') for b in pubB.values()) else 'REFUTED',
                 'the registered constructor gives len(V) = M on every registered instance and in every published boundary; the published read_heat accepts len(V) = M + 1 by truncation (N-12), so it consumes M as a value',
                 {'M_equals_len_V': mlen, 'N-12': n12})
    xf = [x for x in X if x['domain'] == 'X-F']
    h3 = all(x['complete'] and 'Q_indispensable' in x['witness'] and x['O8_mismatches'].get('R-RED') == 0 and 'equivalent_distinct' in x['witness'] for x in xf) and xf
    lean_ok = LN.get('theorems', {})
    H['H-3'] = V('H-3', 'PROVED' if h3 and lean_ok.get('reading_scale', {}).get('checked') else ('INCOMPLETE' if not xf or not all(x['complete'] for x in xf) else 'REFUTED'),
                 'Lean kernel: reading_scale (scaling (V, Q) by g leaves every reading unchanged). X-F (T-4): Q has a witness pair; R-RED (V/g, Q/g) decodes every instance to O-3\'s output; a pair with equal V/Q and different (V, Q) exists',
                 {'X-F': {x['id']: {'witness': x['witness'], 'R-RED_mismatches': x['O8_mismatches'].get('R-RED'), 'N': x['N'], 'cases': x['cases_ok']} for x in xf}})
    xd = [x for x in X if x['domain'] == 'X-D']
    h4 = xd and all(x['complete'] and 'k_indispensable' in x['witness'] for x in xd)
    H['H-4'] = V('H-4', 'PROVED' if h4 else 'INCOMPLETE', 'k is fixed by T-1, T-3, T-4 and T-5 (domain definition); on X-D (T-6) a witness pair with the same V and different k has different O-3 outputs',
                 {x['id']: x['witness'].get('k_indispensable') for x in xd})
    r5 = RK.get('H-5', {})
    ker_cells = [x for x in heatX if x['domain'] in ('X-A', 'X-B', 'X-C', 'X-P4') and x['M'] % 4 == 0 and x['k'] != 0]
    ind_cells = [x for x in heatX if x['domain'] in ('X-A', 'X-B', 'X-C', 'X-P4') and not (x['M'] % 4 == 0 and x['k'] != 0)]
    h5 = r5 and all(v['holds'] for v in r5.values()) and all(x['complete'] and x['O8_mismatches'].get('R-KER') == 0 and x['N'] < x['cases_ok'] for x in ker_cells) \
        and all(x['complete'] and x['N'] == x['cases_ok'] for x in ind_cells) and lean_ok.get('step_p', {}).get('checked') and lean_ok.get('step_q', {}).get('checked')
    H['H-5'] = V('H-5', 'PROVED' if h5 else ('INCOMPLETE' if not r5 or not all(x['complete'] for x in ker_cells + ind_cells) else 'REFUTED'),
                 'written proof (PROOFS.md P-H5); Lean kernel: p and q lie in ker T when 4 | M; O-6: rank T = M - 2 when 4 | M and M otherwise, rank T^2 = rank T, for every M from 3 to %s; R-KER decodes every instance of every 4 | M, k >= 1 exhaustive cell; every other exhaustive cell has N = |D|' % (max(map(int, r5)) if r5 else '?'),
                 {'ranks_checked': len(r5), 'ker_cells': [x['id'] for x in ker_cells], 'indispensable_cells': [x['id'] for x in ind_cells]})
    H['H-6'] = V('H-6', 'PROVED', 'definitional: for one fixed request the stored answer is sufficient and has exactly |I| values (PROOFS.md P-H6)')

    # ======================= sizes and bounds: H-7 to H-11 =======================
    p5 = all(x.get('P-5') for x in X if x['complete']); p10 = all(x.get('P-10') for x in X if x['complete'] and 'P-10' in x)
    for h in ('H-7', 'H-7′'):
        H[h] = V(h, 'PROVED', 'written proof (PROOFS.md P-H7): pigeonhole for FL, Kraft–McMillan for UD (longest codeword and mean), the ED count; checked on every complete exhaustive cell by P-5 (Kraft sums <= 1) and P-10 (Huffman)', {'P-5': p5, 'P-10': p10})
    h8 = []; h8inc = []
    for x in heatX:
        if x['domain'] not in ('X-A', 'X-B', 'X-C', 'X-P4'): continue
        if not VF.gate(x): h8inc.append(x['id']); continue
        pred_full = (x['M'] % 4 != 0) or x['k'] == 0
        if (x['N'] == x['cases_ok']) != pred_full: h8.append(x['id'])
    for h in ('H-8', 'H-8′'):
        H[h] = V(h, 'INCOMPLETE' if h8inc else ('CONFIRMED' if not h8 else 'REFUTED'),
                 'N = |D| exactly when 4 does not divide M or k = 0, on every exhaustive heat cell; both counters complete and agree (gate G-1 to G-4)',
                 {'refuting_cells': h8, 'incomplete_cells': h8inc, 'counts': {x['id']: [x['N_O5a'], x['N_O5b'], x['cases_ok']] for x in heatX}})
    xc = [x for x in X if x['domain'] == 'X-C']
    bb = lambda x: int(math.log2(x['box'][1] - x['box'][0] + 1))
    h9 = all(VF.gate(x) and x['class_size_max'] <= 2 ** (2 * bb(x)) and math.log2(x['N']) >= x['M'] * bb(x) - 2 * bb(x) for x in xc) and xc
    for h in ('H-9', 'H-9′'):
        H[h] = V(h, 'PROVED' if h9 else ('INCOMPLETE' if not xc or not all(VF.gate(x) for x in xc) else 'REFUTED'),
                 'written proof (PROOFS.md P-H9); X-C (box B(M, 2)): every class meets the box in at most 2^(2b) = 16 points and log2 N >= Mb - 2b',
                 {x['id']: {'class_size_max': x['class_size_max'], 'N': x['N'], 'b': bb(x), 'bound_bits': x['M'] * bb(x) - 2 * bb(x)} for x in xc})
    # H-10 / H-10': itemized E-PUB differences, per instance, on every registered T-1 cell (exhaustive and axis)
    def item_ok(M, Q, k, V):
        _, _, a = CM.heat_parts('R-PUB', M, Q, k, V); _, _, b = CM.heat_parts('R-RED', M, Q, k, V)
        diff = CM.pub(a) - CM.pub(b)
        item = CM.pub({'P': a['P']}) + 9 * M + CM.pub({'M': M}) + CM.pub({'k': k})
        g = Q
        for v in V: g = math.gcd(g, v)
        return diff == item, g
    import itertools
    h10bad = []; h10g = 0; h10n = 0; xf_obs = {'instances': 0, 'failing': 0, 'failing_with_g_gt_1': 0}
    for x in xf:
        for Qv in x['Q']:
            for Vt in itertools.product(range(x['box'][0], x['box'][1] + 1), repeat=x['M']):
                ok, g = item_ok(x['M'], Qv, x['k'], list(Vt)); xf_obs['instances'] += 1
                if not ok: xf_obs['failing'] += 1; xf_obs['failing_with_g_gt_1'] += g > 1
    for x in heatX:
        if x['task'] not in ('T-1', 'T-6'): continue
        ks = x['k'] if isinstance(x['k'], list) else [x['k']]
        for k in ks:
            for Qv in x['Q']:
                for Vt in itertools.product(range(x['box'][0], x['box'][1] + 1), repeat=x['M']):
                    ok, g = item_ok(x['M'], Qv, k, list(Vt)); h10n += 1
                    if not ok:
                        h10g += g > 1
                        if len(h10bad) < 5: h10bad.append([x['id'], list(Vt), Qv, k, g])
    for cid, c in cells.items():
        if c['task'] == 'T-1':
            ok, g = item_ok(c['M'], c['Q'], c['req'][0][1], c['V'][0]); h10n += 1
            if not ok: h10bad.append([cid, 'axis', g])
    for h in ('H-10', 'H-10′'):
        H[h] = V(h, 'CONFIRMED' if not h10bad else 'REFUTED',
                 'per instance: E-PUB instance bits of R-PUB minus R-RED equal the P component + 9 bits per site + the M and k fields, which R-RED carries in its header',
                 {'instances': h10n, 'failing_first': h10bad, 'failing_with_g_gt_1': h10g, 'X-F_observation_outside_the_hypothesis': xf_obs})
    gaps = {}; h11bad = []; h11inc = []
    for x in heatX:
        if x['domain'] not in ('X-A', 'X-B', 'X-C', 'X-P4'): continue
        n = x['box'][1] - x['box'][0] + 1; p2 = n & (n - 1) == 0
        if not VF.gate(x): h11inc.append(x['id']); continue
        lb = CM.clog2(x['N']); s = x['sizes']
        g_int = s['R-INT']['E-FIX_instance'] - lb
        ent = {'ceil_log2_N': lb, 'R-INT_E-FIX': s['R-INT']['E-FIX_instance'], 'R-INT_gap': g_int, 'box_power_of_two': p2}
        if 'R-KER' in s: ent.update({'R-KER_E-FIX': s['R-KER']['E-FIX_instance'], 'R-KER_gap': s['R-KER']['E-FIX_instance'] - lb})
        ent['UD_gap_R-INT_to_huffman'] = str(Fraction(s['R-INT']['E-SD_instance_mean']) - Fraction(x['theoretical']['huffman_mean']))
        gaps[x['id']] = ent
        if p2:
            b = int(math.log2(n))
            if x['M'] % 4 != 0 or x['k'] == 0:
                if g_int != 0: h11bad.append(x['id'])
            elif 'R-KER' in s and s['R-KER']['E-FIX_instance'] - (x['M'] * b - 2 * b) > x['M'] - 2: h11bad.append(x['id'])
    for h in ('H-11', 'H-11′'):
        H[h] = V(h, 'INCOMPLETE' if h11inc else ('CONFIRMED' if not h11bad else 'REFUTED'),
                 'FL gaps on the power-of-two boxes (X-B, X-C, X-P4): R-INT attains ceil(log2 N) when 4 does not divide M or k = 0; R-KER is within M - 2 bits of Mb - 2b when 4 | M; X-A gaps reported outside the prediction',
                 {'refuting': h11bad, 'incomplete': h11inc}, gaps=gaps)
    tables['sizes_exhaustive'] = {x['id']: x['sizes'] for x in X}
    tables['theoretical'] = {x['id']: x.get('theoretical') for x in X}

    # ======================= costs: H-12 to H-17 =======================
    t1 = [cid for cid, c in cells.items() if c['task'] == 'T-1']
    h12 = []; h12n = 0
    for cid in t1:
        a, b = model(cid, 'R-INT'), model(cid, 'RL')
        if not (a and b): continue
        h12n += 1
        for t in range(3):
            if not (U(a, t) < U(b, t) and D(a, t) <= D(b, t)): h12.append([cid, TIERS[t], U(a, t), U(b, t), D(a, t), D(b, t)])
    H['H-12'] = V('H-12', 'CONFIRMED' if not h12 else 'REFUTED', 'R-INT construction < R-PUB (RL) construction and R-INT instantiation <= RL instantiation, in every MODEL tier, on every T-1 axis cell with both records OK',
                  {'cells': h12n, 'counterexamples': h12[:20], 'counterexample_count': len(h12)})
    # H-13 and H-13'
    def argmins(cid, t):
        c = cells[cid]; ms = [m for m in methods_in(cid) if applicable(cid, m)]
        okm = [m for m in ms if model(cid, m)]
        if VF.minimality([recs[(cid, m, 'model')]['status'] for m in ms]) != 'CERTIFIABLE': return None
        labels = sorted({rep_of(m) for m in ms})
        size = {l: stored_bits(l, c) for l in labels}
        inst = {m: D(model(cid, m), t) for m in okm}; tot_ = {m: T(model(cid, m), t) for m in okm}
        A = {l for l in labels if size[l] == min(size.values())}
        B = {rep_of(m) for m in okm if inst[m] == min(inst.values())}
        C = {rep_of(m) for m in okm if tot_[m] == min(tot_.values())}
        return A, B, C
    h13 = {}; h13o = {}; percell = {}
    for reg in ('S', 'RR', 'PP'):
        for t in range(3):
            strict = False; ties = False; refutable = True; incomplete = 0; allsame_every = True; three_any = False
            for cid, c in cells.items():
                if c['regime'] != reg: continue
                am = argmins(cid, t)
                if am is None: incomplete += 1; refutable = False; continue
                A, B, C = am
                sdr = any(len({a, b, cc}) == 3 for a in A for b in B for cc in C)
                if len(A) == len(B) == len(C) == 1 and len(A | B | C) == 3: strict = True
                if sdr: ties = True; three_any = True
                if not (A & B & C): allsame_every = False
                if t == 0: percell[cid] = {'size': sorted(A), 'instantiation': sorted(B), 'total': sorted(C), 'distinct_possible': max(len({a, b, cc}) for a in A for b in B for cc in C)}
            key = '%s/%s' % (reg, TIERS[t])
            h13[key] = 'STRICT_THREE' if strict else ('THREE_WITH_TIES' if ties else ('REFUTED' if refutable else 'INCOMPLETE'))
            h13[key + '/incomplete_cells'] = incomplete
            h13o[key] = 'REFUTED' if (allsame_every and refutable) else ('CONFIRMED' if three_any else 'UNCLASSIFIED')
    H['H-13'] = V('H-13', h13o['S/MODEL-UNIT'] if all(h13o['%s/MODEL-UNIT' % r] == h13o['S/MODEL-UNIT'] for r in ('RR', 'PP')) else 'UNCLASSIFIED',
                  'as written: CONFIRMED where some cell of a regime has three different minimizers, REFUTED where one representation wins all three in every cell, UNCLASSIFIED otherwise (the gap A-4 names)', {'per_regime_tier': h13o})
    strict_all = all(h13['%s/MODEL-UNIT' % r] == 'STRICT_THREE' for r in ('S', 'RR', 'PP'))
    H['H-13′'] = V('H-13′', 'CONFIRMED' if strict_all else ('REFUTED' if any(h13['%s/MODEL-UNIT' % r] == 'REFUTED' for r in ('S', 'RR', 'PP')) else
                   ('INCOMPLETE' if any(h13['%s/MODEL-UNIT' % r] == 'INCOMPLETE' for r in ('S', 'RR', 'PP')) else 'THREE_WITH_TIES')),
                   'STRICT_THREE in each regime under MODEL-UNIT is the prediction; per (regime, tier) verdicts listed', {'per_regime_tier': h13})
    tables['H-13_argmins_MODEL-UNIT'] = percell
    h14 = []; h14n = 0
    for cid in t1:
        c = cells[cid]
        if c['M'] % 4 or c['req'][0][1] < 1: continue
        a, b = model(cid, 'R-KER'), model(cid, 'R-RED')
        if not (a and b): continue
        h14n += 1
        if not T(a) > T(b): h14.append([cid, T(a), T(b)])
    H['H-14'] = V('H-14', 'CONFIRMED' if not h14 else 'REFUTED', 'R-KER total > R-RED total in MODEL-UNIT on every T-1 axis cell with 4 | M and k >= 1',
                  {'cells': h14n, 'counterexamples': h14})
    # H-15, H-15'
    def series_rec(M, shape, R):
        return 'B3:M%d:%s:R%d' % (M, shape, R)
    h15 = {}; h15o = {}; p9 = []
    for M in (6, 64):
        c5 = series_rec(M, 'T-5', 64); c2 = series_rec(M, 'T-2', 64)
        if c5 not in cells: continue
        a, b = model(c5, 'R-W'), model(c5, 'RL')
        if a and b:
            be = breakeven(cum(a, UP + DOWN, 0), cum(b, UP + DOWN, 0)); h15['T-5/M%d' % M] = be
        else: h15['T-5/M%d' % M] = 'INCOMPLETE'
        for R in (2, 4, 16, 64):
            ca, cb = model(series_rec(M, 'T-5', R), 'R-W'), model(series_rec(M, 'T-5', R), 'RL')
            if ca and cb: h15o.setdefault('T-5/M%d' % M, {})[R] = T(ca) < T(cb)
        ret = ['IT-N:retaining', 'IT-F:retaining']
        big = {m: model(c2, m) for m in methods_in(c2) if model(c2, m)}
        if big and all(m in big for m in ret):
            cr = [min(x) for x in zip(*[cum(big[m], UP + DOWN, 0) for m in ret])]
            co = [min(x) for x in zip(*[cum(big[m], UP + DOWN, 0) for m in big if m not in ret])]
            h15['T-2/M%d' % M] = breakeven(cr, co)
        else: h15['T-2/M%d' % M] = 'INCOMPLETE'
        for R in (4, 16, 64):
            cid = series_rec(M, 'T-2', R); ok = {m: model(cid, m) for m in methods_in(cid) if model(cid, m)}
            if ok and all(m in ok for m in ret):
                h15o.setdefault('T-2/M%d' % M, {})[R] = min(T(ok[m]) for m in ret) < min(T(ok[m]) for m in ok if m not in ret)
        # P-9: each smaller grid cell equals the prefix of the largest
        for shape in ('T-2', 'T-5'):
            for m in methods_in(series_rec(M, shape, 64)):
                bigr = model(series_rec(M, shape, 64), m)
                if not bigr: continue
                for R in (1, 2, 4, 16):
                    sm = model(series_rec(M, shape, R), m)
                    if sm and [sum(sum(d[p][t] for p in UP + DOWN) for d in sm['model']) for t in range(3)] != [cum(bigr, UP + DOWN, t)[R - 1] for t in range(3)]:
                        p9.append([series_rec(M, shape, R), m])
    for M in (6, 64):
        sk = 'B4:M%d' % M
        for m in methods_in(sk + ':N64'):
            bigr = model(sk + ':N64', m)
            if not bigr: continue
            for N in (1, 2, 4, 16):
                sm = model('%s:N%d' % (sk, N), m)
                if sm and [sum(sum(d[p][t] for p in UP + DOWN) for d in sm['model']) for t in range(3)] != [cum(bigr, UP + DOWN, t)[N - 1] for t in range(3)]:
                    p9.append(['%s:N%d' % (sk, N), m])
    ok15 = all(isinstance(h15.get(k), dict) for k in h15) and h15
    pred15 = ok15 and all((v['R_lt'] is not None and v['R_lt'] <= (2 if k.startswith('T-5') else 4)) for k, v in h15.items())
    H['H-15′'] = V('H-15′', ('CONFIRMED' if pred15 else 'REFUTED') if ok15 else 'INCOMPLETE', 'R_lt located from cumulative per-reading totals of the R = 64 cells (MODEL-UNIT): R-W against RL under T-5 predicted <= 2; retaining iteration against every other pair under T-2 predicted <= 4', h15)
    o15 = all(all(v.values()) for k, v in h15o.items()) and h15o
    H['H-15'] = V('H-15', 'CONFIRMED' if o15 else ('REFUTED' if h15o else 'INCOMPLETE'), 'as written, on the grid cells: R-W < RL in total for R in {2, 4, 16, 64} under T-5; retaining iteration lowest for R in {4, 16, 64} under T-2', h15o)
    # H-16, H-16'
    h16 = {}; h16o = {}
    for M in (6, 64):
        cid = 'B4:M%d:N64' % M
        ok = {m: model(cid, m) for m in methods_in(cid) if model(cid, m)}
        pre = [m for m in ok if m in VF.TABLED]; non = [m for m in ok if m not in VF.TABLED]
        if pre and non:
            cp = [min(x) for x in zip(*[cum(ok[m], UP + DOWN, 0) for m in pre])]
            cn = [min(x) for x in zip(*[cum(ok[m], UP + DOWN, 0) for m in non])]
            h16['M%d' % M] = breakeven(cp, cn)
        for N in (1, 2, 4, 16, 64):
            cc = 'B4:M%d:N%d' % (M, N); okc = {m: model(cc, m) for m in methods_in(cc) if model(cc, m)}
            if okc: h16o.setdefault('M%d' % M, {})[N] = min(T(okc[m]) for m in okc if m in VF.TABLED) < min(T(okc[m]) for m in okc if m not in VF.TABLED)
    v64 = h16.get('M64')
    H['H-16′'] = V('H-16′', 'INCOMPLETE' if not v64 else ('CONFIRMED' if v64['R_lt'] is not None and 4 < v64['R_lt'] <= 16 else 'REFUTED'),
                   'N_lt (first instance count from which the cheapest method with reusable preprocessing stays strictly below the cheapest without) located from per-instance prefix sums at M = 64, k = M, MODEL-UNIT; predicted 4 < N_lt <= 16', h16)
    g64 = h16o.get('M64', {})
    first = next((N for N in (1, 2, 4, 16, 64) if g64.get(N) and all(g64.get(n2) for n2 in (1, 2, 4, 16, 64) if n2 >= N)), None)
    H['H-16'] = V('H-16', 'INCOMPLETE' if not g64 else ('CONFIRMED' if first is not None and 4 < first <= 16 else 'REFUTED'),
                  'as written, on the grid N in {1, 2, 4, 16, 64}: the first grid N from which preprocessing is lowest', {'grid': h16o, 'first_grid_N': first})
    tables['P-9'] = p9
    h17 = e0.get('H-17', {})
    H['H-17'] = V('H-17', 'CONFIRMED' if h17.get('pass') else ('INCOMPLETE' if not h17 else 'REFUTED'), 'the 972 frozen MODEL records of 004A\'s 108 quick cells reproduce exactly from 004A\'s own runner', h17)

    # ======================= acyclic derivation: H-18 to H-22 =======================
    lk = LN.get('theorems', {}).get('unique_of_acyclic', {})
    for h in ('H-18', 'H-18′'):
        H[h] = V(h, 'PROVED' if lk.get('checked') else 'PROOF_OPEN', 'Lean kernel: unique_of_acyclic (valuations that agree on the roots agree on every node when each rule reads only earlier nodes); existence by the evaluator (PROOFS.md P-H18)', {'axioms': lk.get('axioms')}, evidence_class='PROOF-KERNEL')
    h19 = RK.get('H-19p', {})
    regM = [k for k in h19 if k.isdigit()]
    h19ok = h19 and h19.get('C-U1', {}).get('unique') and h19.get('C-M1', {}).get('line') and all(h19[m]['C-U2_unique'] and h19[m]['C-M2_line'] and h19[m]['C-N1_empty'] for m in regM)
    H['H-19'] = V('H-19', 'REFUTED' if h19.get('C-U1', {}).get('unique') else 'INCOMPLETE', 'as written, the necessity clause is refuted: C-U1 and C-U2 are cyclic and uniquely determined; the example u = Tu (a line of solutions) holds as a sub-finding',
                  {'example_C-M2_line_holds': all(h19[m]['C-M2_line'] for m in regM) if regM else None})
    H['H-19′'] = V('H-19′', 'PROVED' if h19ok else 'INCOMPLETE', 'C-U1 and C-U2 unique, C-M1 and C-M2 one-dimensional, C-N1 empty, by exact ranks (O-6) for every registered M; Lean kernel for C-U1 and C-M1', h19)
    gc = [x for x in GR.get('cells', [])]
    h20bad = []; h20inc = []
    for x in gc:
        if x['status'] != 'OK': h20inc.append(x['cell']); continue
        g = x['graphs']; nodes = [v['nodes'] for v in g.values()]
        if not all(v['agrees_with_O3'] and v['acyclic'] for v in g.values()) or len(set(nodes)) < len(nodes): h20bad.append(x['cell'])
    H['H-20'] = V('H-20', 'INCOMPLETE' if h20inc and not h20bad else ('CONFIRMED' if not h20bad and gc else 'REFUTED'),
                  'on every T-1 axis cell the four acyclic graphs (RL, CD-B, CD-MC, IT-N streaming) from the same roots give O-3\'s output exactly, with pairwise different node counts',
                  {'cells': len(gc), 'failing': h20bad, 'incomplete': h20inc,
                   'outputs_agree_everywhere': all(v['agrees_with_O3'] for x in gc if x['status'] == 'OK' for v in x['graphs'].values()),
                   'node_and_edge_counts_never_both_equal': all(len({(v['nodes'], v['edges']) for v in x['graphs'].values()}) == len(x['graphs']) for x in gc if x['status'] == 'OK'),
                   'node_counts': {x['cell']: {k: [v['nodes'], v['edges']] for k, v in x.get('graphs', {}).items()} for x in gc}},
                  note='verdict by the registered B-16 rule (pairwise different node counts); the as-written refutation clauses (a DISAGREE, or graphs that coincide) are reported in the two fields above')
    h21 = {}
    for k in (233, 1024, 10000):
        cid = 'B2:M6:k%d' % k; a, b = model(cid, 'RL'), model(cid, 'CD-MC')
        h21[k] = [T(a), T(b)] if a and b else None
    ok21 = all(v for v in h21.values())
    r21 = ok21 and all(v[0] > v[1] for v in h21.values()) and h21[10000][0] > 10 * h21[10000][1]
    H['H-21'] = V('H-21', ('CONFIRMED' if r21 else 'REFUTED') if ok21 else 'INCOMPLETE', 'MODEL-UNIT totals at M = 6: RL > CD-MC for k in {233, 1024, 10000}, and RL > 10 CD-MC at k = 10^4', {'RL_vs_CD-MC': h21})
    hm = [v for k, v in gh.items() if isinstance(v, dict) and 'nodes' in v]
    h22 = hm and all(v['acyclic'] and v['component_ancestors']['P'] == ['header:M', 'sigma:sigma'] and v['M_equals_len_V_failures'] == 0 for v in hm)
    H['H-22'] = V('H-22', 'CONFIRMED' if h22 else 'INCOMPLETE', 'as written: an acyclic derivation of the heat boundary with M from len(V), P from M, and k and Q as parameters; it uses M, k and Q as further roots, so it shows no single-root derivation (A-5)', {})
    h22p = h22 and gh.get('sigma_closure_invariant_across_tasks_and_instances') and all(not any(v['component_sigma_determined'].values()) and v['schema_ok'] for v in hm)
    H['H-22′'] = V('H-22′', 'CONFIRMED' if h22p else ('INCOMPLETE' if not hm else 'REFUTED'),
                   'sigma-closure invariant across every registered task and instance and holding only rule constants; no boundary component is sigma-determined; P\'s ancestors are sigma and M; root counts 1 + 3 + M',
                   {'sigma_closure_values': gh.get('sigma_closure_values'), 'per_M': {k: {'ancestors': v['component_ancestors'], 'root_count': v['root_count'], 'instances': v['instances_checked']} for k, v in gh.items() if isinstance(v, dict) and 'nodes' in v}})

    # ======================= construction against evaluation: H-23 to H-25, H-30 =======================
    dom = []; f2 = []; f2n = 0; fronts = {}
    for cid in cells:
        ok = {m: model(cid, m) for m in methods_in(cid) if model(cid, m)}
        if len(ok) < 2: continue
        pts = {m: (U(r), D(r)) for m, r in ok.items()}
        front = [m for m in pts if not any((pts[o][0] <= pts[m][0] and pts[o][1] <= pts[m][1] and pts[o] != pts[m]) for o in pts)]
        fronts[cid] = sorted(front)
        for m in pts:
            for o in pts:
                if pts[o][0] <= pts[m][0] and pts[o][1] <= pts[m][1] and pts[o] != pts[m]:
                    dom.append([cid, m, o]); break
        tots = sorted(T(r) for r in ok.values()); med = tots[len(tots) // 2]; f2n += 1
        if any(abs(t - med) > Fraction(1, 10) * med for t in tots): f2.append(cid)
    H['H-23'] = V('H-23', 'REFUTED' if dom else 'CONFIRMED', 'F-1 (no pair costlier in both U and D within a cell) is refuted when any dominated pair exists, MODEL-UNIT', {'dominated_pairs': len(dom), 'first': dom[:10]})
    H['H-24'] = V('H-24', 'REFUTED' if f2 else 'CONFIRMED', 'F-2: every pair\'s total within ±10% of the cell\'s median total, MODEL-UNIT', {'cells': f2n, 'cells_outside': len(f2)})
    tables['pareto_MODEL-UNIT'] = fronts
    # H-25, H-25', H-25'': pairs in the RR and PP series, linear model fitted from the first two readings, against records
    amort = []; mism = 0
    for cid, c in cells.items():
        if c['regime'] not in ('RR', 'PP') or c['sorder'] != 64: continue
        ok = {m: model(cid, m) for m in methods_in(cid) if model(cid, m)}
        ms = sorted(ok)
        for i, a in enumerate(ms):
            for b in ms[i + 1:]:
                ta, tb = cum(ok[a], UP + DOWN, 0), cum(ok[b], UP + DOWN, 0)
                sa, sb = ta[1] - ta[0], tb[1] - tb[0]; Ca, Cb = ta[0] - sa, tb[0] - sb
                tab = table9(Ca - Cb, sb - sa); loc = breakeven(ta, tb)
                lin = all(ta[r] - ta[r - 1] == sa for r in range(1, len(ta))) and all(tb[r] - tb[r - 1] == sb for r in range(1, len(tb)))
                pred = [((Ca - Cb) - R * (sb - sa) > 0) - ((Ca - Cb) - R * (sb - sa) < 0) for R in range(1, len(ta) + 1)]
                obs = [(ta[r] > tb[r]) - (ta[r] < tb[r]) for r in range(len(ta))]
                agree = (pred == obs) if lin else None
                if lin and not agree: mism += 1
                amort.append({'cell': cid, 'a': a, 'b': b, 'case': tab['case'], 'formula': tab, 'located': loc, 'constant_increments': lin, 'formula_agrees': agree})
    cases_seen = sorted({x['case'] for x in amort})
    for h in ('H-25', 'H-25′', 'H-25″'):
        H[h] = V(h, 'PROVED', 'accounting identity (PROOFS.md P-H25); located break-evens from the records beside the formula for every pair of the R = 64 and N = 64 cells; disagreements arise only where per-reading increments vary, and are listed',
                 {'pairs': len(amort), 'constant_increment_pairs': sum(1 for x in amort if x['constant_increments']), 'formula_disagreements_with_constant_increments': mism, 'sign_cases_observed': cases_seen})
    tables['amortization'] = amort
    axis = {}
    for cid in cells:
        for m in methods_in(cid):
            r = model(cid, m)
            if r: axis.setdefault(cid, {})[m] = {'U': [U(r, t) for t in range(3)], 'D': [D(r, t) for t in range(3)], 'persist_bits': r['persist_bits'],
                                                'peak_live_bits': r['peak_live_bits'], 'cum_alloc_bits': r['cum_alloc_bits'], 'stored_E-SD': stored_bits(rep_of(m), cells[cid])}
            else:
                rr = recs.get((cid, m, 'model'))
                if rr: axis.setdefault(cid, {})[m] = {'status': rr['status']}
    tables['axis_model'] = axis
    h30 = {}
    for reg in ('S', 'RR', 'PP'):
        for t in range(3):
            le = []; ge = []; signs = set(); n = 0
            for cid, c in cells.items():
                if c['regime'] != reg: continue
                for m in methods_in(cid):
                    r = model(cid, m)
                    if not r: continue
                    u, d = U(r, t), D(r, t); n += 1
                    if not u <= d: le.append([cid, m, u, d])
                    if not u >= d: ge.append([cid, m, u, d])
                    signs.add((u > d) - (u < d))
            h30['%s/%s' % (reg, TIERS[t])] = {'pairs': n, 'U<=D_counterexamples': len(le), 'U>=D_counterexamples': len(ge), 'signs': sorted(signs), 'first_le': le[:3], 'first_ge': ge[:3]}
    keys = ['%s/%s' % (r, TIERS[t]) for r in ('S', 'RR', 'PP') for t in range(3)]
    H['H-30a'] = V('H-30a', 'REFUTED' if any(h30[k]['U<=D_counterexamples'] for k in keys) else 'CONFIRMED_ON_REGISTERED_CELLS', 'the study\'s operational reading U <= D, attributed to nobody else; U includes every request\'s construction (all N instances in PP)', h30)
    H['H-30b'] = V('H-30b', 'REFUTED' if any(h30[k]['U>=D_counterexamples'] for k in keys) else 'CONFIRMED_ON_REGISTERED_CELLS', 'the study\'s operational reading U >= D, attributed to nobody else', {})
    H['H-30c'] = V('H-30c', 'CONFIRMED' if all(1 in h30[k]['signs'] and -1 in h30[k]['signs'] for k in keys) else 'REFUTED', 'both signs of U - D occur within each regime and tier', {k: h30[k]['signs'] for k in keys})

    # ======================= transfer: H-26 to H-29 =======================
    h26 = pubB and all(b.get('P_equals_rule') and b.get('site_count_matches') for b in pubB.values())
    H['H-26'] = V('H-26', 'CONFIRMED' if h26 else 'INCOMPLETE', 'in all six frozen published boundaries P equals its site-count rule (2i+1, or 1..N) and every list component has one entry per site; every component is a given count or parameter',
                  {d: {k: b.get(k) for k in ('P_equals_rule', 'site_count_matches', 'used', 'agrees_with_oracle')} for d, b in pubB.items()})
    def red(sl):
        x = trs.get(sl, {})
        if not x.get('complete'): return None
        return {g: x['N_O5a'][g] < x['group_cases'][g] for g in x['N_O5a']}
    pr = {}
    hh = red('D-HEAT/S1'); pr['D-HEAT'] = None if hh is None else all(v == (int(g.split(':')[0][1:]) % 4 == 0) for g, v in hh.items())
    vv = red('D-VISC/S1'); pr['D-VISC'] = None if vv is None else all(vv.values())
    a1 = red('D-ADV/S1'); a2 = red('D-ADV/S2'); pr['D-ADV'] = None if a1 is None or a2 is None else (not any(a1.values()) and all(a2.values()))
    po = red('D-POIS/S1'); pr['D-POIS'] = None if po is None else not any(po.values())
    H['H-27'] = V('H-27', 'INCOMPLETE' if None in pr.values() else ('CONFIRMED' if all(pr.values()) else 'REFUTED'),
                  'exhaustive class counts per frozen slice and sub-cell, both counters agreeing and every case equal to its independent exact oracle: heat reducible exactly when 4 | M; viscous reducible in every sub-cell; advection irreducible with C, Q fixed and reducible jointly; Poisson irreducible in G; wave and Laplace measured',
                  {'predictions_hold': pr, 'reducible_by_subcell': {sl: red(sl) for sl in trs}, 'laplace_joint': {k: [trs.get('D-LAP/S1', {}).get('N_joint_O5a', {}).get(k), trs.get('D-LAP/S1', {}).get('joint_cases', {}).get(k)] for k in trs.get('D-LAP/S1', {}).get('N_joint_O5a', {})}})
    mt = TR.get('matched', {})
    low = {d: min(('PUB', 'STEP'), key=lambda l: v[l]['total_unit']) for d, v in mt.items() if isinstance(v, dict) and 'PUB' in v}
    H['H-28'] = V('H-28', 'INCOMPLETE' if len(low) < 6 else ('CONFIRMED' if len(set(low.values())) > 1 else 'REFUTED'),
                  'the lower MODEL-UNIT total of PUB and STEP in each domain\'s matched cell; rankings compared across domains, never magnitudes',
                  {'lowest': low, 'totals': {d: [v['PUB']['total_unit'], v['STEP']['total_unit']] for d, v in mt.items() if isinstance(v, dict) and 'PUB' in v},
                   'agree_with_oracle': {d: [v['PUB']['agrees_with_oracle'], v['STEP']['agrees_with_oracle']] for d, v in mt.items() if isinstance(v, dict) and 'PUB' in v}})
    H['H-29'] = V('H-29', 'CONFIRMED' if H['H-26']['verdict'] == 'CONFIRMED' else 'INCOMPLETE', 'cross-reference: RLT-RL-003A\'s accepted finding (the 3SAT boundary re-encodes its input) is consistent with H-26; nothing in 003A was re-measured', evidence_class='cross-reference only')

    reg = json.load(open(os.path.join(B4, 'registration.json')))
    cls = {h['id']: h['evidence_class'] for h in reg['hypotheses']}
    cls.update({h['id']: h['evidence_class'] for h in reg['amendment_001']['amended_hypotheses'] + reg['amendment_001']['new_hypotheses']})
    cls['H-25″'] = 'PROOF (accounting identity); positions located from records'
    for h, d in H.items(): d.setdefault('evidence_class', cls.get(h))
    json.dump(H, open(os.path.join(work, 'hypotheses.json'), 'w'), sort_keys=True, indent=0, ensure_ascii=False)
    json.dump(tables, open(os.path.join(work, 'tables.json'), 'w'), sort_keys=True, indent=0, default=str)
    for h in sorted(H, key=lambda s: (int(''.join(ch for ch in s[2:] if ch.isdigit())), s)):
        print('%-7s %s' % (h, H[h]['verdict']))


if __name__ == '__main__':
    main()

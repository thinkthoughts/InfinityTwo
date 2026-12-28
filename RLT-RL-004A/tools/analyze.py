"""Cost analysis (registered in AMENDMENT-001 §6). Reads agreement.json first and fails closed unless its stage is
COMPLETE; compares costs only in CERTIFIED or AGREEMENT_ONLY cells, and only among runs whose output is the consensus.
usage: python3 -I -B analyze.py PLANDIR OUTDIR   (writes OUTDIR/hypotheses.json and OUTDIR/tables.json)
Tiers are never summed: every figure below is one tier. Phases are reported apart; 'total' is their sum in one tier."""
import json, math, os, sys
from fractions import Fraction
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import child as CH, load

TIERS = ('MODEL-UNIT', 'MODEL-LOG', 'MODEL-WORD')
PH = ('COLD', 'CACHE', 'INSTANTIATE')


def phase_tot(rec, t):
    i = TIERS.index(t); return {p: sum(r[p][i] for r in rec['model']) for p in PH}


def total(rec, t): return sum(phase_tot(rec, t).values())


def main():
    plan, out = sys.argv[1], sys.argv[2]
    ag = json.load(open(os.path.join(out, 'agreement.json')))
    if ag.get('stage') != 'COMPLETE':
        print('ANALYSIS\tREFUSED\tagreement stage is not COMPLETE'); sys.exit(1)
    cells = {}
    for ln in open(os.path.join(plan, 'inputs.jsonl')):
        c = json.loads(ln); cells[c['id']] = c
    runs = {}
    for ln in open(os.path.join(out, 'runs.jsonl')):
        r = json.loads(ln); runs[(r['cell'], r['method'], r['mode'])] = r
    ok_cells = {c for c, v in ag['cells'].items() if v['verdict'] in ('CERTIFIED', 'AGREEMENT_ONLY')}
    excluded = sorted(c for c, v in ag['cells'].items() if v['verdict'] not in ('CERTIFIED', 'AGREEMENT_ONLY'))

    def get(cid, m, mode='model'):
        if cid not in ok_cells: return None
        r = runs.get((cid, m, mode))
        if r and r['status'] == 'OK' and r['out_sha256'] == ag['cells'][cid]['consensus']: return r
        return None

    H = {}
    # ---- H-0, H-1, H-2: from the agreement stage
    pairs = []; rl_cdb_diff = []
    for cid in sorted(ag['cells']):
        hs = {m: {runs[(cid, m, md)]['out_sha256'] for md in ('measured', 'model')
                  if (cid, m, md) in runs and runs[(cid, m, md)]['status'] == 'OK'} for m in ('RL', 'CD-B')}
        if hs['RL'] and hs['CD-B']:
            pairs.append(cid)
            if hs['RL'] != hs['CD-B'] or len(hs['RL']) != 1: rl_cdb_diff.append(cid)
    H['H-0'] = {'verdict': 'CONFIRMED' if not rl_cdb_diff else 'REFUTED', 'cells_compared': len(pairs), 'differing': rl_cdb_diff}
    dis = sorted(c for c, v in ag['cells'].items() if v['verdict'] == 'DISAGREE')
    H['H-1'] = {'verdict': 'CONFIRMED' if not dis else 'REFUTED', 'disagree_cells': dis, 'tally': ag['tally']}
    orc = [c for c, v in ag['cells'].items() if v['oracles']]
    H['H-2'] = {'verdict': 'CONFIRMED' if all(ag['cells'][c]['verdict'] == 'CERTIFIED' for c in orc) else 'REFUTED',
                'oracle_cells': len(orc), 'not_certified': sorted(c for c in orc if ag['cells'][c]['verdict'] != 'CERTIFIED')}
    # ---- H-3: RL and RL-R
    bad = []; n3 = 0
    for cid in sorted(ok_cells):
        a, b = get(cid, 'RL'), get(cid, 'RL-R')
        if not (a and b): continue
        n3 += 1
        for r, (x, y) in enumerate(zip(a['model'], b['model'])):
            if x['INSTANTIATE'] != y['INSTANTIATE']: bad.append([cid, r, 'INSTANTIATE']); break
            if x['CACHE'] != [0, 0, 0] or y['COLD'] != [0, 0, 0]: bad.append([cid, r, 'phase']); break
        firsts = {}
        for r, (vid, k) in enumerate(cells[cid]['req']):
            firsts.setdefault(vid, r)
        for vid, r in firsts.items():
            if a['model'][r]['COLD'] != b['model'][r]['CACHE']: bad.append([cid, r, 'construction']); break
    H['H-3'] = {'verdict': ('CONFIRMED' if not bad else 'REFUTED') if n3 else 'NOT_MEASURED', 'cells': n3, 'exceptions': bad[:20]}
    # ---- H-4: construction is affine in M, and P is derivable
    pts = {}
    plain = load.build('measured')[0]
    p_ok = True
    for cid in sorted(ok_cells):
        c = cells[cid]
        if c.get('axis') != 'A-1': continue
        r = get(cid, 'RL')
        if r: pts.setdefault(c['M'], set()).add(tuple(phase_tot(r, t)['COLD'] for t in TIERS)[0])
        B = plain['rl_construct'](c['M'], c['V'][0], c['Q'], c['req'][0][1])
        p_ok &= dict.__getitem__(B, 'P') == [2 * i + 1 for i in range(c['M'])]
    ms = sorted(pts); vals = {m: sorted(pts[m]) for m in ms}
    one = all(len(v) == 1 for v in vals.values())
    aff = None
    if one and len(ms) >= 2:
        m0, m1 = ms[0], ms[-1]; a = Fraction(vals[m1][0] - vals[m0][0], m1 - m0); c0 = vals[m0][0] - a * m0
        aff = all(vals[m][0] == a * m + c0 for m in ms); coef = [str(a), str(c0)]
    H['H-4'] = {'verdict': ('CONFIRMED' if (aff and p_ok) else 'REFUTED') if ms else 'NOT_MEASURED',
                'cold_model_unit_by_M': {str(m): vals[m] for m in ms}, 'affine': aff, 'coefficients': coef if aff else None,
                'positions_derivable': p_ok}
    # ---- H-5: persistent size, registered encoding (AC-4)
    rows = []
    for cid in sorted(ok_cells):
        c = cells[cid]
        if c.get('R') != 1 or len(c['req']) != 1: continue
        a, b = get(cid, 'RL'), get(cid, 'IT-N:streaming')
        if not (a and b): continue
        M = c['M']; pbits = 8 + sum(CH.MT.ell(2 * i + 1) + 8 for i in range(M))
        ex = a['persist_bits'] - b['persist_bits']
        rows.append({'cell': cid, 'M': M, 'excess_bits': ex, 'P_component': pbits, 'remainder': ex - pbits,
                     'P_over_MlogM': round(pbits / (M * math.log2(M)), 4)})
    H['H-5'] = {'verdict': ('CONFIRMED' if all(r['remainder'] == 0 for r in rows) else 'REFUTED') if rows else 'NOT_MEASURED',
                'encoding': 'registered: Boundary(M, P, V as Fractions, Q, k), bits per AMENDMENT-001 §2.6',
                'all_excess_positive': all(r['excess_bits'] > 0 for r in rows), 'rows': rows}
    # ---- H-6: one reading, 3 <= k < M
    rows = []
    for cid in sorted(ok_cells):
        c = cells[cid]
        if c.get('R') != 1 or c.get('axis') not in ('A-1', 'A-2'): continue
        k = c['req'][0][1]
        if not (3 <= k < c['M']): continue
        a, b = get(cid, 'RL'), get(cid, 'IT-F:streaming')
        if not (a and b): continue
        u = (total(a, 'MODEL-UNIT'), total(b, 'MODEL-UNIT')); l = (total(a, 'MODEL-LOG'), total(b, 'MODEL-LOG'))
        rows.append({'cell': cid, 'M': c['M'], 'k': k, 'unit': u, 'log': l, 'margin_unit': round(u[1] / u[0], 4), 'margin_log': round(l[1] / l[0], 4)})
    au = [r for r in rows if r['unit'][0] >= r['unit'][1]]; al = [r for r in rows if r['log'][0] >= r['log'][1] or r['margin_log'] >= r['margin_unit']]
    H['H-6'] = {'verdict': ('CONFIRMED' if not au else 'REFUTED') if rows else 'NOT_MEASURED',
                'log_subverdict': ('CONFIRMED' if not al else 'REFUTED') if rows else 'NOT_MEASURED',
                'exceptions_unit': [r['cell'] for r in au], 'exceptions_log': [r['cell'] for r in al], 'rows': rows}
    # ---- H-7: M = 6, growing k
    rows = []
    for cid in sorted(ok_cells, key=lambda x: cells[x]['order']):
        c = cells[cid]
        if c.get('axis') != 'A-2' or c['M'] != 6: continue
        a, b = get(cid, 'RL'), get(cid, 'CD-MC')
        if a and b:
            rows.append({'k': c['req'][0][1], 'RL_unit': total(a, 'MODEL-UNIT'), 'CDMC_unit': total(b, 'MODEL-UNIT'),
                         'RL_log': total(a, 'MODEL-LOG'), 'CDMC_log': total(b, 'MODEL-LOG')})
    kstar = None
    for i, r in enumerate(rows):
        if all(x['CDMC_unit'] < x['RL_unit'] for x in rows[i:]): kstar = r['k']; break
    H['H-7'] = {'verdict': ('CONFIRMED' if kstar is not None and kstar <= 10000 else 'REFUTED') if rows else 'NOT_MEASURED',
                'k_star': kstar, 'log_ordering': 'reported, not judged', 'rows': rows}
    # ---- H-8: every stage requested (A-3 shape b)
    out8 = {}
    for M in (6, 64):
        for m in ('IT-F:retaining', 'IT-N:retaining'):
            rows = []
            for R in (1, 2, 4, 16, 64, 256):
                cid = 'A3:M%d:b:R%d' % (M, R); a, b = get(cid, 'RL'), get(cid, m)
                if a and b: rows.append({'R': R, 'RL_unit': total(a, 'MODEL-UNIT'), 'iter_unit': total(b, 'MODEL-UNIT')})
            rstar = None
            for i, r in enumerate(rows):
                if all(x['iter_unit'] < x['RL_unit'] for x in rows[i:]): rstar = r['R']; break
            out8['M%d:%s' % (M, m)] = {'R_star': rstar, 'holds': rstar is not None and rstar - 1 <= 4 * M, 'rows': rows}
    meas8 = [v for v in out8.values() if v['rows']]
    H['H-8'] = {'verdict': ('CONFIRMED' if all(v['holds'] for v in meas8) and len(meas8) == 4 else 'REFUTED') if meas8 else 'NOT_MEASURED', 'series': out8}
    # ---- H-9 as registered, and H-9' (AMENDMENT-001 §4)
    rows = []; ok9 = True; ok9p = True; n9 = 0
    for M in (6, 64):
        prev = None
        for R in (1, 2, 4, 16, 64, 256):
            cid = 'A3:M%d:a:R%d' % (M, R)
            r = {m: get(cid, m) for m in ('RL', 'RL-R', 'CD-B', 'CD-MD', 'CD-MC')}
            if not (r['RL'] and r['RL-R'] and r['CD-B']): continue
            n9 += 1
            t = {m: (total(x, 'MODEL-UNIT') if x else None) for m, x in r.items()}
            wcost = r['CD-B']['model'][0]['CACHE'][0]
            if R >= 2:
                ok9 &= abs(t['RL-R'] - t['CD-B']) <= 0.10 * t['CD-B'] and abs((t['RL'] - t['CD-B']) - (R - 1) * wcost) <= 0.10 * max(1, (R - 1) * wcost)
            for m in ('CD-B', 'CD-MD', 'CD-MC'):
                if r[m]:
                    cs = [x['CACHE'][0] for x in r[m]['model']]
                    ok9p &= cs[0] > 0 and all(v == 0 for v in cs[1:])
            for m in ('RL', 'RL-R'):
                per = [sum(x[p][0] for p in PH) for x in r[m]['model']]
                if m == 'RL-R': per = [x['INSTANTIATE'][0] for x in r[m]['model']]
                mean = sum(per) / len(per); ok9p &= all(abs(v - mean) <= 0.10 * mean for v in per)
            am = t['CD-B'] / R
            if prev is not None and R >= 2: ok9p &= am < prev
            prev = am if R >= 1 else prev
            rows.append({'cell': cid, 'R': R, 'total_unit': t, 'amortized_unit': {m: (v / R if v is not None else None) for m, v in t.items()}})
    H['H-9'] = {'verdict': ('CONFIRMED' if ok9 else 'REFUTED') if n9 else 'NOT_MEASURED', 'rows': rows}
    H["H-9'"] = {'verdict': ('CONFIRMED' if ok9p else 'REFUTED') if n9 else 'NOT_MEASURED'}
    # ---- H-10: peak storage, k >= M
    rows = []; ok10 = True
    for cid in sorted(ok_cells):
        c = cells[cid]
        if c.get('axis') != 'A-1' or c['req'][0][1] < c['M']: continue
        r = {m: get(cid, m) for m in ('IT-N:streaming', 'RL', 'CD-B', 'CD-MD')}
        if not all(r.values()): continue
        p = {m: x['peak_live_bits'] for m, x in r.items()}
        holds = p['IT-N:streaming'] <= p['RL'] and p['IT-N:streaming'] <= p['CD-B'] and max(p['RL'], p['CD-B']) < p['CD-MD'] and 0.5 <= p['RL'] / p['CD-B'] <= 2
        ok10 &= holds; rows.append({'cell': cid, 'peak_live_bits': p, 'holds': holds})
    H['H-10'] = {'verdict': ('CONFIRMED' if ok10 else 'REFUTED') if rows else 'NOT_MEASURED', 'rows': rows}
    # ---- H-11: magnitude
    from methods import METHODS
    res11 = {}; all_unit = True; all_log = True; n11 = 0
    for M in (6, 64):
        for k in (3, 64):
            for form in ('uniform', 'single'):
                for m in METHODS:
                    pts = []
                    for b in (1, 4, 16, 64, 256, 1024, 4096):
                        r = get('A4:M%d:k%d:%s:b%d' % (M, k, form, b), m)
                        if r: pts.append((b, total(r, 'MODEL-UNIT'), total(r, 'MODEL-LOG')))
                    if len(pts) < 3: continue
                    n11 += 1
                    uni = len({p[1] for p in pts}) == 1
                    xs = [p[0] for p in pts]; ys = [p[2] for p in pts]; n = len(xs); mx = sum(xs) / n; my = sum(ys) / n
                    sl = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sum((x - mx) ** 2 for x in xs); ic = my - sl * mx
                    res = max(abs(y - (ic + sl * x)) / y for x, y in zip(xs, ys))
                    lin = res <= 0.10
                    all_unit &= uni; all_log &= lin
                    res11['M%d:k%d:%s:%s' % (M, k, form, m)] = {'unit_constant': uni, 'unit_values': sorted({p[1] for p in pts}),
                                                               'log_slope_per_bit': round(sl, 3), 'log_max_rel_residual': round(res, 4), 'log_affine': lin, 'b_range': [xs[0], xs[-1]]}
    H['H-11'] = {'verdict': ('CONFIRMED' if all_unit and all_log else 'REFUTED') if n11 else 'NOT_MEASURED',
                 'unit_subverdict': 'CONFIRMED' if all_unit else 'REFUTED', 'log_subverdict': 'CONFIRMED' if all_log else 'REFUTED',
                 'unit_constant_methods': sorted({k.split(':', 3)[3] for k, v in res11.items() if v['unit_constant']} - {k.split(':', 3)[3] for k, v in res11.items() if not v['unit_constant']}),
                 'series': res11}
    # ---- H-12: number of sites
    per = {}
    for cid in sorted(ok_cells):
        c = cells[cid]
        if c.get('axis') == 'A-1' and c['req'][0][1] == 3 and c['M'] >= 8:
            r = get(cid, 'RL')
            if r: per[c['M']] = total(r, 'MODEL-UNIT') / c['M']
    flat = (max(per.values()) / min(per.values()) <= 1.10) if per else None
    terms_ok = True; checked = set()
    for cid in sorted(ok_cells):
        c = cells[cid]; M = c['M']
        for _, k in c['req']:
            if k >= M and (M, k) not in checked:
                checked.add((M, k)); w, _ = plain['path_weights'](M, k)
                nt = len([d for d in range(1, (M + 1) // 2) if w[d]]) + len([d for d in ([0] + ([M // 2] if M % 2 == 0 else [])) if w[d]])
                terms_ok &= nt <= M // 2 + 1
    H['H-12'] = {'verdict': ('CONFIRMED' if flat and terms_ok else 'REFUTED') if per else 'NOT_MEASURED',
                 'per_site_unit_k3': {str(m): round(v, 3) for m, v in sorted(per.items())}, 'flat_within_10pct': flat,
                 'terms_bound_holds': terms_ok, 'terms_pairs_checked': len(checked)}
    # ---- H-13: follows from identical outputs; departures are computed in the controls stage (P-8)
    H['H-13'] = {'verdict': H['H-1']['verdict'], 'basis': 'H-1; departure figures in controls.json P-8'}
    cf = os.path.join(out, 'controls.json')
    if os.path.exists(cf):
        p8 = json.load(open(cf))['P-8']
        H['H-14'] = {'verdict': 'CONFIRMED' if p8['within_1e-10'] else 'REFUTED', 'max_float_rel_error': p8['max_float_rel_error'],
                     'reported_as': p8['kind']}
        H['H-13']['max_classical_departure'] = max(r['classical_departure'] for r in p8['rows'])
    else:
        H['H-14'] = {'verdict': 'NOT_MEASURED', 'reason': 'controls.json absent'}
    # ---- answer to §0: lowest total per cell and tier, with the totals beside it
    best = {}
    for cid in sorted(ok_cells):
        c = cells[cid]; row = {}
        for t in TIERS:
            tot = {}
            for m in METHODS:
                r = get(cid, m)
                if r: tot[m] = total(r, t)
            if tot: row[t] = {'lowest': min(tot, key=lambda m: (tot[m], m)), 'totals': tot}
        tot = {}
        for m in METHODS:
            r = get(cid, m, 'measured')
            if r: tot[m] = round(sum(x[p][0] for x in r['measured'] for p in PH) / 1e9, 6)
        if tot: row['MEASURED-phase-cpu-s'] = {'lowest': min(tot, key=lambda m: (tot[m], m)), 'totals': tot}
        best[cid] = row
    phases = {}
    for cid in sorted(ok_cells):
        for m in METHODS:
            r = get(cid, m)
            if r: phases['%s|%s' % (cid, m)] = {t: phase_tot(r, t) for t in TIERS} | {'peak_live_bits': r['peak_live_bits'], 'cum_alloc_bits': r['cum_alloc_bits'], 'persist_bits': r['persist_bits'], 'R': len(cells[cid]['req'])}
    json.dump({'excluded_cells': excluded, 'hypotheses': H}, open(os.path.join(out, 'hypotheses.json'), 'w'), indent=1, sort_keys=True)
    json.dump({'lowest_total': best, 'phases': phases}, open(os.path.join(out, 'tables.json'), 'w'), sort_keys=True)
    for h in H: print('%s\t%s' % (h, H[h]['verdict']))


if __name__ == '__main__':
    main()

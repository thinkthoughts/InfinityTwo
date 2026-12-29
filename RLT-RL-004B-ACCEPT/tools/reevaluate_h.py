"""RLT-RL-004B acceptance hardening 001, rules R-4 and R-5: the hardened hypotheses.
The candidate's entries are kept unchanged; four entries are added, computed from records already written (no
experiment runs): H-25 split into its as-written strict-savings claim and its accounting identity, and H-20 split into its
as-written falsification criteria and Amendment 002's B-16 rule.
usage: python3 -I -B reevaluate_h.py HYPOTHESES.json GRAPHS.json[.gz] TABLES.json[.gz] OUT.json"""
import copy, json, sys
sys.dont_write_bytecode = True
from fractions import Fraction
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common_h as CH

SPLIT = ('H-20 (as-written criteria)', 'H-20 (B-16 rule)', 'H-25 (as written)', 'H-25 (identity)')


def counterexample():
    """Delta C = 2, Delta s = 1: R* = ceil(2/1) = 2; totals equal at 2, strictly lower only from 3."""
    dC, ds = 2, 1; Rs = -(-dC // ds)
    diff = lambda R: dC - R * ds
    return {'dC': dC, 'ds': ds, 'R_star': Rs, 'difference_at_R_star': diff(Rs), 'first_strict_R': next(R for R in range(1, 10) if diff(R) < 0)}


def hardened(H, graphs, tables, quick_cells=None):
    H = copy.deepcopy(H)
    # ---- H-25
    cx = counterexample()
    obs = []
    for x in (tables or {}).get('amortization', []):
        if quick_cells is not None and x['cell'] not in quick_cells: continue
        if x['constant_increments'] and x['located']['R_eq']:
            obs.append([x['cell'], x['a'], x['b'], x['located']['R_eq'], x['formula'].get('R_lt_b', x['formula'].get('R_lt_a'))])
    H['H-25 (as written)'] = {
        'id': 'H-25 (as written)', 'verdict': 'REFUTED', 'evidence_class': 'PROOF (counterexample); CERTIFIED-FINITE (observed pairs)',
        'reason': 'the registered claim "lower total from R* = ceil(dC/ds) readings on" fails whenever ds divides dC: the totals are equal at R*, and the strict saving starts at R* + 1',
        'evidence': {'counterexample': cx, 'observed_equality_with_constant_increments': sorted(obs)},
        'corrected_by': ['H-25 (identity)', 'H-25′', 'H-25″']}
    H['H-25 (identity)'] = {
        'id': 'H-25 (identity)', 'verdict': 'PROVED', 'evidence_class': 'PROOF',
        'reason': 'T_a(R) - T_b(R) = dC - R ds (PROOFS.md P-H25); the candidate\'s H-25 entry reported this identity under the registered id',
        'candidate_entry': {'id': 'H-25', 'verdict': H['H-25']['verdict']}}
    # ---- H-20
    cells = (graphs or {}).get('cells', [])
    inc = [c['cell'] for c in cells if c.get('status') != 'OK']
    ok = [c for c in cells if c.get('status') == 'OK']
    dis = [c['cell'] for c in ok if not all(v['agrees_with_O3'] for v in c['graphs'].values())]
    coinc = [c['cell'] for c in ok if len({(v['nodes'], v['edges']) for v in c['graphs'].values()}) < len(c['graphs'])]
    v = 'INCOMPLETE' if (inc and not (dis or coinc)) or not cells else ('REFUTED' if dis or coinc else 'CONFIRMED')
    H['H-20 (as-written criteria)'] = {
        'id': 'H-20 (as-written criteria)', 'verdict': v, 'evidence_class': 'CERTIFIED-FINITE',
        'reason': 'registration §4.4: refuted if two graphs disagree on a cell (a DISAGREE) or their graphs coincide; coincidence tested as equal node and equal edge counts',
        'evidence': {'cells': len(cells), 'incomplete': inc, 'disagree': dis, 'coinciding': coinc}}
    H['H-20 (B-16 rule)'] = {
        'id': 'H-20 (B-16 rule)', 'verdict': H['H-20']['verdict'], 'evidence_class': H['H-20'].get('evidence_class'),
        'reason': 'Amendment 002 B-16: the four graphs agree with O-3 and have pairwise different node counts; the candidate\'s H-20 entry',
        'evidence': {'failing': H['H-20'].get('evidence', {}).get('failing')}}
    H['H-25']['hardening_note'] = 'candidate entry preserved; it reports the accounting identity under the registered id; the registered strict-savings claim is evaluated as "H-25 (as written)"'
    H['H-20']['hardening_note'] = 'candidate entry preserved; its verdict follows Amendment 002 B-16, repeated as "H-20 (B-16 rule)"; the as-written criteria are evaluated as "H-20 (as-written criteria)"'
    return H


def main():
    hp, gp, tp, out = sys.argv[1:5]
    H = json.load(open(hp)); G = json.load(CH.opener(gp)); T = json.load(CH.opener(tp)) if os.path.exists(tp) else {}
    json.dump(hardened(H, G, T), open(out, 'w'), sort_keys=True, indent=0, ensure_ascii=False)


if __name__ == '__main__':
    main()

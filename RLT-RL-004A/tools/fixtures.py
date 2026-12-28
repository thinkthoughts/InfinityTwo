"""Writes fixtures.json: the O-1 literal tables, read from the Lean sources of 001D and 001D2 and the archive's J.5.
usage: python3 -I -B fixtures.py REPO_ROOT OUT"""
import ast, json, re, sys
from fractions import Fraction


def main(root, out):
    fr = open(root + '/RLT-RL-001D2/lean/Fractions.lean').read()
    defs = {}
    for m in re.finditer(r'^def (\w+) := six ((?:\s*\.n\d+){6})', fr, re.M):
        defs[m.group(1)] = [int(x) for x in re.findall(r'\.n(\d+)', m.group(2))]
    # PathEight: e0 -> e1 -> e2 -> e3 at denominator 1 (exchange then reduce); PathOne: o_s over denominator 2^s.
    assert 'Exchange e0 r1 ∧ Reduces r1 e1' in fr and 'Twice .d4 .d8 ∧ Exchange o2 o3' in fr
    fx = {}
    fx['X-2'] = {'V': defs['e0'], 'stages': {str(s): ['%d/1' % x for x in defs['e%d' % s]] for s in range(4)},
                 'source': 'RLT-RL-001D2/lean/Fractions.lean finite_eight (e0..e3)'}
    fx['X-3'] = {'V': defs['o0'], 'stages': {str(s): [('%d/%d' % (Fraction(x, 2 ** s).numerator, Fraction(x, 2 ** s).denominator))
                                                      for x in defs['o%d' % s]] for s in range(4)},
                 'source': 'RLT-RL-001D2/lean/Fractions.lean finite_one (o0..o3 over 2^s)'}
    fi = open(root + '/RLT-RL-001D/lean/Finite.lean').read()
    s1 = re.search(r'RL\.stages 1 \(fun i => 1 \+ 1 \* RL\.alt i\) \(i : Int\)\) = \[([^\]]*)\]', fi).group(1)
    s2 = re.search(r'RL\.stages 2 \(fun i => 1 \+ 1 \* RL\.alt i\) \(i : Int\)\) = \[([^\]]*)\]', fi).group(1)
    st1 = [int(x) for x in s1.split(',')]; st2 = [int(x) for x in s2.split(',')]
    # start = 1 + alt; the configuration has period two, so its stage 2 is the start itself
    fx['X-1'] = {'V': st2, 'stages': {'0': ['%d/1' % x for x in st2], '1': ['%d/1' % x for x in st1], '2': ['%d/1' % x for x in st2]},
                 'source': 'RLT-RL-001D/lean/Finite.lean six_site_example statement (stages 1, 2 of 1 + alt)'}
    tree = ast.parse(open(root + '/Scripts/J_worked_examples.py').read())
    hea = [n for n in tree.body if isinstance(n, ast.Assign) and getattr(n.targets[0], 'id', '') == 'HEA'][0]
    d = {kw.arg: ast.literal_eval(kw.value) for kw in hea.value.keywords}
    fx['X-4'] = {'V': d['V'], 'stages': {str(d['k']): ['%d/1' % x for x in d['reading']]},
                 'source': 'Scripts/J_worked_examples.py HEA (J.5)'}
    json.dump(fx, open(out, 'w'), indent=1, sort_keys=True); open(out, 'a').write('\n')


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])

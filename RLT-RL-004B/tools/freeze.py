"""RLT-RL-004B Amendment 001, item A-7: freeze the transfer-domain inputs and the 004A baseline comparison roster.

usage: python3 -I -B RLT-RL-004B/tools/freeze.py REPO_ROOT

Reads only pinned, byte-verified files of the repository. Runs no method, no reading, no oracle and no measurement:
it enumerates registered input domains, calls the six published boundary constructors of Scripts/A_withdrawal.py
(input preparation only; no read_* function is called), and copies expected MODEL records from the sealed 004A
developer evidence. Writes RLT-RL-004B/plan/{transfer_inputs.jsonl.gz, published_boundaries.json, baseline_roster.json}.
"""
import gzip, hashlib, importlib.util, io, itertools, json, os, platform, sys
from fractions import Fraction

ROOT = os.path.abspath(sys.argv[1])
OUT = os.path.join(ROOT, 'RLT-RL-004B', 'plan')

PINS = {
    'Scripts/A_withdrawal.py': 'ab2820bbc0b951c88d99017191e30e69d4433125f5e3a0594dbd02c6114301d2',
    'Scripts/exchange_core.py': 'e4cf0f2722904e12b7d1c48e5220462544bf497bf7acb219a8da7be4a8f992b2',
    'Scripts/wave_core.py': '0e002ccbc84ad21759dd40a39ceb46ae20089e4a31357265bb1ae1288e09af25',
    'Scripts/elliptic_core.py': 'f6dfa2f62f24e696b5cdce3489410d871aac820418ba4ac3b0b29b254d9c18ff',
    'RLT-RL-004A/tools/methods.py': '95678529454a10dfdb8dbbe86e14ed10a87e1b1a9c57e493d86c460eaaa0d880',
    'RLT-RL-004A/SHA256SUMS': 'b6f447eb500141cc33e0218717a8741a51159873a9adb7ab9bbdfca1df4ff915',
}


def sha(path):
    return hashlib.sha256(open(os.path.join(ROOT, path), 'rb').read()).hexdigest()


for p, h in PINS.items():
    if sha(p) != h:
        sys.exit('pin mismatch: %s' % p)

# the 004A manifest itself must verify, so every 004A file read below is the sealed one
for line in open(os.path.join(ROOT, 'RLT-RL-004A', 'SHA256SUMS')):
    h, p = line.split()
    if sha(os.path.join('RLT-RL-004A', p)) != h:
        sys.exit('004A manifest mismatch: %s' % p)


def canon(o):
    return json.dumps(o, sort_keys=True, separators=(',', ':'))


def gz_write(path, lines):
    buf = io.BytesIO()
    with gzip.GzipFile(fileobj=buf, mode='wb', mtime=0, filename='') as g:
        for s in lines:
            g.write((s + '\n').encode())
    open(path, 'wb').write(buf.getvalue())


# ---------------- transfer-domain inputs (registration section 10, X-E) ----------------
def box(lo, hi, n):
    return itertools.product(range(lo, hi + 1), repeat=n)


SPECS = [
    # (domain, slice, generator of case dicts); every value an integer; order is the registered order
    ('D-HEAT', 'S1', lambda: ({'M': M, 'V': list(V), 'Q': 1, 'k': k} for M in (4, 5, 6, 8) for k in (1, 2) for V in box(0, 2, M))),
    ('D-VISC', 'S1', lambda: ({'M': M, 'phi': list(V), 'k': k} for M in (4, 5, 6) for k in (1, 2) for V in box(1, 3, M))),
    ('D-ADV', 'S1', lambda: ({'M': M, 'V': list(V), 'C': 1, 'Q': 1, 'k': k} for M in (3, 4) for k in (1, 2) for V in box(0, 2, M))),
    ('D-ADV', 'S2', lambda: ({'M': M, 'V': list(V), 'C': C, 'Q': Q, 'k': 1} for M in (3, 4) for C in (1, 2) for Q in (1, 2) for V in box(0, 2, M))),
    ('D-WAVE', 'S1', lambda: ({'M': M, 'V': list(V), 'V1': list(W), 'Q': 1, 'k': k} for M in (4, 5, 6) for k in (0, 1, 2) for V in box(0, 1, M) for W in box(0, 1, M))),
    ('D-LAP', 'S1', lambda: ({'N': N, 'A': A, 'B': B, 'Q': Q} for N in (1, 2, 3) for Q in (1, 2) for A in range(-2, 3) for B in range(-2, 3))),
    ('D-POIS', 'S1', lambda: ({'N': N, 'A': A, 'B': B, 'G': list(G), 'Q': 1} for N in (2, 3) for A in (0, 1) for B in (0, 1) for G in box(-1, 1, N))),
]
EXPECTED_COUNTS = {  # computed by hand from the box sizes, independently of the enumeration
    ('D-HEAT', 'S1'): 2 * (3**4 + 3**5 + 3**6 + 3**8),
    ('D-VISC', 'S1'): 2 * (3**4 + 3**5 + 3**6),
    ('D-ADV', 'S1'): 2 * (3**3 + 3**4),
    ('D-ADV', 'S2'): 4 * (3**3 + 3**4),
    ('D-WAVE', 'S1'): 3 * (2**8 + 2**10 + 2**12),
    ('D-LAP', 'S1'): 3 * 2 * 25,
    ('D-POIS', 'S1'): 4 * (3**2 + 3**3),
}

lines, slices = [], []
for dom, sl, gen in SPECS:
    h = hashlib.sha256(); n = 0
    for i, case in enumerate(gen()):
        s = canon({'domain': dom, 'slice': sl, 'i': i, 'case': case})
        lines.append(s); h.update((s + '\n').encode()); n += 1
    if n != EXPECTED_COUNTS[(dom, sl)]:
        sys.exit('count mismatch %s %s: %d' % (dom, sl, n))
    slices.append({'domain': dom, 'slice': sl, 'cases': n, 'stream_sha256': h.hexdigest()})
os.makedirs(OUT, exist_ok=True)
gz_write(os.path.join(OUT, 'transfer_inputs.jsonl.gz'), lines)

# ---------------- the six published boundaries, as constructed (no reading is called) ----------------
sys.path.insert(0, os.path.join(ROOT, 'Scripts'))
spec = importlib.util.spec_from_file_location('A_withdrawal', os.path.join(ROOT, 'Scripts', 'A_withdrawal.py'))
AW = importlib.util.module_from_spec(spec); spec.loader.exec_module(AW)


def enc(v):
    if isinstance(v, Fraction):
        return {'frac': [v.numerator, v.denominator]}
    if isinstance(v, list):
        return [enc(x) for x in v]
    if isinstance(v, int):
        return v
    raise TypeError(type(v))


pub = {}
for dom, fn in [('D-HEAT', 'boundary_heat'), ('D-VISC', 'boundary_viscous'), ('D-ADV', 'boundary_advection'),
                ('D-WAVE', 'boundary_wave'), ('D-LAP', 'boundary_laplace'), ('D-POIS', 'boundary_poisson')]:
    B = getattr(AW, fn)()
    body = {k: enc(dict.__getitem__(B, k)) for k in sorted(B)}
    pub[dom] = {'constructor': fn, 'components': sorted(B), 'value': body, 'value_sha256': hashlib.sha256(canon(body).encode()).hexdigest()}
pubdoc = {
    'note': 'constructed from Scripts/A_withdrawal.py at the pin; the constructors round floating-point data, so the integers are frozen here and replay compares against these values, never against a fresh construction',
    'constructed_with': {'python': platform.python_version(), 'implementation': platform.python_implementation(), 'machine': platform.machine(), 'system': platform.system()},
    'boundaries': pub,
}
open(os.path.join(OUT, 'published_boundaries.json'), 'w').write(json.dumps(pubdoc, sort_keys=True, indent=1) + '\n')

# ---------------- 004A baseline comparison roster ----------------
methods = ['RL', 'RL-R', 'CD-B', 'CD-MD', 'CD-MC', 'IT-F:streaming', 'IT-F:retaining', 'IT-N:streaming', 'IT-N:retaining']
inputs = [json.loads(l) for l in open(os.path.join(ROOT, 'RLT-RL-004A', 'plan', 'inputs.jsonl'))]
quick = sorted(c['id'] for c in inputs if c['quick'])
runs = {}
with gzip.open(os.path.join(ROOT, 'RLT-RL-004A', 'evidence', 'dev', 'runs.jsonl.gz'), 'rt') as f:
    for l in f:
        d = json.loads(l)
        if d['kind'] == 'method' and d['mode'] == 'model':
            runs[(d['cell'], d['method'])] = d
expected = []
for cell in quick:
    for m in methods:
        d = runs.get((cell, m))
        if d is None:
            sys.exit('missing sealed record %s %s' % (cell, m))
        rec = {'job': '%s|%s|model' % (cell, m), 'status': d['status']}
        if d['status'] == 'OK':
            rec.update({'model': d['model'], 'out_sha256': d['out_sha256'], 'persist_bits': d['persist_bits'],
                        'peak_live_bits': d['peak_live_bits'], 'cum_alloc_bits': d['cum_alloc_bits']})
        expected.append(rec)

phase_map = {  # 004A phase label -> 004B phase (registration 5.1), per method
    'RL': {'COLD': 'construct', 'CACHE': 'preprocess', 'INSTANTIATE': 'instantiate'},
    'RL-R': {'COLD': 'construct', 'CACHE': 'construct', 'INSTANTIATE': 'instantiate'},
    'CD-B': {'COLD': 'construct', 'CACHE': 'preprocess', 'INSTANTIATE': 'instantiate'},
    'CD-MD': {'COLD': 'construct', 'CACHE': 'preprocess', 'INSTANTIATE': 'instantiate'},
    'CD-MC': {'COLD': 'construct', 'CACHE': 'preprocess', 'INSTANTIATE': 'instantiate'},
    'IT-F:streaming': {'COLD': 'construct', 'CACHE': 'construct', 'INSTANTIATE': 'instantiate'},
    'IT-F:retaining': {'COLD': 'construct', 'CACHE': 'construct', 'INSTANTIATE': 'instantiate'},
    'IT-N:streaming': {'COLD': 'construct', 'CACHE': 'construct', 'INSTANTIATE': 'instantiate'},
    'IT-N:retaining': {'COLD': 'construct', 'CACHE': 'construct', 'INSTANTIATE': 'instantiate'},
}
rep_map = {'RL': 'R-PUB', 'RL-R': 'R-PUB', 'CD-B': 'R-BIN', 'CD-MD': 'R-DENSE', 'CD-MC': 'R-CIRC',
           'IT-F:streaming': 'R-INT', 'IT-N:streaming': 'R-INT', 'IT-F:retaining': 'R-STG', 'IT-N:retaining': 'R-STG'}

tool_hashes = {}
for d in ('tools', 'pinned'):
    for fn in sorted(os.listdir(os.path.join(ROOT, 'RLT-RL-004A', d))):
        tool_hashes['RLT-RL-004A/%s/%s' % (d, fn)] = sha(os.path.join('RLT-RL-004A', d, fn))


def axis_cells():
    out = []
    for M in (3, 4, 5, 6, 7, 8, 12, 16, 32, 64, 128):
        for kk in ('1', '3', 'M', '2M'):
            out.append('B1:k=%s:M%d' % (kk, M))
    for M in (6, 8, 64):
        for k in (0, 1, 2, 3, 8, 21, 64, 233, 1024) + ((10000,) if M == 6 else ()):
            out.append('B2:M%d:k%d' % (M, k))
    for M in (6, 64):
        for shape in ('T-2', 'T-5'):
            for R in (1, 2, 4, 16, 64):
                out.append('B3:M%d:%s:R%d' % (M, shape, R))
        for N in (1, 2, 4, 16, 64):
            out.append('B4:M%d:N%d' % (M, N))
    for M in (6, 8, 64):
        for k in (3, 64):
            for b in (1, 4, 16, 64):
                out.append('B5:M%d:k%d:b%d' % (M, k, b))
    return out


cells = axis_cells()
roster = {
    'id': 'RLT-RL-004B baseline comparison roster, Amendment 001 item A-7',
    'frozen_from': {'commit': '154b03662948aa7af94952a0f4930b409d94a7a8', 'candidate': '6bb6878dcc60962349ab2d1ff564fb0a0687b9b4',
                    'runs_sha256': sha('RLT-RL-004A/evidence/dev/runs.jsonl.gz'), 'inputs_sha256': sha('RLT-RL-004A/plan/inputs.jsonl')},
    'baseline_tool_sha256': tool_hashes,
    'methods': methods,
    'modes': ['model', 'measured'],
    'representation_of_method': rep_map,
    'phase_map': phase_map,
    'b17_reproduction': {'hypothesis': 'H-17', 'control': 'P-2', 'cells': quick, 'cell_count': len(quick),
                         'records': expected, 'record_count': len(expected),
                         'rule': 'every record reproduced with equal status; for OK records, model, out_sha256, persist_bits, peak_live_bits and cum_alloc_bits equal exactly'},
    'axis_cells': {'cells': cells, 'cell_count': len(cells),
                   'rule': 'every baseline method runs in both modes on every axis cell of its task; a method outside a task (for example R-STG decoders on T-3) is listed NOT_APPLICABLE in the plan, never omitted',
                   'inputs': 'generated by random.Random(20261229) in the implementation commit and sealed before measurement'},
}
open(os.path.join(OUT, 'baseline_roster.json'), 'w').write(json.dumps(roster, sort_keys=True, indent=1) + '\n')

summary = {'transfer_slices': slices, 'transfer_cases': len(lines),
           'published_boundaries': {k: v['value_sha256'] for k, v in pub.items()},
           'baseline_records': len(expected), 'baseline_cells': len(quick), 'axis_cells': len(cells)}
print(json.dumps(summary, indent=1))

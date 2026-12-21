"""Checks formed after registration (X-1 to X-3), kept apart from the registered probes.

    python3 -I found_later.py SCRIPTS_DIR OUT.json"""
import json, sys, random
from fractions import Fraction as F
from pathlib import Path
SRC = Path(sys.argv[1]).resolve(); sys.dont_write_bytecode = True; sys.path.insert(0, str(SRC))
import exchange_core as X, wave_core as W
res = {}
# X-1 advect_read drops surplus counts
try: r = W.advect_read([1, 3, 5, 7], [3, -1, 0, 2, 9], 1, 2, 4)[0]; res["X-1"] = {"present": True, "asserted_total": 13, "returned_total": sum(c for _, c in r)}
except ValueError as e: res["X-1"] = {"present": False, "refused": str(e)}
# X-2 d'Alembert on the families the archive itself starts from: M additions, same exact answer as the 24M + 11 reading
rng = random.Random(1); same = True; costs = []
for M in (6, 64, 256):
    f, g = ([F(rng.randint(-99, 99)) for _ in range(M)] for _ in "fg")
    V = [f[i] + g[i] for i in range(M)]; V1 = [f[i - 1] + g[(i + 1) % M] for i in range(M)]; sp = W.wave_split(V, V1)
    for k in (0, 1, 7, 12222):
        u, ops = W.wave_read(sp, k); same &= u == [f[(i - k) % M] + g[(i + k) % M] for i in range(M)]
    costs.append({"M": M, "dalembert_ops": M, "reading_ops": sp[3] + ops, "exact_leapfrog_cheaper_for_k_up_to": max(k for k in range(1, 50) if 7 * M * (k - 1) < sp[3] + ops)})
res["X-2"] = {"present": same, "costs": costs, "note": "Table C1 leaves the operation count of the d'Alembert row blank; f and g are the data from which C_wave builds V and V1"}
# X-3 smallest rings: where the reading first beats stepping in the archive's own charge, weights included
first = {}
for M in (3, 6, 16, 64, 256): first[M] = next(k for k in range(1, 200) if X.heat_read([F(1)] * M, k)[1] < 2 * M * k)
res["X-3"] = {"present": True, "first_stage_where_reading_is_cheaper_than_stepping": first, "note": "E.9's per-content verdict leaves the path weights out; with them the reading is dearer below this stage"}
print(json.dumps(res, indent=1)); Path(sys.argv[2]).write_text(json.dumps({"format": "rlt-rl-001a/found-later/1", "checks": res}, indent=1) + "\n")

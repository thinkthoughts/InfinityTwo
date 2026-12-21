"""K-5: compare the inventory with RLT-RV's reader and the accepted audit.
    PYTHONPATH=<rlt-rv 5b8a95e>/src python3 crosscheck.py EXPORT INVENTORY.json lean-audit.json"""
import hashlib, json, sys
from rlt_rv.backends import lean_export
x = lean_export.read(sys.argv[1]); inv = json.load(open(sys.argv[2])); aud = {n: a for m in json.load(open(sys.argv[3]))["modules"].values() for n, a in m["axioms"].items()}
bad = [] if x.sha256 == inv["export_sha256"] else ["export digest"]
for n, t in inv["theorems"].items():
    c, miss = x.closure([n]); p = t["proof"]; ax = sorted(x.axioms_in(c))
    if hashlib.sha256("\n".join(sorted(c)).encode()).hexdigest() != p["names_sha256"]: bad.append(f"{n}: closure {len(c)} / {p['declarations']}")
    if ax != p["axioms"] or ax != sorted(aud[n]) or miss: bad.append(f"{n}: axioms")
print(json.dumps(dict(theorems=len(inv["theorems"]), disagreements=bad)))

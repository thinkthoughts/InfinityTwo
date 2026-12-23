"""Compare a fresh run with sealed evidence on fields that do not depend on the machine (RLT-RL-002 Amendment 002 §5).
    python3 -I compare2.py KIND RECORDED FRESH
KIND: reporter2 | et7 | mutants2 | hmatrix | lean-replay | diff | a8 | ws"""
import json, sys
kind, a, b = sys.argv[1:4]
A, B = json.load(open(a)), json.load(open(b)); bad, notes = [], []
DROP = {"wall_s", "peak_rss_mib", "peak_process_rss_mib"}
strip = lambda x: {k: strip(v) for k, v in x.items() if k not in DROP} if isinstance(x, dict) else [strip(v) for v in x] if isinstance(x, list) else x
if kind == "et7":
    ga, gb = {g["id"]: g for g in A["goals"]}, {g["id"]: g for g in B["goals"]}
    if set(ga) != set(gb): bad.append("goal set")
    for k, g in ga.items():
        h = gb.get(k, {})
        for f in ("t_g", "quantifier_depth", "bounded", "overflow_at_t_g", "fol"):
            if g.get(f) != h.get(f): bad.append(f"{k}:{f}")
        oa, ob = g["rlt"]["outcome"], h.get("rlt", {}).get("outcome")
        if (oa == "PROVED") != (ob == "PROVED"): bad.append(f"{k}:PROVED")
        elif oa != ob: notes.append(f"{k}: {oa} -> {ob}")
elif kind == "mutants2":
    for k, r in A["results"].items():
        s = B["results"].get(k, {})
        if r.get("caught") != s.get("caught"): bad.append(f"{k}:caught")
        for p, c in r.get("runs", {}).items():
            d = s.get("runs", {}).get(p, {})
            if (c["cls"], c["exception"]) != (d.get("cls"), d.get("exception")): bad.append(f"{k}:{p}")
elif kind == "hmatrix":
    for f, row in A["matrix"].items():
        for p, c in row.items():
            if c["cls"] != B["matrix"].get(f, {}).get(p, {}).get("cls"): bad.append(f"{f}:{p}")
    for f, c in A["composition"].items():
        if c["cls"] != B["composition"].get(f, {}).get("cls"): bad.append(f"comp:{f}")
    for p, c in A["baseline"].items():
        if c["cls"] != B["baseline"].get(p, {}).get("cls"): bad.append(f"baseline:{p}")
elif kind == "lean-replay":
    for f in ("export_sha256", "records", "target", "swapped_in"):
        if A[f] != B.get(f): bad.append(f)
    for side in ("export", "control"):
        if strip(A[side]) != strip(B.get(side)): bad.append(side)
elif kind == "ws":
    ra = {r["id"]: r for r in A["requirements"]}; rb = {r["id"]: r for r in B["requirements"]}
    if set(ra) != set(rb): bad.append("roster")
    key = lambda r: (r.get("consolidated"), (r.get("independent") or {}).get("status"), (r.get("independent") or {}).get("integrity"),
                     (r.get("independent") or {}).get("semantic"))
    for k, r in ra.items():
        if key(r) != key(rb.get(k, {})): bad.append(f"{k}:verdict")
    og = lambda d: (d["overall"]["status"], [(g["id"], g["holds"], g["failing"]) for g in d["overall"]["gates"]])
    if og(A) != og(B): bad.append("overall")
else:
    if strip(A) != strip(B): bad.append("content")
print(json.dumps(dict(kind=kind, differences=bad[:30], same=not bad, notes=notes[:30]), ensure_ascii=False)); sys.exit(bool(bad))

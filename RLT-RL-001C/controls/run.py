"""Run the registered controls. python3 run.py ALL.ndjson RLT_ROOT RLT_BINARY > controls.json   (L3.rlt must be in RLT_ROOT/tests)"""
import json, subprocess, sys, tempfile
from pathlib import Path
H = Path(__file__).resolve().parent; T = H.parent / "tools"; X, ROOT, EXE = sys.argv[1:4]; res = {}


def lean(names, export=X, demos=None):
    r = subprocess.run([sys.executable, "-I", str(T / "report.py"), str(export), *(["--demonstrations", str(demos)] if demos else []), *names], capture_output=True, text=True)
    return r.returncode, json.loads(r.stdout) if r.stdout else r.stderr


def put(k, ok, seen): res[k] = dict(as_required=bool(ok), seen=seen)


names = dict(H1="W.infinite_type_exists", H2="W.no_small_index", H3="C.hidden", H4="C.hidden_universe", H4b="C.packed", H5="C.church_distinct", H6a="C.rose", H6b="C.mutual_pair", H7="C.loop_empty", H8="W.q1_q2_force", H9="W.detour", H10="W.stock_infinite", H11="W.six_enumerated")
code, doc = lean(list(names.values())); assert code == 0, doc; r = {k: t for k, t in zip(names, doc["reports"])}
S = lambda k: r[k]["detected"]["statement"]; P = lambda k: r[k]["detected"]["proof"]
put("H-1", "Nat" in P("H1")["recursive_types"] and S("H1")["universe_quantified"] and not P("H1")["axioms"], r["H1"]["summary"])
for k in ("H2", "H5"): put(k.replace("H", "H-"), S(k)["universe_quantified"] and not P(k)["recursive_types"], [r[k]["summary"], S(k)["universe_through"]])
put("H-3", "W.Tally" in S("H3")["recursive_types"], S("H3")["recursive_types"])
for k in ("H4", "H4b"): put(k.replace("H", "H-"), S(k)["universe_quantified"] and not S(k)["universe_in_own_words"], S(k)["universe_through"])
put("H-6", "C.Rose" in S("H6a")["recursive_types"] and {"C.A", "C.B"} <= set(S("H6b")["recursive_types"]), [S("H6a")["recursive_types"], S("H6b")["recursive_types"]])
put("H-7", "C.Loop" in S("H7")["recursive_types"] and any("candidate" in b for b in doc["blind_spots"]), S("H7")["recursive_types"])
put("H-8", S("H8")["universe_quantified"] and any("hypothesis" in b for b in doc["blind_spots"]), r["H8"]["summary"])
put("H-9", not S("H9")["recursive_types"] and "Nat" in P("H9")["recursive_types"], P("H9")["recursive_types"])
put("H-10", len(P("H10")["beyond_permitted"]) == 5, P("H10")["beyond_permitted"])
bad = [w for w in ("infinity-free", "clean", "finite") if w in r["H11"]["summary"]]
put("H-11", r["H11"]["summary"].startswith("no registered commitment detected; the theory grants") and doc["granted"] and doc["blind_spots"] and not bad, r["H11"]["summary"])
with tempfile.TemporaryDirectory() as t:
    t = Path(t); n = None; cut = t / "cut.ndjson"
    with open(X) as f, open(cut, "w") as g:
        for line in f:
            row = json.loads(line)
            if "in" in row and row.get("str", {}).get("str") == "Tally": n = row["in"]
            if "inductive" in row and row["inductive"]["types"][0]["name"] == n: continue
            g.write(line)
    c, d = lean(["C.hidden"], cut); put("H-12", c == 2 and d["status"] == "INCOMPLETE", d)
    def demo(**k): (t / "d.json").write_text(json.dumps([dict(target="W.detour", commitment="recursive_types", status="REMOVABLE_BY_PROOF", relative_to="Lean") | k])); return t / "d.json"
    c, d = lean(["W.detour"], demos=demo(witness="C.no_such_theorem")); put("H-13", c == 2 and d["status"] == "REFUSED", d)
    c, d = lean(["W.detour"], demos=demo(witness="C.admitted")); put("H-14", c == 2 and d["status"] == "REFUSED" and "sorryAx" in d["reason"], d)
    c, d = lean(["W.detour"], demos=demo(witness="W.six_enumerated")); put("H-15 (added): witness of another statement", c == 2 and d["status"] == "REFUSED", d)
files = dict(L1="tests/m3e/accept/ND_2_01.rlt", L2="tests/m3e/accept/EA_07.rlt", L3="tests/L3.rlt", L4="tests/accept/R_math29_pairing.rlt", L5="tests/m3d/accept/DA05_seven_from_the_enumeration.rlt")
e = dict(zip(files, json.loads(subprocess.run([sys.executable, str(T / "rlt_report.py"), ROOT, EXE, *files.values()], capture_output=True, text=True, check=True).stdout)["entries"]))
put("L-1", e["L1"]["commitment"] == "infinite models only", e["L1"]); put("L-2", e["L2"]["commitment"] == "infinite models only", e["L2"])
put("L-3", e["L3"]["commitment"] == "infinite models only" and not {"q1_succ_inj", "q2_zero_ne_succ"} & set(e["L3"]["used"]), e["L3"])
put("L-4", e["L4"]["commitment"].startswith("finite model") and "note" in e["L4"], e["L4"])
put("L-5", {"q1_succ_inj", "q2_zero_ne_succ"} <= set(e["L5"]["used"]) and all(v["status"] == "UNDETERMINED" for v in e["L5"]["demonstrated"].values()), e["L5"]["demonstrated"])
print(json.dumps(res, indent=1, ensure_ascii=False)); print(sum(v["as_required"] for v in res.values()), "of", len(res), file=sys.stderr); sys.exit(any(not v["as_required"] for v in res.values()))

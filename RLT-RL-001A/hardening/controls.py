"""Run the registered hardening controls (controls.json) against one tree of this project.

    python3 -I controls.py TREE OUT.json --upstream CHECKOUT [--live RLT_RV EXPORTS OXILEAN]

TREE is a checkout of the repository: the baseline e7f8b47 or a later one. Each mutation is applied to a copy of that
tree's own sealed evidence, and that tree's own code judges it. The finalization is the text of that tree's acceptance.sh
from its marker to the end, run with real or deliberately failing tools. Exit 0: every control has its required verdict; 3: the same, but L01 was not run; 1: otherwise."""
import argparse, copy, gzip, hashlib, json, os, re, shutil, subprocess, sys, tempfile
from collections import Counter
from pathlib import Path

ap = argparse.ArgumentParser(); ap.add_argument("tree"); ap.add_argument("out"); ap.add_argument("--upstream", required=True)
ap.add_argument("--live", nargs=3, metavar=("RLT_RV", "EXPORTS", "OXILEAN")); A = ap.parse_args()
RL = Path(A.tree).resolve() / "RLT-RL-001A"; REG = json.loads((Path(__file__).resolve().parent / "controls.json").read_text())
EV = RL / "evidence"; NEW = (RL / "reciprocal" / "verify.py").is_file(); W = Path(tempfile.mkdtemp(prefix="rl001a_h_"))
OX, NA, NP = "oxilean", "nanoda", "nanoda-patched-candidate"; T = "RL.alternating_persists"; OTHER = "Rat.add"
gz = lambda b: gzip.compress(b, mtime=0); sha = lambda b: hashlib.sha256(b).hexdigest()


class Ev:
    """A mutable copy of the replay evidence."""
    def __init__(s, d):
        s.d = d / "replay"; shutil.copytree(EV / "replay", s.d); s.sum = json.loads((s.d / "summary.json").read_text()); s.raw = {}
    def file(s, m, e): return s.d / f"{m}-{'sensitivity' if e == NP else 'primary'}.json.gz"
    def cmp(s, m="RLCore", e=OX):
        f = s.file(m, e)
        if f not in s.raw: s.raw[f] = json.loads(gzip.decompress(f.read_bytes()))
        return s.raw[f]
    def row(s, name, e=OX): return next(r for r in s.cmp(e=e)["rows"] if r["record"] == name)
    def cell(s, e, name, outcome, sub=None, closure=None, native=None):
        r = s.row(name, e); r["cells"][e].update(outcome=outcome, native_verdict=native, diagnostic="mutation"); r["closure"][e] = {"outcome": closure or outcome}
        for c in (r["cells"][e], r["closure"][e]):
            c.pop("subkind", None)
            if sub: c["subkind"] = sub
        r["class"] = r["export_replay_class"] = "mutation"
    def nat(s, key, e, fn, rebind=True):
        """Edit an engine's kept report (absent from the baseline's evidence)."""
        if not NEW: return
        n = (s.sum["N-7"]["engines"][e] if key == "N-7" else s.sum["modules"][key]["engines"][e])["native"]; f = s.d / n["file"]
        b = fn(gzip.decompress(f.read_bytes())); f.write_bytes(gz(b))
        if rebind: n["sha256"] = sha(b); n["bytes"] = len(b)
    def recount(s, m="RLCore"):
        """Make the summary agree with the raw comparisons, as an honest run would."""
        M = s.sum["modules"][m]
        for e in M["engines"]:
            if M["engines"][e].get("status") == "not_run": continue
            rows = s.cmp(m, e)["rows"]; x = M["engines"][e]
            x["local"] = dict(Counter(r["cells"][e]["outcome"] for r in rows)); x["closure"] = dict(Counter(r["closure"][e].get("outcome") for r in rows))
            by = {r["record"]: r for r in rows}
            for t in M["targets"]:
                if t in by: M["targets"][t]["outcome"][e] = {"local": by[t]["cells"][e]["outcome"], "closure": by[t]["closure"][e]["outcome"]}
        if any(e in M["engines"] for e in (OX, NA)): M["row_classes"] = dict(sorted(Counter(r["class"] for r in s.cmp(m)["rows"]).items()))
    def write(s):
        for f, v in s.raw.items(): f.write_bytes(gz(json.dumps(v, sort_keys=True).encode()))
        (s.d / "summary.json").write_text(json.dumps(s.sum, indent=1, sort_keys=True))


def ox_edit(name, verdict, detail):
    def f(b):
        d = json.loads(b); x = next(x for x in d["decls"] if x["name"] == name); old = x["verdict"]; x.update(verdict=verdict, detail=detail)
        d["totals"][old] -= 1; d["totals"][verdict] += 1
        if verdict == "rejected": d["rejected"].append({**{k: v for k, v in x.items() if k in ("name", "detail")}})
        return json.dumps(d).encode()
    return f
def na_edit(name, verdict, detail):
    def f(b):
        out = []
        for l in b.decode().splitlines():
            x = json.loads(l)
            if x["name"] == name: x.update(verdict=verdict, detail=detail)
            out.append(json.dumps(x))
        return ("\n".join(out) + "\n").encode()
    return f

def m_P01(v): pass
def m_R01(v): del v.sum["modules"]["RLHeat"]; [f.unlink() for f in v.d.rglob("RLHeat*")]
def m_R02(v): v.sum["modules"]["RLOther"] = copy.deepcopy(v.sum["modules"]["RLCore"])
def m_R03(v):
    for r in v.cmp()["rows"]: del r["cells"][NA], r["closure"][NA]
    v.cmp()["engines"] = [e for e in v.cmp()["engines"] if e["engine"] != NA]; M = v.sum["modules"]["RLCore"]; del M["engines"][NA]
    for t in M["targets"].values(): del t["outcome"][NA]
def m_R04(v): c = v.cmp(); c["rows"] = [r for r in c["rows"] if r["record"] != OTHER]; v.recount()
def m_R05(v): v.row(OTHER)["record"] = OTHER + "'"
def m_R06(v): c = v.cmp(); c["rows"].append(copy.deepcopy(v.row(OTHER))); v.recount()
def m_R07(v): del v.sum["modules"]["RLCore"]["targets"][T]
def m_R08(v): t = v.sum["modules"]["RLCore"]["targets"]; t["RL.unregistered"] = copy.deepcopy(t[T])
def m_R09(v): v.file("RLCore", OX).unlink()
def m_R10(v): v.cmp()["export"]["sha256"] = "0" * 64
def m_R11(v): v.sum["identities"]["nanoda-pinned"] = copy.deepcopy(v.sum["identities"]["nanoda-patched-candidate"])
def m_O01(v): del v.sum["modules"]["RLCore"]["targets"][T]["outcome"][NA]
def m_O02(v): v.cell(OX, OTHER, "FAIL", native="rejected"); v.nat("RLCore", OX, ox_edit(OTHER, "rejected", "mutation")); v.recount()
def m_O03(v): v.cell(NA, OTHER, "ERROR", "execution_failure", native="error"); v.nat("RLCore", NA, na_edit(OTHER, "error", "mutation")); v.recount()
def m_O04(v): v.cell(OX, OTHER, "UNSUPPORTED", "feature", native="unsupported"); v.nat("RLCore", OX, ox_edit(OTHER, "unsupported", "mutation")); v.recount()
def m_O05(v):
    for r in v.cmp()["rows"]: v_ = {"outcome": "TIMEOUT", "native_verdict": None, "diagnostic": "whole run killed after 900 s"}; r["cells"][OX] = v_; r["closure"][OX] = {"outcome": "TIMEOUT"}; r["class"] = "resource_limitation"
    for e in v.cmp()["engines"]:
        if e["engine"] == OX: e["status"] = "timeout"; e["resources"].update(timed_out=True, exit_code=-9)
    x = v.sum["modules"]["RLCore"]["engines"][OX]; x["status"] = "timeout"; x["resources"].update(timed_out=True, exit_code=-9); v.nat("RLCore", OX, lambda b: b""); v.recount()
def m_O06(v):
    for m, M in v.sum["modules"].items():
        v.file(m, NP).unlink(); M["engines"][NP] = {"status": "not_run", "detail": "no executable given"}
        for t in M["targets"].values(): t["outcome"][NP] = {"local": "NOT_RUN", "closure": "NOT_RUN"}
    v.sum["identities"].pop("nanoda-patched-candidate"); n = v.sum["N-7"]; n["outcome"][NP] = "NOT_RUN"; n["diagnostic"].pop(NP)
    if NEW: n["engines"][NP] = {"status": "not_run", "detail": "no executable given"}
    [f.unlink() for f in v.d.rglob(f"*{NP}*")]
def m_O07(v): v.row(OTHER)["closure"][OX] = {"outcome": "FAIL"}; v.recount()
def m_O08(v): v.row(OTHER)["cells"][OX]["outcome"] = "OK"; v.recount()
def m_O09(v): v.nat("RLCore", OX, ox_edit(OTHER, "rejected", "mutation")); v.row(OTHER)["cells"][OX]["native_verdict"] = "rejected"
def m_O10(v): v.cell(OX, OTHER, "FAIL", native="rejected")
def m_O11(v): v.nat("RLCore", OX, lambda b: b + b" ", rebind=False)
def m_O12(v): v.row(OTHER)["closure"][OX] = {}
def n7(outcome, detail):
    def f(v):
        n = v.sum["N-7"]; n["outcome"][NA] = outcome; n["diagnostic"][NA] = detail
        if NEW and outcome == "NOT_RUN": n["engines"][NA] = {"status": "not_run", "detail": detail}
        elif outcome == "ERROR": v.nat("N-7", NA, na_edit(T, "error", detail))
        elif outcome != "FAIL": v.nat("N-7", NA, lambda b: b"")
    return f
m_N01 = n7("ERROR", "internal panic"); m_N02 = n7("TIMEOUT", "killed after 900 s"); m_N03 = n7("UNSUPPORTED", "out of memory"); m_N04 = n7("NOT_RUN", "")
def m_N05(v): n = v.sum["N-7"]; del n["outcome"][NA], n["diagnostic"][NA]; n.get("engines", {}).pop(NA, None)
def m_N06(v): v.sum["N-7"]["diagnostic"][NA] = f"{T}: unknown constant"; v.nat("N-7", NA, na_edit(T, "rejected", "unknown constant"))
def m_N07(v): del v.sum["N-7"]
def m_N08(v): v.sum["N-7"]["export_sha256"] = v.sum["modules"]["RLCore"]["export_sha256"]; v.sum["N-7"]["edited_records"] = 0
def m_N09(v): v.sum["N-7"]["other_not_pass"] = [OTHER]; v.nat("N-7", NA, na_edit(OTHER, "rejected", "mutation"))


def judge(d):
    if NEW: p = subprocess.run([sys.executable, "-I", str(RL / "reciprocal" / "verify.py"), str(d / "replay")], capture_output=True, text=True)
    else: p = subprocess.run([sys.executable, "-I", str(RL / "check.py"), "replay", str(d), str(EV)], capture_output=True, text=True)
    m = re.search(r"^REPLAY_VERDICT=(\w+)$", p.stdout, re.M); return (m[1] if m else "ACCEPTED" if p.returncode == 0 else "REFUSED"), p.returncode, ([l for l in p.stdout.splitlines() if re.match(r"(EVIDENCE|CONTROL|FAIL|ERROR|TIMEOUT|UNSUPPORTED|NOT_RUN): ", l)][:4] or (p.stdout + p.stderr).strip().splitlines()[-3:])

STAGES = ["S01-SOURCE", "S02-BASELINE", "S03-PATCH-SCOPE", "S04-CANDIDATE", "S05-FAULT-CLASSES", "S06-PROBES", "S07-CONTROLS", "S08-TESTS", "S09-TESTS-REJECT", "S10-COMPARATORS",
          "S11-LEAN-TOOLCHAIN", "S12-LEAN", "S13-REPLAY"] + (["S14-HARDENING"] if NEW else [])
REAL = shutil.which("tar")
def finalize(cid):
    d = W / cid; o = d / "acc"; (o / "lean").mkdir(parents=True); (o / "note.txt").write_text("evidence\n"); (o / "S01-SOURCE.log").write_text("log\n"); b = d / "bin"; b.mkdir(); st = [(s, "PASS") for s in STAGES]
    stub = {"F01": "exit 1", "F09": "exit 1", "F02": f'{REAL} "$@" || exit 1\nfor a; do case $a in *.tar.gz*) head -c 60 "$a" > "$a.t"; mv "$a.t" "$a"; exit 0;; esac; done', "F08": f'exec {REAL} --exclude=./note.txt --exclude=note.txt "$@"'}.get(cid)
    if stub: (b / "tar").write_text("#!/bin/sh\n" + stub + "\n"); (b / "tar").chmod(0o755)
    if cid == "F03": (o / "SHA256SUMS").mkdir()
    if cid == "F04": st = [x for x in st if x[0] != "S13-REPLAY"]
    if cid == "F05": st.append(("S13-REPLAY", "PASS"))
    if cid == "F06": st[4] = (st[4][0], "SKIPPED")
    if cid == "F07": (o / "link").symlink_to("/etc/hostname")
    if cid == "F09": st[4] = (st[4][0], "NOT_RUN")
    if cid == "F10": (d / "acc.tar.gz").mkdir()
    (o / "stages.tsv").write_text("".join(f"{s}\t{v}\tnote\n" for s, v in st))
    src = (RL / "acceptance.sh").read_text(); mark = "# --- finalization" if NEW else 'if grep -q "\tFAIL\t" "$T"'
    assert src.count(mark) == 1; tail = src[src.index(mark):]
    env = {**os.environ, "PATH": f"{b}:{os.environ['PATH']}", "OUT": str(o), "T": str(o / "stages.tsv"), "ROOT": str(Path(A.tree).resolve()), "HERE": str(RL), "PY": sys.executable, "EV": str(EV)}
    p = subprocess.run(["sh", "-c", "set -u\n" + tail], env=env, capture_output=True, text=True); last = re.findall(r"^RL_ACCEPTANCE=(\w+)$", p.stdout, re.M); v = last[-1] if last else "NONE"
    if {"PASS": 0, "INCOMPLETE": 3, "FAIL": 1}.get(v) != p.returncode: v = f"{v}/exit {p.returncode}"
    left = [str(f.relative_to(d)) for f in d.rglob("*") if f.is_file() and not f.is_symlink() and f.suffix != ".gz" and f.parent != b and b"RL_ACCEPTANCE=PASS" in f.read_bytes()]
    if v != "PASS" and left: v += " but PASS written in " + ",".join(left)
    return v, p.returncode, (p.stdout + p.stderr).strip().splitlines()[-4:]

def tests_reject(cid):
    src = (RL / "acceptance.sh").read_text(); fn = re.search(r"^tests_reject_upstream\(\) \{.*?^\}", src, re.M | re.S)[0]; up = Path(A.upstream).resolve()
    if cid == "T01": up = W / "T01"; (up / "Scripts").mkdir(parents=True)
    p = subprocess.run(["sh", "-c", fn + "\ntests_reject_upstream"], env={**os.environ, "UP": str(up), "ROOT": str(Path(A.tree).resolve()), "PY": sys.executable, "HERE": str(RL), "PYTHONDONTWRITEBYTECODE": "1"}, capture_output=True, text=True)
    return ("PASS" if p.returncode == 0 else "FAIL"), p.returncode, (p.stdout + p.stderr).strip().splitlines()[-2:]

def live():
    if not A.live: return "NOT_RUN_HERE", None, ["--live not given"]
    rv, ex, ox = A.live; o = W / "L01"
    p = subprocess.run([sys.executable, str(RL / "reciprocal" / "replay.py"), "--rlt-rv", rv, "--exports", ex, "--out", str(o / "replay"), "--oxilean", ox, "--only", "RLCore"], capture_output=True, text=True)
    s = json.loads((o / "replay" / "summary.json").read_text()); info = [f"replay exit {p.returncode}", f"N-7 {s['N-7']['outcome']} as_registered {s['N-7'].get('as_registered')}"]
    if NEW: v, rc, x = judge(o); return v, rc, info + x
    return ("ACCEPTED" if p.returncode == 0 and s["N-7"]["as_registered"] else "REFUSED"), p.returncode, info


rows = []
for c in REG["controls"]:
    i = c["id"]
    if i == "L01": v, rc, tail = live()
    elif i[0] == "F" or i == "P02": v, rc, tail = finalize(i)
    elif i in ("P03", "T01"): v, rc, tail = tests_reject(i)
    else: (W / i).mkdir(); e = Ev(W / i); globals()["m_" + i](e); e.write(); v, rc, tail = judge(W / i)
    ok = v == c["required"]; acc = v in ("ACCEPTED", "PASS", "VERIFIED"); pred = {"accepts": acc, "refuses": not acc, "INCOMPLETE": v.startswith("INCOMPLETE")}[c["baseline_prediction"]]
    rows.append({**{k: c[k] for k in ("id", "gap", "mutation", "required")}, "verdict": v, "exit": rc, "as_required": ok, **({} if NEW else {"baseline_as_predicted": pred}), "tail": [t.replace(str(W), "<work>")[:300] for t in tail]})
    print(f"{i} required {c['required']:12s} got {v:14s} {'ok' if ok else '--'}{'' if NEW or pred else '  (prediction missed)'}", flush=True)
    shutil.rmtree(W / i, ignore_errors=True)
shutil.rmtree(W, ignore_errors=True); skipped = [r["id"] for r in rows if r["verdict"] == "NOT_RUN_HERE"]
bad = [r["id"] for r in rows if not r["as_required"] and r["id"] not in skipped]
Path(A.out).write_text(json.dumps({"format": "rlt-rl-001a/hardening-result/1", "tree_kind": "corrected" if NEW else "baseline", "controls": rows, "not_as_required": bad, "not_run": skipped}, indent=1) + "\n")
print(f"{len(rows) - len(bad) - len(skipped)}/{len(rows)} as required; not run {skipped}; not as required {bad}"); sys.exit(1 if bad else 3 if skipped else 0)

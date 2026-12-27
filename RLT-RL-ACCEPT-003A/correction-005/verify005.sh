#!/bin/sh
# Correction 005, rules V-R4 and V-R5: verify the Correction 004 layer from a clone.
#   sh RLT-RL-ACCEPT-003A/correction-005/verify005.sh MODE UPSTREAM REPORT
#   MODE      exactly quick or full (full: every rostered run, about 25 minutes on two cores)
#   UPSTREAM  folder holding git clones 3SAT and pvnp; each HEAD must be at its pin. Read only: the runs use a
#             private copy extracted with git archive, so no bytecode cache is read from it or written to it.
#   REPORT    new folder (must not exist); everything this script writes goes there or into a private temp folder.
# Writes REPORT/verify-report.json. Exit status 0 only when VERIFY005=SAME, CONTROLS004=PASS and every check holds.
set -u
MODE=${1:-}; UP=${2:-}; REP=${3:-}
case "$MODE" in quick|full) ;; *) echo "mode must be exactly quick or full, not '$MODE'"; echo "VERIFY005_REPORT=REFUSED"; exit 2;; esac
[ -n "$UP" ] && [ -d "$UP" ] || { echo "UPSTREAM folder missing"; echo "VERIFY005_REPORT=REFUSED"; exit 2; }
[ -n "$REP" ] || { echo "REPORT folder not given"; echo "VERIFY005_REPORT=REFUSED"; exit 2; }
[ -e "$REP" ] && { echo "REPORT folder exists: choose a new one"; echo "VERIFY005_REPORT=REFUSED"; exit 2; }
HERE=$(cd "$(dirname "$0")" && pwd); C4=$(cd "$HERE/../correction-004" && pwd); REPO=$(cd "$HERE/../.." && pwd)
UP=$(cd "$UP" && pwd); mkdir -p "$REP"; REP=$(cd "$REP" && pwd)
CAND=8a02d03d1263282fca0ff7a45af7e63d76fcbbb6
PIN_3SAT=348d7a258546cbcd83fa00bd0e8013d37cedd1d5; PIN_PVNP=1c6810de094eb55497c94e315417175d88ae46fa
T=$(mktemp -d "${TMPDIR:-/tmp}/verify005.XXXXXX"); trap 'rm -rf "$T"' EXIT
LOG="$REP/verify.log"; : > "$LOG"
say() { echo "$*" | tee -a "$LOG"; }
chk() { name=$1; shift; if "$@" >> "$LOG" 2>&1; then echo "$name=OK" >> "$REP/checks.txt"; say "$name=OK"; else echo "$name=FAILED" >> "$REP/checks.txt"; say "$name=FAILED"; fi; }

listing() { ( cd "$1" && find . -path ./.git -prune -o -print | LC_ALL=C sort | while read -r p; do if [ -f "$p" ]; then sha256sum "$p"; else echo "dir $p"; fi; done ) | sha256sum | cut -c1-64; }
clean() { [ -z "$(git -C "$REPO" status --porcelain --ignored)" ]; }

say "== mode $MODE; acceptance commit $(git -C "$REPO" rev-parse HEAD)"
chk checkout-before clean
pins_ok=1
for p in "3SAT:$PIN_3SAT" "pvnp:$PIN_PVNP"; do d=${p%%:*}; want=${p#*:}
  got=$(git -C "$UP/$d" rev-parse HEAD 2>/dev/null || echo none)
  [ "$got" = "$want" ] || { say "PIN $d $got != $want"; pins_ok=0; }
  git -C "$UP/$d" diff --quiet "$want" -- 2>/dev/null || { say "upstream $d tracked files differ from its pin"; pins_ok=0; }
done
[ $pins_ok = 1 ] && echo "pins=OK" >> "$REP/checks.txt" || { echo "pins=FAILED" >> "$REP/checks.txt"; say "pins=FAILED"; }
U3B=$(listing "$UP/3SAT"); UPB=$(listing "$UP/pvnp")
mkdir -p "$T/up/3SAT" "$T/up/pvnp" "$T/bin" "$REP/fresh"
git -C "$UP/3SAT" archive "$PIN_3SAT" | tar -x -C "$T/up/3SAT"; git -C "$UP/pvnp" archive "$PIN_PVNP" | tar -x -C "$T/up/pvnp"

say "== sealed source and documented diffs"
git -C "$REPO" show $CAND:RLT-RL-003A/c/mc.c > "$T/bin/mc.c"
chk mc-sealed cmp "$T/bin/mc.c" "$C4/c/mc.sealed.c"
( cd "$C4/c" && diff -u mc.sealed.c mc004.c | tail -n +3 > "$T/bin/d1" ); chk mc004-diff sh -c "tail -n +3 '$C4/c/mc004.diff' | cmp - '$T/bin/d1'"
git -C "$REPO" show $CAND:RLT-RL-003A/tools/mpy_child.py > "$T/bin/mpy_child.py"
( cd "$T/bin" && diff -u mpy_child.py "$C4/tools/mpy_child004.py" | tail -n +3 > d2 ); chk mpy004-diff sh -c "tail -n +3 '$C4/tools/mpy_child004.diff' | cmp - '$T/bin/d2'"
git -C "$REPO" show $CAND:RLT-RL-003A/c/runner.c > "$T/bin/runner.c"
gcc -O2 -march=native -w -o "$T/bin/mc004" "$C4/c/mc004.c" && gcc -O2 -w -o "$T/bin/runner" "$T/bin/runner.c"

say "== recompute ($MODE)"
if [ "$MODE" = full ]; then LC=""; LP=""; else LC="--max-user 1"; LP="--max-user 0.5"; fi
python3 -I -B "$C4/tools/rerun_c.py" "$REPO" "$T" "$T/bin/mc004" "$T/bin/runner" "$REP/fresh/c004.jsonl" $LC >> "$LOG" 2>&1
python3 -I -B "$C4/tools/rerun_c.py" "$REPO" "$T" "$T/bin/mc004" "$T/bin/runner" "$REP/fresh/c004-ce1-noenum.jsonl" --ce1-noenum >> "$LOG" 2>&1
python3 -I -B "$C4/tools/ast_charge.py" "$T/up" "$REP/fresh/pvnp_ast.jsonl" >> "$LOG" 2>&1
python3 -I -B "$C4/tools/rerun_py.py" "$REPO" "$T" "$T/bin/runner" "$REP/fresh/py004.jsonl" $LP >> "$LOG" 2>&1
python3 -I -B "$HERE/tools/verify005.py" "$HERE/rosters/$MODE.json" "$C4/evidence" "$REP/fresh" "$REP/verify.json" | tee -a "$LOG" | tail -1

say "== Correction 004 predictions and controls"
python3 -I -B "$C4/tools/controls004.py" "$REPO" "$T" "$T/bin/mc004" "$T/bin/runner" "$REP/controls004.json" >> "$LOG" 2>&1
grep -x "CONTROLS004=PASS" "$LOG" > /dev/null && echo "controls004=OK" >> "$REP/checks.txt" || echo "controls004=FAILED" >> "$REP/checks.txt"
chk controls004-equal cmp "$REP/controls004.json" "$C4/evidence/controls004.json"
[ "$(listing "$UP/3SAT")" = "$U3B" ] && [ "$(listing "$UP/pvnp")" = "$UPB" ] && echo "upstream-unchanged=OK" >> "$REP/checks.txt" || echo "upstream-unchanged=FAILED" >> "$REP/checks.txt"
chk checkout-after clean

python3 -I -B - "$REPO" "$REP" "$MODE" "$HERE/rosters/$MODE.json" "$UP" <<'PY'
import hashlib, json, os, platform, socket, subprocess, sys
from pathlib import Path
repo, rep, mode, roster, up = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], Path(sys.argv[4]), Path(sys.argv[5])
sh = lambda *a: subprocess.run(a, capture_output=True, text=True).stdout.strip()
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest() if Path(p).is_file() else None
mid = Path("/etc/machine-id").read_text().strip() if Path("/etc/machine-id").is_file() else "none"
cpu = next((l.split(":", 1)[1].strip() for l in open("/proc/cpuinfo") if l.startswith("model name")), platform.processor() or "unknown") if Path("/proc/cpuinfo").exists() else platform.processor()
checks = dict(l.strip().split("=", 1) for l in open(rep / "checks.txt") if "=" in l)
v = json.loads((rep / "verify.json").read_text()) if (rep / "verify.json").is_file() else {}
r = {"report": "RLT-RL-ACCEPT-003A Correction 005 verify-report", "mode": mode, "roster": roster.name, "roster_sha256": sha(roster),
     "acceptance_commit": sh("git", "-C", str(repo), "rev-parse", "HEAD"), "candidate": "8a02d03d1263282fca0ff7a45af7e63d76fcbbb6",
     "upstream_heads": {d: sh("git", "-C", str(up / d), "rev-parse", "HEAD") for d in ("3SAT", "pvnp")},
     "host_fingerprint": hashlib.sha256(f"{socket.gethostname()}\n{mid}\n{cpu}".encode()).hexdigest(),
     "python": sys.version.split()[0], "gcc": sh("gcc", "-dumpfullversion"), "checks": checks,
     "VERIFY005": v.get("VERIFY005", "NOT_RUN"), "n_invalid": v.get("n_invalid"), "n_different": v.get("n_different"),
     "CONTROLS004": "PASS" if checks.get("controls004") == "OK" else "FAIL", "controls004_sha256": sha(rep / "controls004.json"),
     "fresh_sha256": {p.name: sha(p) for p in sorted((rep / "fresh").glob("*.jsonl"))}}
ok = r["VERIFY005"] == "SAME" and r["CONTROLS004"] == "PASS" and all(x == "OK" for x in checks.values())
r["VERIFY005_REPORT"] = "SAME" if ok else "DIFFERENT"
(rep / "verify-report.json").write_text(json.dumps(r, indent=1) + "\n")
print(json.dumps({k: r[k] for k in ("mode", "acceptance_commit", "VERIFY005", "CONTROLS004", "checks")}))
print("VERIFY005_REPORT=" + r["VERIFY005_REPORT"]); sys.exit(0 if ok else 1)
PY

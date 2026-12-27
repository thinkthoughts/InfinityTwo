#!/bin/sh
# Correction 004: verify from a fresh clone. usage: sh verify004.sh WORK [--full]
#   WORK holds the pinned upstream clones in WORK/up (3SAT, pvnp at the registered pins).
#   quick (default): every M-C run whose sealed user time is below 1 s, every AST run, M-PY runs below 0.5 s, controls.
#   --full: every finished M-C and M-PY run (about 25 minutes on two cores).
set -eu
HERE=$(cd "$(dirname "$0")" && pwd); REPO=$(cd "$HERE/../.." && pwd); WORK=$1; MODE=${2:-quick}
CAND=8a02d03d1263282fca0ff7a45af7e63d76fcbbb6
export PYTHONDONTWRITEBYTECODE=1
for p in 3SAT:348d7a258546cbcd83fa00bd0e8013d37cedd1d5 pvnp:1c6810de094eb55497c94e315417175d88ae46fa; do
  d=${p%%:*}; want=${p#*:}; got=$(git -C "$WORK/up/$d" rev-parse HEAD); [ "$got" = "$want" ] || { echo "PIN $d $got != $want"; echo VERIFY004=REFUSED; exit 1; }
  git -C "$WORK/up/$d" diff --quiet || { echo "upstream $d modified"; echo VERIFY004=REFUSED; exit 1; }
done
F=$(mktemp -d); B=$F/bin; mkdir -p $B "$F/fresh" "$WORK/tmp004"
echo "== sealed source and documented diff"
git -C "$REPO" show $CAND:RLT-RL-003A/c/mc.c > $B/mc.c
cmp $B/mc.c "$HERE/c/mc.sealed.c" && echo "mc.sealed.c=SEALED" || { echo "mc.sealed.c=DIFFERENT"; exit 1; }
# diff headers carry file times, which a clone resets; bodies are compared (I-5)
( cd "$HERE/c" && diff -u mc.sealed.c mc004.c | tail -n +3 > $B/d.diff || true ); tail -n +3 "$HERE/c/mc004.diff" | cmp - $B/d.diff && echo "mc004.diff=SAME" || { echo "mc004.diff=DIFFERENT"; exit 1; }
git -C "$REPO" show $CAND:RLT-RL-003A/tools/mpy_child.py > $B/mpy_child.py
( cd "$B" && diff -u mpy_child.py "$HERE/tools/mpy_child004.py" | tail -n +3 > d2.diff || true ); tail -n +3 "$HERE/tools/mpy_child004.diff" | cmp - $B/d2.diff && echo "mpy_child004.diff=SAME" || { echo "mpy_child004.diff=DIFFERENT"; exit 1; }
git -C "$REPO" show $CAND:RLT-RL-003A/c/runner.c > $B/runner.c
gcc -O2 -march=native -w -o $B/mc004 "$HERE/c/mc004.c"; gcc -O2 -w -o $B/runner $B/runner.c
echo "== recompute ($MODE)"
if [ "$MODE" = "--full" ]; then LC=""; LP=""; else LC="--max-user 1"; LP="--max-user 0.5"; fi
python3 -I "$HERE/tools/rerun_c.py" "$REPO" "$WORK" $B/mc004 $B/runner "$F/fresh/c004.jsonl" $LC
python3 -I "$HERE/tools/rerun_c.py" "$REPO" "$WORK" $B/mc004 $B/runner "$F/fresh/c004-ce1-noenum.jsonl" --ce1-noenum
python3 -I "$HERE/tools/ast_charge.py" "$WORK/up" "$F/fresh/pvnp_ast.jsonl"
python3 -I "$HERE/tools/rerun_py.py" "$REPO" "$WORK" $B/runner "$F/fresh/py004.jsonl" $LP
python3 -I "$HERE/tools/verify004.py" "$HERE/evidence" "$F/fresh" | tee $F/v.txt; tail -1 $F/v.txt | grep -qx VERIFY004=SAME || exit 1
echo "== predictions and controls on the committed evidence"
python3 -I "$HERE/tools/controls004.py" "$REPO" "$WORK" $B/mc004 $B/runner "$F/controls004.json" | tail -1
cmp "$F/controls004.json" "$HERE/evidence/controls004.json" && echo "controls004.json=SAME"
git -C "$REPO" status --porcelain -- "$HERE" | grep . && { echo "checkout changed"; exit 1; } || echo "checkout=CLEAN"

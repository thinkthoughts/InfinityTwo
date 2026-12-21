#!/bin/sh
# Rebuild and compare the 001C and 001D evidence.
#   LEAN_BIN  Lean 4.37.0-rc1 bin directory
#   RLT, RLT_EXE  an rlt working copy with generated certificates, and its binary (scratch: two control files are copied into its tests/)
#   HEAT  optional: the RLHeat export (001B reproduce.sh);   LIBRARY=1  also the 159 library proofs (about 5 minutes)
set -eu
D=$(cd "$(dirname "$0")" && pwd); C="$D/../RLT-RL-001C"; W=$(mktemp -d); PATH="$LEAN_BIN:$PATH"; export PATH
cp -r "$D/../RLT-RL-001A/lean" "$W/lean"; L="$W/lean/core"
cp "$D/../RLT-RL-001B/witnesses/Witness.lean" "$D/lean/Finite.lean" "$C/controls/Controls.lean" "$L/"; printf 'import Finite\nimport Controls\n' > "$L/All.lean"
for m in Witness Finite Controls All; do printf '\n[[lean_lib]]\nname = "%s"\n' $m >> "$L/lakefile.toml"; done
t() { grep -oE '^theorem [A-Za-z_0-9₀]+' "$L/$1.lean" | awk -v p="$2." '{print p $2}'; }
CORE=$(python3 -I -c "import json,sys; print(*json.load(open(sys.argv[1]))['RLCore'])" "$W/lean/theorems.json")
NAMES="$CORE W.infinite_type_exists W.no_small_index W.stages_add_plain W.iter_add W.six_enumerated W.detour W.tally_refl W.stock_infinite W.q1_q2_force $(t Finite F)"
(cd "$L" && lake build All 2>&1 | grep -E '^error|completed' ; lake env leanexport All -- $NAMES $(t Controls C)) > "$W/raw"; grep '^{' "$W/raw" > "$W/All.ndjson"
same() { cmp "$1" "$2" && echo "same: $(basename "$2")"; }
python3 -I "$C/tools/report.py" "$W/All.ndjson" --demonstrations "$C/demonstrations.json" $NAMES > "$W/rf.json"; same "$W/rf.json" "$C/evidence/report-finite.json"
python3 -I "$D/tools/check.py" "$W/All.ndjson" "$L" > "$W/checks.json"; same "$W/checks.json" "$D/evidence/checks.json"
cp "$C/controls/L3.rlt" "$C/controls/R1.rlt" "$RLT/tests/"
python3 "$C/controls/run.py" "$W/All.ndjson" "$RLT" "$RLT_EXE" > "$W/controls.json"; same "$W/controls.json" "$C/evidence/controls.json"
python3 "$C/tools/rlt_report.py" "$RLT" "$RLT_EXE" tests/R1.rlt tests/L3.rlt > "$W/scratch.json"; same "$W/scratch.json" "$C/evidence/rlt-scratch.json"
if [ -n "${LIBRARY:-}" ]; then python3 "$C/tools/rlt_report.py" "$RLT" "$RLT_EXE" > "$W/lib.json"; same "$W/lib.json" "$C/evidence/rlt-library.json"; fi
if [ -n "${HEAT:-}" ]; then python3 -I "$C/tools/report.py" "$HEAT" $(python3 -I -c "import json,sys; print(*json.load(open(sys.argv[1]))['RLHeat'])" "$W/lean/theorems.json") > "$W/rh.json"; same "$W/rh.json" "$C/evidence/report-heat.json"; fi
echo "work directory: $W"

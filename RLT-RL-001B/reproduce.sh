#!/bin/sh
# Rebuild the RLT-RL-001B evidence and compare it with evidence/.
#   LEAN_BIN  Lean 4.37.0-rc1 bin directory (lean, lake, leanexport)
#   RLT_RV    rlt-rv checkout at 5b8a95e
#   RLT, RLT_EXE  optional: an rlt working copy with generated certificates, and its binary (about 5 minutes)
#   CORE_ONLY=1   skip RLHeat, which needs Mathlib (lake exe cache get, 8 GB)
set -eu
HERE=$(cd "$(dirname "$0")" && pwd); W=$(mktemp -d); PATH="$LEAN_BIN:$PATH"; export PATH
cp -r "$HERE/../RLT-RL-001A/lean" "$W/lean"; cp "$HERE/witnesses/Witness.lean" "$W/lean/core/"
printf '\n[[lean_lib]]\nname = "Witness"\n' >> "$W/lean/core/lakefile.toml"
names() { python3 -I -c "import json,sys; print(*json.load(open(sys.argv[1]))[sys.argv[2]])" "$W/lean/theorems.json" "$1"; }
one() { # module directory names...
  m=$1; d=$2; shift 2; (cd "$W/lean/$d" && lake build "$m" >/dev/null && lake env leanexport "$m" -- "$@") > "$W/$m.ndjson"
  python3 -I "$HERE/tools/inventory.py" "$W/$m.ndjson" "$@" > "$W/$m.json"; cmp "$W/$m.json" "$HERE/evidence/inventory-$m.json" && echo "$m same"; }
check() { PYTHONPATH="$RLT_RV/src" python3 "$HERE/tools/crosscheck.py" "$W/$1.ndjson" "$W/$1.json" "$HERE/../RLT-RL-001A/evidence/lean/lean-audit.json"; }
one RLCore core $(names RLCore); check RLCore
one Witness core W.infinite_type_exists W.no_small_index W.stages_add_plain W.iter_add W.six_enumerated W.detour W.tally_refl W.stock_infinite W.q1_q2_force
if [ -z "${CORE_ONLY:-}" ]; then (cd "$W/lean/heat" && lake exe cache get >/dev/null); one RLHeat heat $(names RLHeat); check RLHeat; fi
if [ -n "${RLT:-}" ]; then python3 -I "$HERE/tools/finite_models.py" "$RLT" "$RLT_EXE" > "$W/fm.json"; cmp "$W/fm.json" "$HERE/evidence/finite-models.json" && echo "finite models same"; fi
echo "work directory: $W"

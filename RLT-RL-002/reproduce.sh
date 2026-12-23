#!/bin/sh
# Rerun RLT-RL-002A/B and compare with evidence/ on machine-independent fields. Writes only to OUT.
#   sh RLT-RL-002/reproduce.sh OUT
# Needs: git, python3 (3.10+), network for the archive clones and pip. Optional:
#   RL_LEAN_BIN and RL_HEAT_LAKE   Lean 4.37.0-rc1 and the 001A heat project's .lake (Mathlib), for L-2
#   RLT_SDK_OXILEAN_VERIFY, RLT_SDK_NANODA_PINNED, RLT_SDK_NANODA_PATCHED, RL_RLT_RV (rlt-rv at 5b8a95e)   for the L-2 replay
#   RL_SKIP_H=1   leave out 3SAT Appendix H (23 minutes) from the replay
set -u
H=$(cd "$(dirname "$0")" && pwd); OUT=$(mkdir -p "$1" && cd "$1" && pwd); T="$H/tools"; E="$H/evidence"; ok=0
pin() { git clone -q "https://github.com/thinkthoughts/$1" "$OUT/src/$1" && git -C "$OUT/src/$1" -c advice.detachedHead=false checkout -q "$2"; }
cmpj() { python3 -I "$T/compare_stable.py" "$@" || ok=1; }
pin 3sat 348d7a258546cbcd83fa00bd0e8013d37cedd1d5; pin pvnp 1c6810de094eb55497c94e315417175d88ae46fa; pin relational-lysis-primitive cded662d138f7c1e62d37df9da932cbfbdb7a03a
python3 -m venv "$OUT/prim" && "$OUT/prim/bin/pip" -q install numpy==2.5.5 sympy==1.14.0 mpmath==1.3.0
python3 -m venv "$OUT/prim244" && "$OUT/prim244/bin/pip" -q install numpy==2.4.4 sympy==1.14.0 mpmath==1.3.0
P3=""; [ -n "${RL_SKIP_H:-}" ] && P3=$(cd "$OUT/src/3sat/Scripts" && ls [A-Z]_*.py | sed 's/\.py$//' | grep -v H_mutation_audit)
python3 -I "$T/replay.py" "$OUT/src/3sat" 348d7a258546cbcd83fa00bd0e8013d37cedd1d5 3sat "$OUT/rp-3sat" $P3 > "$OUT/rp-3sat.log"
python3 -I "$T/replay.py" "$OUT/src/pvnp" 1c6810de094eb55497c94e315417175d88ae46fa pvnp "$OUT/rp-pvnp" > "$OUT/rp-pvnp.log"
for v in prim prim244; do "$OUT/$v/bin/python" -I "$T/replay.py" "$OUT/src/relational-lysis-primitive" cded662d138f7c1e62d37df9da932cbfbdb7a03a primitive "$OUT/rp-$v" \
  "Appendix A" "Appendix B" "Appendix C" "Appendix D" "Appendix E" "Appendix F" "Appendix G" "Appendix H" "Appendix I" "Appendix J" "Appendix K" "Appendix L" "Appendix M" "Appendix N" > "$OUT/rp-$v.log"; done
for a in 3sat pvnp prim prim244; do cmpj replay "$E/replay/$a/replay.json" "$OUT/rp-$a/replay.json"; done
printf '{"3sat": ["%s", "348d7a258546cbcd83fa00bd0e8013d37cedd1d5", "%s"], "pvnp": ["%s", "1c6810de094eb55497c94e315417175d88ae46fa", "%s"], "primitive": ["%s", "cded662d138f7c1e62d37df9da932cbfbdb7a03a", "%s"]}' \
  "$OUT/src/3sat" "$(command -v python3)" "$OUT/src/pvnp" "$(command -v python3)" "$OUT/src/relational-lysis-primitive" "$OUT/prim244/bin/python" > "$OUT/archives.json"
python3 -I "$T/mutate.py" "$H/mutants/mutants.json" "$OUT/mutants.json" "$OUT/archives.json" > "$OUT/mutants.log"
python3 -I -c "import json,sys; r=json.load(open(sys.argv[1]))['results']; json.dump(r, open(sys.argv[2],'w'))" "$E/mutants/results.json" "$OUT/mutants-recorded.json"
cmpj mutants "$OUT/mutants-recorded.json" "$OUT/mutants.json"
mkdir -p "$OUT/comp" && git -C "$OUT/src/3sat" show HEAD:Scripts/composition.py > "$OUT/comp/composition.py"
python3 -I "$T/run002b.py" "$OUT/comp" "$OUT/measurements.jsonl" > "$OUT/run002b.log"; cmpj cost "$E/cost/measurements.jsonl" "$OUT/measurements.jsonl"
python3 -I "$T/explore.py" > "$OUT/exploration.json"; cmpj explore "$E/cost/exploration.json" "$OUT/exploration.json"
python3 -I "$T/archive_tseitin.py" "$OUT/src/3sat/Scripts/S_lighthouse.py" > "$OUT/archive-tseitin.json"; cmpj tseitin "$E/cost/archive-tseitin-refutation.json" "$OUT/archive-tseitin.json"
python3 -I "$T/fixed_checks.py" "$OUT/src/relational-lysis-primitive/Scripts" > "$OUT/constant-checks.json"; cmpj lean "$E/mutants/constant-checks.json" "$OUT/constant-checks.json"
if [ -n "${RL_LEAN_BIN:-}" ] && [ -n "${RL_HEAT_LAKE:-}" ]; then
  L="$OUT/lean"; cp -r "$H/../RLT-RL-001A/lean" "$L"; ln -s "$RL_HEAT_LAKE" "$L/heat/.lake"; cp "$H/lean/CoverBound.lean" "$L/heat/"; printf '\n[[lean_lib]]\nname = "CoverBound"\n' >> "$L/heat/lakefile.toml"
  N="CoverBound.good_card CoverBound.models_card CoverBound.opt_card_le CoverBound.blk_card_le CoverBound.blkPts_nonempty CoverBound.block_good CoverBound.cube_card_le CoverBound.cover_bound"
  (cd "$L/heat" && PATH="$RL_LEAN_BIN:$PATH" lake build CoverBound > "$OUT/coverbound-build.log" 2>&1 && PATH="$RL_LEAN_BIN:$PATH" lake env leanexport CoverBound -- $N > "$OUT/CoverBound.ndjson") || ok=1
  [ "$(sha256sum < "$OUT/CoverBound.ndjson" | cut -c1-64)" = "$(head -1 "$E/lean/exports.sha256" | cut -c1-64)" ] && echo "L-2 export digest same" || { echo "L-2 export digest DIFFERENT"; ok=1; }
  if [ -n "${RLT_SDK_OXILEAN_VERIFY:-}" ] && [ -n "${RL_RLT_RV:-}" ]; then
    python3 "$T/lean_replay.py" "$RL_RLT_RV" "$OUT/CoverBound.ndjson" "$RLT_SDK_OXILEAN_VERIFY" "$RLT_SDK_NANODA_PINNED" "$RLT_SDK_NANODA_PATCHED" "$OUT/lean-replay.json" || ok=1
  else echo "L-2 replay NOT_RUN: backends or RL_RLT_RV unset"; ok=1; fi
else echo "L-2 NOT_RUN: RL_LEAN_BIN or RL_HEAT_LAKE unset"; ok=1; fi
echo "work directory: $OUT"; [ $ok -eq 0 ] && echo "REPRODUCE=SAME" || echo "REPRODUCE=DIFFERENT"; exit $ok

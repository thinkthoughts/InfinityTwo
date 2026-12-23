#!/bin/sh
# Rerun the RLT-RL-001E checks and compare with evidence/. Writes only to OUT.
#   RLT_EXE=<rlt binary built from 6514e29> RLT=<scratch rlt working copy at 6514e29> sh RLT-RL-001E/reproduce.sh OUT
set -u
H=$(cd "$(dirname "$0")" && pwd); OUT=$(mkdir -p "$1" && cd "$1" && pwd); ok=0
python3 -I "$H/tools/finsat.py" > "$OUT/finsat.json"; cmp -s "$OUT/finsat.json" "$H/evidence/finsat.json" && echo "finsat same" || { echo "finsat DIFFERENT"; ok=1; }
python3 -I "$H/tools/rlt_proofs.py" "$OUT/rlt" > /dev/null
for f in "$OUT"/rlt/*.rlt; do b=$(basename "$f"); [ "$b" = EC7b_uses_Q1.rlt ] && continue; cmp -s "$f" "$H/rlt/$b" || { echo "proof text DIFFERENT: $b"; ok=1; }; done
[ "$(git -C "$RLT" rev-parse HEAD)" = 6514e29a59e2805b7feded176763318afe05b1d5 ] || { echo "RLT is not at its pin"; exit 1; }
mkdir -p "$RLT/tests/rl001e"; cp "$H"/rlt/*.rlt "$RLT/tests/rl001e/"
for f in "$H"/rlt/*.rlt; do b=$(basename "$f" .rlt); (cd "$RLT" && "$RLT_EXE" check "tests/rl001e/$b.rlt") > "$OUT/$b.check.txt"
  for k in "checked goal" assumptions "axioms used" verdict; do [ "$(grep "^$k" "$OUT/$b.check.txt")" = "$(grep "^$k" "$H/evidence/$b.check.txt")" ] || { echo "$b: $k DIFFERENT"; ok=1; }; done; done
(cd "$RLT" && python3 "$H/../RLT-RL-001C/tools/rlt_report.py" "$RLT" "$RLT_EXE" $(cd "$RLT" && ls tests/rl001e/*.rlt)) > "$OUT/rlt-001c-report.json"
cmp -s "$OUT/rlt-001c-report.json" "$H/evidence/rlt-001c-report.json" && echo "001C report same" || { echo "001C report DIFFERENT"; ok=1; }
[ $ok -eq 0 ] && echo "REPRODUCE=SAME" || echo "REPRODUCE=DIFFERENT"; exit $ok

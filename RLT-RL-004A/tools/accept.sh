#!/usr/bin/env bash
# RLT-RL-004A independent acceptance. usage: accept.sh COMMIT quick|full WORKDIR
# Needs git, python3 (>= 3.10), gcc and the GMP headers (Ubuntu: libgmp-dev). Stops at the first failing stage.
set -euo pipefail
COMMIT=$1; MODE=$2; W=$(realpath -m "$3")
case "$MODE" in quick) Q=--quick ;; full) Q= ;; *) echo "mode must be quick or full"; exit 2 ;; esac
mkdir -p "$W"; cd "$W"; log() { echo "== $*" | tee -a "$W/stages.txt"; }
log "clone $COMMIT"; git clone -q https://github.com/thinkthoughts/InfinityTwo repo; cd repo; git checkout -q "$COMMIT"
[ "$(git rev-parse HEAD)" = "$COMMIT" ] || { echo "HEAD is not $COMMIT"; exit 1; }
D=RLT-RL-004A; T=$D/tools; PY="python3 -I -B"
log "1 seal"
diff <(cd $D && git ls-files . | grep -vx SHA256SUMS | LC_ALL=C sort) <(sed 's#^[0-9a-f]*  \./##' $D/SHA256SUMS | LC_ALL=C sort)
(cd $D && sha256sum -c --quiet SHA256SUMS); echo SEAL PASS | tee -a "$W/stages.txt"
log "2 preflight"; python3 --version | tee -a "$W/stages.txt"; gcc --version | head -1 | tee -a "$W/stages.txt"
echo '#include <gmp.h>' | gcc -E -x c - > /dev/null; echo GMP PASS | tee -a "$W/stages.txt"
log "3 plan"; $PY $T/plan.py "$W/plan"; cmp "$W/plan/inputs.jsonl" $D/plan/inputs.jsonl; cmp "$W/plan/roster.json" $D/plan/roster.json; echo PLAN SAME | tee -a "$W/stages.txt"
log "4 run ($MODE)"; $PY $T/run.py "$W/plan" "$W/out" $Q 2> "$W/run.log"
log "5 verify"; $PY $T/verify.py "$W/plan/roster.json" "$W/out/runs.jsonl" ${Q:+--quick "$W/plan/inputs.jsonl"} | tee -a "$W/stages.txt"
log "6 agreement"; $PY $T/agree.py "$W/plan" "$W/out" $Q | tee -a "$W/stages.txt"
log "7 controls"; $PY $T/controls.py "$W/plan" "$W/out" | tee -a "$W/stages.txt"
log "8 analysis"; $PY $T/analyze.py "$W/plan" "$W/out" | tee -a "$W/stages.txt"
log "9 strict comparison"; zcat $D/evidence/dev/runs.jsonl.gz > "$W/dev.runs.jsonl"
$PY $T/compare.py "$W/plan/roster.json" "$W/dev.runs.jsonl" "$W/out/runs.jsonl" "$W/out/compare.json" ${Q:+--quick "$W/plan/inputs.jsonl"} | tee -a "$W/stages.txt" || true
log "10 receipt"; H=$D/evidence/dev/hypotheses.json; [ -n "$Q" ] && H=$D/evidence/dev/quick/hypotheses.json
$PY $T/receipt.py "$W/out" "$W/out/compare.json" "$H" | tee -a "$W/stages.txt"
cd "$W"; tar czf acceptance.tar.gz stages.txt run.log out/runs.jsonl out/agreement.json out/controls.json out/hypotheses.json out/compare.json out/receipt.json out/receipt.tsv
sha256sum acceptance.tar.gz out/receipt.tsv | tee -a "$W/stages.txt"

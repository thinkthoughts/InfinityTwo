#!/usr/bin/env bash
# RLT-RL-004A independent acceptance under hardening 001.
# usage: accept-h001.sh COMMIT quick|full WORKDIR [REUSE_OUT_DIR]
# COMMIT is the hardening commit; RLT-RL-004A/ there must equal the frozen candidate 6bb6878 byte for byte.
# Needs git, python3 (>= 3.10), gcc and the GMP headers (Ubuntu: libgmp-dev). Stops at the first failing stage.
# With REUSE_OUT_DIR, stage 4 copies that directory's runs.jsonl instead of measuring, and says so.
set -euo pipefail
CAND=6bb6878dcc60962349ab2d1ff564fb0a0687b9b4
COMMIT=$1; MODE=$2; W=$(realpath -m "$3"); REUSE=${4:-}
case "$MODE" in quick) Q=--quick ;; full) Q= ;; *) echo "mode must be quick or full"; exit 2 ;; esac
mkdir -p "$W"; cd "$W"; log() { echo "== $*" | tee -a "$W/stages.txt"; }
log "clone $COMMIT"; git clone -q https://github.com/thinkthoughts/InfinityTwo repo; cd repo; git checkout -q "$COMMIT"
[ "$(git rev-parse HEAD)" = "$COMMIT" ] || { echo "HEAD is not $COMMIT"; exit 1; }
D=RLT-RL-004A; H=RLT-RL-004A-ACCEPT; T=$D/tools; HT=$H/tools; PY="python3 -I -B"
log "0 candidate identity"
git diff --quiet $CAND HEAD -- $D || { echo "RLT-RL-004A differs from the frozen candidate $CAND"; exit 1; }
echo "CANDIDATE $CAND UNCHANGED" | tee -a "$W/stages.txt"
log "1 seals"
for F in $D $H; do
  diff <(cd $F && git ls-files . | grep -vx SHA256SUMS | LC_ALL=C sort) <(sed 's#^[0-9a-f]*  \./##' $F/SHA256SUMS | LC_ALL=C sort)
  (cd $F && sha256sum -c --quiet SHA256SUMS); echo "SEAL $F PASS" | tee -a "$W/stages.txt"
done
log "2 preflight"; python3 --version | tee -a "$W/stages.txt"; gcc --version | head -1 | tee -a "$W/stages.txt"
echo '#include <gmp.h>' | gcc -E -x c - > /dev/null; echo GMP PASS | tee -a "$W/stages.txt"
log "3 plan"; $PY $T/plan.py "$W/plan"; cmp "$W/plan/inputs.jsonl" $D/plan/inputs.jsonl; cmp "$W/plan/roster.json" $D/plan/roster.json; echo PLAN SAME | tee -a "$W/stages.txt"
if [ -n "$REUSE" ]; then
  log "4 run ($MODE): REUSED $REUSE/runs.jsonl, no measurement"; mkdir -p "$W/out"; cp "$REUSE/runs.jsonl" "$W/out/runs.jsonl"
  sha256sum "$W/out/runs.jsonl" | tee -a "$W/stages.txt"
else
  log "4 run ($MODE)"; $PY $T/run.py "$W/plan" "$W/out" $Q 2> "$W/run.log"
fi
log "5 verify"; $PY $T/verify.py "$W/plan/roster.json" "$W/out/runs.jsonl" ${Q:+--quick "$W/plan/inputs.jsonl"} | tee -a "$W/stages.txt"
log "6 agreement"; $PY $T/agree.py "$W/plan" "$W/out" $Q | tee -a "$W/stages.txt"
log "7 controls"; $PY $T/controls.py "$W/plan" "$W/out" | tee -a "$W/stages.txt"
log "8 analysis"; $PY $T/analyze.py "$W/plan" "$W/out" | tee -a "$W/stages.txt"
log "H hardening tests"; $PY $HT/tests_h.py . "$W/out/tests-h001.json" | tail -1 | tee -a "$W/stages.txt"
log "9 strict comparison (R-2)"; zcat $D/evidence/dev/runs.jsonl.gz > "$W/dev.runs.jsonl"
$PY $HT/compare_h.py "$W/plan/roster.json" "$W/plan/inputs.jsonl" "$W/dev.runs.jsonl" "$W/out/runs.jsonl" "$W/out/compare-h001.json" $Q | tee -a "$W/stages.txt"
log "10 receipt (R-1, R-3, R-4, R-5)"; DH=$D/evidence/dev/hypotheses.json; [ -n "$Q" ] && DH=$D/evidence/dev/quick/hypotheses.json
$PY $HT/receipt_h.py "$W/out" "$W/out/compare-h001.json" "$DH" "$W/plan/inputs.jsonl" $Q | tee -a "$W/stages.txt"
cd "$W"; F="stages.txt out/runs.jsonl out/agreement.json out/controls.json out/hypotheses.json out/tests-h001.json out/compare-h001.json out/receipt-h001.json out/receipt-h001.tsv"
[ -f run.log ] && F="$F run.log"
tar czf acceptance-h001.tar.gz $F; sha256sum acceptance-h001.tar.gz out/receipt-h001.tsv | tee -a "$W/stages.txt"

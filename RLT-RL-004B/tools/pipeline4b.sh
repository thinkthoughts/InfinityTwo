#!/usr/bin/env bash
# RLT-RL-004B pipeline: every registered experiment, in order, from a checkout. usage: pipeline4b.sh REPO WORKDIR quick|full
# Needs python3 (>= 3.10), gcc, the GMP headers and the Lean toolchain of lean/lean-toolchain (LEAN may name the binary).
# Writes only into WORKDIR; the checkout is checked clean before and after.
set -euo pipefail
R=$(realpath "$1"); W=$(realpath -m "$2"); MODE=$3
case "$MODE" in quick) Q=--quick ;; full) Q= ;; *) echo "mode must be quick or full"; exit 2 ;; esac
D=$R/RLT-RL-004B; T=$D/tools; PY="python3 -I -B"; mkdir -p "$W"
log() { echo "== $(date -Is) $*" | tee -a "$W/stages.txt"; }
clean() { [ -z "$(git -C "$R" status --porcelain --ignored)" ] || { echo "CHECKOUT=DIRTY"; git -C "$R" status --porcelain --ignored | head; exit 1; }; }
log "0 checkout clean"; clean; echo CHECKOUT=CLEAN | tee -a "$W/stages.txt"
log "1 plan"; $PY $T/plan4b.py "$W/plan" | tee -a "$W/stages.txt"
for f in inputs.jsonl roster.json exhaustive.json; do cmp "$W/plan/$f" "$D/plan/$f"; done; echo PLAN SAME | tee -a "$W/stages.txt"
log "2 baseline reproduction (E-0)"; $PY $T/e04b.py "$W" | tee -a "$W/stages.txt"
log "3 axis cells ($MODE)"; $PY $T/run4b.py "$D/plan" "$W" $Q 2> "$W/run.log"
log "4 verify"; $PY $T/verify4b.py "$D/plan" "$W" $Q | tee -a "$W/stages.txt" || true
log "5 exhaustive domains"; $PY $T/exhaust4b.py run "$D/plan" "$W" $Q 2> "$W/exhaustive.log"
log "6 transfer domains"; $PY $T/transfer4b.py run "$W" 2> "$W/transfer.log"
log "7 ranks (O-6)"; $PY $T/ranks4b.py "$W/ranks.json" $Q
log "8 derivation graphs"; $PY $T/graphs4b.py run "$D/plan" "$W" $Q 2> "$W/graphs.log"
log "9 Lean (O-7)"; $PY $T/lean4b.py "$W/lean.json" | tee -a "$W/stages.txt"
log "10 analysis"; $PY $T/analyze4b.py "$D/plan" "$W" $Q | tee -a "$W/stages.txt"
log "11 controls"; $PY $T/controls4b.py "$D/plan" "$W" "$R" | tee -a "$W/stages.txt"
log "12 checkout clean"; clean; echo CHECKOUT=CLEAN | tee -a "$W/stages.txt"
log "done"

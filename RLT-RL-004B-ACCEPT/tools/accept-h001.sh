#!/usr/bin/env bash
# RLT-RL-004B hardened acceptance (HARDENING-001.md §5). usage: accept-h001.sh COMMIT quick|full WORKDIR
# COMMIT is the hardening commit; its RLT-RL-004B/ folder is the frozen candidate 5909125, byte-identical.
# Runs the candidate's pipeline unchanged; replaces only the comparison (compare_h.py) and the receipt (receipt_h.py).
set -euo pipefail
COMMIT=$1; MODE=$2; W=$(realpath -m "$3"); mkdir -p "$W"; cd "$W"
log() { echo "== $(date -Is) $*" | tee -a "$W/accept-h.txt"; }
log "clone $COMMIT"; git clone -q https://github.com/thinkthoughts/InfinityTwo repo; git -C repo checkout -q "$COMMIT"
[ "$(git -C repo rev-parse HEAD)" = "$COMMIT" ] || { echo "HEAD is not $COMMIT"; exit 1; }
PY="python3 -I -B"; D=repo/RLT-RL-004B; A=repo/RLT-RL-004B-ACCEPT
log "seals"
$PY -c "import sys; sys.path.insert(0, '$A/tools'); import common_h as C; C.verify_candidate('repo'); print('CANDIDATE SEAL PASS', C.CANDIDATE)" | tee -a "$W/accept-h.txt"
git -C repo diff --quiet 5909125c80a85c9c082522ce3399cabeed8158fb "$COMMIT" -- RLT-RL-004B && echo "CANDIDATE FOLDER IDENTICAL TO 5909125" | tee -a "$W/accept-h.txt"
(cd $A && sha256sum -c --quiet SHA256SUMS) && echo "HARDENING SEAL PASS" | tee -a "$W/accept-h.txt"
log "preflight"; python3 --version | tee -a "$W/accept-h.txt"; gcc --version | head -1 | tee -a "$W/accept-h.txt"
echo '#include <gmp.h>' | gcc -E -x c - > /dev/null; echo GMP PASS | tee -a "$W/accept-h.txt"
(${LEAN:-lean} --version 2>/dev/null || ~/.elan/bin/lean --version) | tee -a "$W/accept-h.txt"
log "candidate pipeline ($MODE), unchanged"; bash $D/tools/pipeline4b.sh repo "$W/run" "$MODE"
Q=; [ "$MODE" = quick ] && Q=--quick
log "hardened comparison"; $PY $A/tools/compare_h.py $D/evidence/dev "$W/run" $D/plan "$W/run/compare_h.json" $Q | tee -a "$W/accept-h.txt"
log "hardened receipt"; $PY $A/tools/receipt_h.py "$W/run" $D/plan $D/registration.json "$W/run/receipt_h" "$W/run/compare_h.json" $Q | tee -a "$W/accept-h.txt" || true
cd "$W"; tar czf acceptance-h001.tar.gz accept-h.txt run/stages.txt run/runs.jsonl run/*.json run/receipt_h
sha256sum acceptance-h001.tar.gz run/receipt_h/receipt_h.tsv | tee -a "$W/accept-h.txt"

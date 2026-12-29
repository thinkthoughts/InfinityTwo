#!/usr/bin/env bash
# RLT-RL-004B independent acceptance. usage: accept4b.sh COMMIT quick|full WORKDIR
# Clones the published repository at COMMIT, verifies the 004B seal and every earlier manifest (P-1), runs the
# pipeline, compares strictly with the sealed developer evidence, and writes the receipt and an archive.
set -euo pipefail
COMMIT=$1; MODE=$2; W=$(realpath -m "$3"); mkdir -p "$W"; cd "$W"
log() { echo "== $(date -Is) $*" | tee -a "$W/accept.txt"; }
log "clone $COMMIT"; git clone -q https://github.com/thinkthoughts/InfinityTwo repo; git -C repo checkout -q "$COMMIT"
[ "$(git -C repo rev-parse HEAD)" = "$COMMIT" ] || { echo "HEAD is not $COMMIT"; exit 1; }
D=repo/RLT-RL-004B; PY="python3 -I -B"
log "seal"
diff <(cd $D && git ls-files . | grep -vx SHA256SUMS | LC_ALL=C sort) <(sed 's#^[0-9a-f]*  \./##' $D/SHA256SUMS | LC_ALL=C sort)
(cd $D && sha256sum -c --quiet SHA256SUMS); echo SEAL PASS | tee -a "$W/accept.txt"
log "preflight"; python3 --version | tee -a "$W/accept.txt"; gcc --version | head -1 | tee -a "$W/accept.txt"
echo '#include <gmp.h>' | gcc -E -x c - > /dev/null; echo GMP PASS | tee -a "$W/accept.txt"
(${LEAN:-lean} --version 2>/dev/null || ~/.elan/bin/lean --version) | tee -a "$W/accept.txt"
log "pipeline ($MODE)"; bash $D/tools/pipeline4b.sh repo "$W/run" "$MODE"
Q=; [ "$MODE" = quick ] && Q=--quick
log "strict comparison"; $PY $D/tools/compare4b.py $D/evidence/dev "$W/run" "$W/run/compare.json" $Q | tee -a "$W/accept.txt" || true
log "receipt"; $PY $D/tools/receipt4b.py "$W/run" "$W/run/compare.json" | tee -a "$W/accept.txt"
cd "$W"; tar czf acceptance.tar.gz accept.txt run/stages.txt run/runs.jsonl run/*.json run/receipt.tsv
sha256sum acceptance.tar.gz run/receipt.tsv | tee -a "$W/accept.txt"

#!/usr/bin/env bash
# RLT-RL-004B developer execution. usage: devrun4b.sh COMMIT OUTDIR
# A fresh clone at COMMIT, the full pipeline, then the quick-mode analysis for the quick acceptance comparison.
set -euo pipefail
COMMIT=$1; O=$(realpath -m "$2"); mkdir -p "$O"; cd "$O"
echo "start $(date -Is)" > "$O/run-record.txt"
git clone -q https://github.com/thinkthoughts/InfinityTwo repo; git -C repo checkout -q "$COMMIT"
[ "$(git -C repo rev-parse HEAD)" = "$COMMIT" ] || { echo "HEAD is not $COMMIT"; exit 1; }
T=repo/RLT-RL-004B/tools; P=repo/RLT-RL-004B/plan; PY="python3 -I -B"
bash $T/pipeline4b.sh repo "$O/run" full
mkdir -p "$O/run/quick"; Wq="$O/run/quick"
cp "$O/run/e0.json" "$O/run/transfer.json" "$O/run/lean.json" "$O/run/runs.jsonl" "$Wq/"
$PY $T/exhaust4b.py run $P "$Wq" --quick 2> "$Wq/exhaustive.log"
$PY $T/ranks4b.py "$Wq/ranks.json" --quick
$PY $T/graphs4b.py run $P "$Wq" --quick 2> "$Wq/graphs.log"
$PY $T/verify4b.py $P "$Wq" --quick || true
$PY $T/analyze4b.py $P "$Wq" --quick > "$Wq/analysis.txt"
$PY $T/controls4b.py $P "$Wq" repo > "$Wq/controls.txt"
[ -z "$(git -C repo status --porcelain --ignored)" ] && echo CHECKOUT=CLEAN >> "$O/run-record.txt"
echo "end $(date -Is)" >> "$O/run-record.txt"
echo "candidate $COMMIT, fresh clone; pipeline4b.sh full, then quick-mode analysis" >> "$O/run-record.txt"
(cd "$O/run" && sha256sum runs.jsonl) >> "$O/run-record.txt"

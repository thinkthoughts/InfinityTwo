#!/bin/sh
# RLT-RL-ACCEPT-003A Correction 003: reconcile an existing replay, without a new measurement run.
#   sh RLT-RL-ACCEPT-003A/reconcile.sh REPLAY_OUT REPORT_DIR
# REPLAY_OUT is read only. Everything is written into REPORT_DIR, which must not exist yet.
set -u
OUT=$(cd "$1" && pwd); REP=$2
[ -e "$REP" ] && { echo "REPORT_DIR exists: choose a new one"; exit 2; }
mkdir -p "$REP"; REP=$(cd "$REP" && pwd)
HERE=$(cd "$(dirname "$0")" && pwd); R=$(dirname "$HERE")
CAND=8a02d03d1263282fca0ff7a45af7e63d76fcbbb6; BASE=28ae1cab79b85cf06380d478fa10c29268ea09d8
ACC=$(git -C "$R" rev-parse HEAD)
res() { cat "$REP/$1.result" 2>/dev/null || echo NOT_RUN; }
step() { s=$1; shift; t0=$(date +%s); ( "$@" ) > "$REP/$s.log" 2>&1; echo $(( $(date +%s) - t0 )) > "$REP/$s.wall"
  r=$(grep -E '^(SEAL|SEAL_TESTS|RECONCILE_TESTS|E1_REDERIVED|RECONCILIATION|PYTHON|CHECKOUT)=' "$REP/$s.log" | tail -1 | cut -d= -f2); echo "${r:-FAILED}" > "$REP/$s.result"; echo "$s: ${r:-FAILED}"; }

pycheck() { now=$(printf "path %s\nexecutable %s\nversion %s\n" "$(command -v python3)" "$(python3 -c 'import os,sys;print(os.path.realpath(sys.executable))')" "$(python3 -c 'import sys;print(sys.version.split()[0])')")
  if [ "$now" = "$(cat "$OUT/python.lock")" ]; then echo "PYTHON=SAME"; else echo "the replay's python.lock:"; cat "$OUT/python.lock"; echo "now:"; echo "$now"; echo "PYTHON=DIFFERENT"; fi; }
seal() { python3 -I "$HERE/tools/seal_check.py" "$R" RLT-RL-001E=$BASE RLT-RL-002=$BASE RLT-RL-ACCEPT-002=$BASE RLT-RL-003A=$CAND RLT-RL-ACCEPT-003A=HEAD; }
sealtests() { python3 -I "$HERE/tools/seal_tests.py" "$R" "$REP/sealtests" $CAND $BASE; rm -rf "$REP/sealtests"; }
rctests() { python3 -I "$HERE/tools/reconcile_tests.py" "$R" "$REP/rctests"; rm -rf "$REP/rctests"; }
e1() { mkdir -p "$REP/build" && git -C "$R" show $CAND:RLT-RL-003A/c/mc.c > "$REP/build/mc.c" && sha256sum "$REP/build/mc.c" && gcc -O2 -march=native -w -o "$REP/build/mc" "$REP/build/mc.c" && python3 -I "$HERE/tools/rederive_e1.py" "$R" "$OUT" "$REP" "$REP/build/mc"; }
recon() { python3 -I "$HERE/tools/reconcile.py" "$R" "$OUT" "$REP"; }

clean() { d=$(git -C "$R" status --porcelain --ignored); if [ -z "$d" ]; then echo "CHECKOUT=CLEAN"; else echo "$d"; echo "CHECKOUT=DIRTY"; fi; }
echo "replay: $OUT"; echo "acceptance commit: $ACC"
step checkout-before clean
step python pycheck; step seal seal; step seal-tests sealtests; step reconcile-tests rctests; step e1-rederive e1; step reconcile recon; step checkout-after clean
{ printf "candidate\t%s\nacceptance_commit\t%s\nreplay_out\t%s\n\n" $CAND $ACC "$OUT"
  for s in checkout-before python seal seal-tests reconcile-tests e1-rederive reconcile checkout-after; do printf "%s\t%s\n" $s "$(res $s)"; done
  printf "\nstrict verdict of the replay, unchanged\t%s\n" "$(tail -1 "$OUT/compare-strict.json" 2>/dev/null)"
  python3 -I -c "import json,sys; r=json.load(open(sys.argv[1])); print('counts\t'+json.dumps(r.get('counts')))" "$REP/reconciliation.json" 2>/dev/null
  printf "replay receipt, unchanged\t%s\n" "$(sha256sum "$OUT/receipt.tsv" | cut -c1-64)"
  printf "\nRECONCILIATION\t%s\n" "$(res reconcile)"
  echo "ACCEPTANCE is unchanged by reconciliation: see CORRECTION-003.md"; } > "$REP/reconciliation-receipt.tsv"
cat "$REP/reconciliation-receipt.tsv"
tmp=$(mktemp "${TMPDIR:-/tmp}/rl3a-recon.XXXXXX"); tar -C "$REP" -czf "$tmp" --exclude=build . && mv "$tmp" "$REP.tar.gz" && sha256sum "$REP.tar.gz" | tee "$REP.tar.gz.sha256"

#!/bin/sh
# Consolidated, resource-bounded acceptance of RLT-RL-001E and RLT-RL-002 (RLT-RL-002 Amendment 002 §5).
#   sh RLT-RL-ACCEPT-002/accept.sh OUT [STAGE ...]      no STAGE: every stage in order, then the receipt
#   sh RLT-RL-ACCEPT-002/accept.sh OUT receipt          rebuild OUT/receipt.tsv from the stages already run
# Each stage runs under rbound.py: a wall limit and 4 GiB anonymous resident memory per process. Inputs: see README.md.
set -u
A=$(cd "$(dirname "$0")" && pwd); R=$(cd "$A/.." && pwd); OUT=$(mkdir -p "$1" && cd "$1" && pwd); shift
STAGES="seal e-reproduce e-lean e-reporter e-et7 r-reproduce r-mutants2 r-hmatrix r-lean r-diff r-a8 r-ws"
wall() { case "$1" in seal) echo 600;; e-reproduce) echo 900;; e-lean) echo 3600;; e-reporter) echo 1800;; e-et7) echo 3000;;
  r-reproduce) echo 9000;; r-mutants2) echo 5400;; r-hmatrix) echo 4500;; r-lean) echo 3600;; r-diff) echo 1800;; r-a8) echo 600;; r-ws) echo 5400;; *) echo 60;; esac; }
[ $# -eq 0 ] && set -- $STAGES receipt
for s in "$@"; do
  if [ "$s" = receipt ]; then
    { printf 'stage\tresult\tbound\twall_s\tpeak_process_rss_anon_mib\n'
      for t in $STAGES; do
        if [ -f "$OUT/$t/bound.json" ]; then
          r=$(tail -1 "$OUT/$t/stage.log" | sed -n 's/^RESULT \([A-Z_]*\).*/\1/p'); b=$(python3 -I -c "import json,sys;d=json.load(open(sys.argv[1]));print(d['status'],d['wall_s'],d['peak_process_rss_anon_mib'],sep='\t')" "$OUT/$t/bound.json")
          case "$b" in TIMEOUT*|OOM*) r=$(echo "$b" | cut -f1);; esac; printf '%s\t%s\t%s\n' "$t" "${r:-DIFFERENT}" "$b"
        else printf '%s\tNOT_RUN\t-\t-\t-\n' "$t"; fi; done
      printf 'disk_used\t%s\n' "$(du -sh "$OUT" | cut -f1)"
      printf 'candidate\t%s\n' "$(git -C "$R" rev-parse HEAD)"; } > "$OUT/receipt.tsv"
    cat "$OUT/receipt.tsv"
    if awk -F'\t' 'NR>1 && $1!="disk_used" && $1!="candidate" && $2!="SAME" {bad=1} END {exit bad}' "$OUT/receipt.tsv"; then echo "ACCEPTANCE=SAME"; else echo "ACCEPTANCE=NOT_SAME"; fi
    continue
  fi
  mkdir -p "$OUT/$s"; echo "== $s (wall limit $(wall "$s") s)"
  case "$s" in r-ws) export RB_AS_MIB=4096;; *) unset RB_AS_MIB;; esac
  python3 -I "$A/rbound.py" "$(wall "$s")" 4096 "$OUT/$s/bound.json" -- sh "$A/stage.sh" "$s" "$OUT" > "$OUT/$s/stage.log" 2>&1
  tail -1 "$OUT/$s/stage.log"
done

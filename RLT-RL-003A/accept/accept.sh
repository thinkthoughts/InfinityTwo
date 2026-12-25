#!/bin/sh
# RLT-RL-003A — independent acceptance procedure.
#
#   sh RLT-RL-003A/accept/accept.sh OUT                 every stage, in order, then the receipt
#   sh RLT-RL-003A/accept/accept.sh OUT seal build      some stages
#   sh RLT-RL-003A/accept/accept.sh OUT receipt         rebuild OUT/receipt.tsv
#
# Needs: git, network access to github.com, python3 (3.8+, standard library), gcc, make.
# Every stage writes OUT/<stage>.log and OUT/<stage>.result (SAME, DIFFERENT, BLOCKED, FAILED).
# The last line printed is ACCEPTANCE=SAME only when every stage is SAME.
set -u
OUT=$(mkdir -p "$1" && cd "$1" && pwd); shift
HERE=$(cd "$(dirname "$0")" && pwd); RL3=$(dirname "$HERE"); R=$(dirname "$RL3")
EV="$RL3/evidence"; W="$OUT/work"; mkdir -p "$W"
STAGES=${*:-"seal build gen run controls pvnp summarize compare k7 bookkeeping receipt"}
BASE=28ae1cab79b85cf06380d478fa10c29268ea09d8
PIN_3SAT=348d7a258546cbcd83fa00bd0e8013d37cedd1d5
PIN_PVNP=1c6810de094eb55497c94e315417175d88ae46fa
PIN_PRIM=cded662d138f7c1e62d37df9da932cbfbdb7a03a
PIN_CADICAL=f13d74439a5b5c963ac5b02d05ce93a8098018b8
PIN_DRAT=2e3b2dc0ecf938addbd779d42877b6ed69d9a985

mark() { echo "$2" > "$OUT/$1.result"; echo "$1: $2"; }
timed() { s=$1; shift; t0=$(date +%s); ( "$@" ) > "$OUT/$s.log" 2>&1; rc=$?; echo $(( $(date +%s) - t0 )) > "$OUT/$s.wall"; return $rc; }

st_seal() {
  ok=SAME
  for d in RLT-RL-001E RLT-RL-002 RLT-RL-ACCEPT-002 RLT-RL-003A; do (cd "$R/$d" && sha256sum -c --quiet SHA256SUMS) || { echo "$d sums FAILED"; ok=DIFFERENT; }; done
  git -C "$R" merge-base --is-ancestor $BASE HEAD || { echo "not based on $BASE"; ok=DIFFERENT; }
  git -C "$R" diff --quiet $BASE HEAD -- . ':!RLT-RL-003A' && echo "every earlier folder unchanged since $BASE" || { echo "earlier folders CHANGED"; ok=DIFFERENT; }
  python3 -I "$R/RLT-RL-001BD-ACCEPTANCE/tools/quotation.py" "$R" $BASE || ok=DIFFERENT
  echo "RESULT=$ok"; }

st_build() {
  set -e; mkdir -p "$W/up" "$W/ext"
  for x in "3SAT:$PIN_3SAT" "pvnp:$PIN_PVNP" "relational-lysis-primitive:$PIN_PRIM"; do n=${x%%:*}; c=${x##*:}
    [ -d "$W/up/$n" ] || git clone -q "https://github.com/thinkthoughts/$n" "$W/up/$n"; git -C "$W/up/$n" checkout -q "$c"; done
  [ -d "$W/ext/cadical" ] || git clone -q https://github.com/arminbiere/cadical "$W/ext/cadical"
  git -C "$W/ext/cadical" checkout -q $PIN_CADICAL; (cd "$W/ext/cadical" && ./configure > /dev/null && make -j2 > /dev/null)
  [ -d "$W/ext/drat-trim" ] || git clone -q https://github.com/marijnheule/drat-trim "$W/ext/drat-trim"
  git -C "$W/ext/drat-trim" checkout -q $PIN_DRAT; gcc -O2 -o "$W/ext/drat-trim/drat-trim" "$W/ext/drat-trim/drat-trim.c"
  mkdir -p "$W/bin"; cp "$RL3"/c/*.c "$W/bin/"
  (cd "$W/bin" && gcc -O2 -march=native -w -o mc mc.c && gcc -O2 -w -o runner runner.c && gcc -O2 -shared -fPIC -o shim.so shim.c -ldl && gcc -O2 -o check_model check_model.c)
  # the tools look for binaries in RL3/c: run from a private copy of the folder
  rm -rf "$W/rl3"; mkdir -p "$W/rl3"; cp -r "$RL3/tools" "$W/rl3/"; mkdir -p "$W/rl3/c"; cp "$W/bin"/* "$W/rl3/c/"
  mkdir -p "$W/rl3-parent"; rm -rf "$W/rl3-parent/RLT-RL-002"; cp -r "$R/RLT-RL-002" "$W/rl3-parent/"; rm -rf "$W/rl3-parent/RLT-RL-003A"; mv "$W/rl3" "$W/rl3-parent/RLT-RL-003A"
  sha256sum "$W/ext/cadical/build/cadical" "$W/ext/drat-trim/drat-trim" "$W/bin/mc" | tee "$W/binaries.sha256"
  echo "RESULT=SAME"; }

T="$W/rl3-parent/RLT-RL-003A"
st_gen() {
  rm -rf "$W/inst"; python3 -I "$T/tools/gen.py" "$W/up" "$W/rl3-parent" "$W/inst" "$T/c/mc"
  a=$(sha256sum < "$W/inst/instances.jsonl" | cut -c1-64); b=$(sha256sum < "$EV/instances.jsonl" | cut -c1-64)
  echo "instances $a sealed $b"; [ "$a" = "$b" ] && echo "RESULT=SAME" || echo "RESULT=DIFFERENT"; }

st_run() { rm -rf "$W/out" "$W/tmp"; python3 -I "$T/tools/run_all.py" "$W" "$T" && echo "RESULT=SAME"; }
st_controls() { rm -f "$W/out/controls.jsonl"; python3 -I "$T/tools/controls.py" "$W" "$T" "{\"3SAT\":\"$PIN_3SAT\",\"pvnp\":\"$PIN_PVNP\",\"relational-lysis-primitive\":\"$PIN_PRIM\"}"
  python3 -I -c "import json,sys; r=[json.loads(l) for l in open('$W/out/controls.jsonl')]; bad=[x['control'] for x in r if not x['pass']]; print('failed:',bad); print('RESULT='+('SAME' if not bad else 'DIFFERENT'))"; }
st_pvnp() { rm -f "$W/out/pvnp.jsonl" "$W/out/prim.jsonl"; python3 -I "$T/tools/pvnp_prim.py" "$W" "$T" && echo "RESULT=SAME"; }
st_summarize() { python3 -I "$T/tools/summarize.py" "$W" "$T" && echo "RESULT=SAME"; }
st_compare() { python3 -I "$T/tools/verify.py" "$EV" "$W/out" | tee "$OUT/compare.json" | tail -1 | sed 's/VERIFY=/RESULT=/'; }
st_k7() { python3 -I "$T/tools/verify.py" --tamper "$EV" "$W/k7" | tail -1 | sed 's/K7=PASS/RESULT=SAME/; s/K7=FAIL/RESULT=DIFFERENT/'; }
st_bookkeeping() {
  # Amendment 002 Sec. 1: the bookkeeping rule is read independently at acceptance.
  # The acceptor records a verdict in OUT/bookkeeping-verdict.txt: AGREED or OBJECTION: <reason>.
  if [ -f "$OUT/bookkeeping-verdict.txt" ]; then cat "$OUT/bookkeeping-verdict.txt"; grep -q '^AGREED' "$OUT/bookkeeping-verdict.txt" && echo "RESULT=SAME" || echo "RESULT=DIFFERENT"
  else echo "awaiting the acceptor's reading of AMENDMENT-002.md Sec. 1 and tools/mpy_child.py, c/mc.c"; echo "RESULT=BLOCKED"; fi; }

st_receipt() {
  { printf "stage\tresult\twall_s\n"
    for s in seal build gen run controls pvnp summarize compare k7 bookkeeping; do
      printf "%s\t%s\t%s\n" "$s" "$(cat "$OUT/$s.result" 2>/dev/null || echo NOT_RUN)" "$(cat "$OUT/$s.wall" 2>/dev/null || echo -)"; done
    printf "host\t%s\n" "$(uname -srm)"; printf "python\t%s\n" "$(python3 -V 2>&1)"; printf "gcc\t%s\n" "$(gcc --version | head -1)"
    printf "commit\t%s\n" "$(git -C "$R" rev-parse HEAD)"; } > "$OUT/receipt.tsv"
  cat "$OUT/receipt.tsv"
  if [ "$(cut -f2 "$OUT/receipt.tsv" | sed -n '2,11p' | sort -u)" = "SAME" ]; then echo "ACCEPTANCE=SAME"; else echo "ACCEPTANCE=NOT_SAME"; fi; }

for s in $STAGES; do
  if [ "$s" = receipt ]; then st_receipt; continue; fi
  timed "$s" "st_$s"; r=$(grep '^RESULT=' "$OUT/$s.log" | tail -1 | cut -d= -f2); mark "$s" "${r:-FAILED}"
done

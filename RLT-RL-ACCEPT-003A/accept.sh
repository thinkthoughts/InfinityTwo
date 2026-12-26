#!/bin/sh
# RLT-RL-ACCEPT-003A — independent acceptance of the RLT-RL-003A candidate 8a02d03d1263282fca0ff7a45af7e63d76fcbbb6.
#
#   sh RLT-RL-ACCEPT-003A/accept.sh OUT              every stage; stages already SAME are skipped (resumable)
#   sh RLT-RL-ACCEPT-003A/accept.sh OUT run          one stage (forced)
#   sh RLT-RL-ACCEPT-003A/accept.sh OUT status       progress, without running anything
#
# Uses the sealed RLT-RL-003A tools unchanged for building, generation and measurement, and this folder's
# strict comparator for the replay verdict. The bookkeeping gate is never passed by this script: the acceptor
# writes OUT/bookkeeping-verdict.txt after reading BOOKKEEPING-REVIEW.md.
set -u
OUT=$(mkdir -p "$1" && cd "$1" && pwd); shift
HERE=$(cd "$(dirname "$0")" && pwd); R=$(dirname "$HERE"); RL3="$R/RLT-RL-003A"; EV="$RL3/evidence"; W="$OUT/work"
mkdir -p "$W"
CAND=8a02d03d1263282fca0ff7a45af7e63d76fcbbb6
BASE=28ae1cab79b85cf06380d478fa10c29268ea09d8
PIN_3SAT=348d7a258546cbcd83fa00bd0e8013d37cedd1d5; PIN_PVNP=1c6810de094eb55497c94e315417175d88ae46fa; PIN_PRIM=cded662d138f7c1e62d37df9da932cbfbdb7a03a
PIN_CADICAL=f13d74439a5b5c963ac5b02d05ce93a8098018b8; PIN_DRAT=2e3b2dc0ecf938addbd779d42877b6ed69d9a985
ALL="preflight seal seal-tests build gen run controls pvnp summarize compare k7 comparator-tests correction-tests bookkeeping"
T="$W/rl3-parent/RLT-RL-003A"

res() { cat "$OUT/$1.result" 2>/dev/null || echo NOT_RUN; }
# Correction 001 D-3: the interpreter is locked at preflight and checked before every later stage
pylock() { printf "path %s\nexecutable %s\nversion %s\n" "$(command -v python3)" "$(python3 -c 'import os,sys;print(os.path.realpath(sys.executable))')" "$(python3 -c 'import sys;print(sys.version.split()[0])')"; }
pycheck() { [ -f "$OUT/python.lock" ] || { echo "no python.lock: run preflight first"; return 1; }
  pylock > "$OUT/python.now"; cmp -s "$OUT/python.lock" "$OUT/python.now" || { echo "python3 differs from python.lock:"; diff "$OUT/python.lock" "$OUT/python.now"; return 1; }; }

st_preflight() {
  ok=SAME
  echo "date $(date -u +%FT%TZ)"; echo "uname $(uname -srm)"; echo "nproc $(nproc)"
  for c in git python3 gcc make tmux sha256sum tar awk; do command -v $c > /dev/null && echo "have $c" || { echo "MISSING $c"; ok=DIFFERENT; }; done
  py=$(python3 -c 'import sys;print("%d.%d.%d"%sys.version_info[:3])'); echo "python $py"
  python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 8) else 1)' || { echo "python < 3.8"; ok=DIFFERENT; }
  case "$py" in 3.13.*) echo "python 3.13: line-event and call counts comparable exactly";;
    *) if [ "${RL3A_ALLOW_PYTHON:-}" = any ]; then echo "python is not 3.13 (RL3A_ALLOW_PYTHON=any): line events and call counts are compared as interpreter-dependent"
       else echo "python $py is not 3.13: put a 3.13 python3 first on PATH, or set RL3A_ALLOW_PYTHON=any"; ok=DIFFERENT; fi;; esac
  pylock > "$OUT/python.lock"; echo "python.lock:"; cat "$OUT/python.lock"
  echo "gcc $(gcc -dumpfullversion 2>/dev/null || gcc -dumpversion)"
  mem=$(awk "/MemTotal/{print int(\$2/1024)}" /proc/meminfo); echo "mem_total_mib $mem"
  [ "$mem" -ge 7800 ] || { echo "need MemTotal >= 7800 MiB, as the developer machine (8023 MiB); 9216 or more is recommended"; ok=DIFFERENT; }
  disk=$(df -Pm "$OUT" | awk 'NR==2{print $4}'); echo "disk_free_mib $disk"
  [ "$disk" -ge 5120 ] || { echo "need >= 5120 MiB free under OUT"; ok=DIFFERENT; }
  [ "$(nproc)" -ge 2 ] || { echo "need >= 2 cores"; ok=DIFFERENT; }
  git ls-remote https://github.com/arminbiere/cadical > /dev/null 2>&1 && echo "github reachable" || { echo "github.com unreachable"; ok=DIFFERENT; }
  echo "RESULT=$ok"; }

st_seal() {
  ok=SAME
  [ "$(git -C "$R" rev-parse HEAD)" != "" ] || ok=DIFFERENT
  git -C "$R" merge-base --is-ancestor $CAND HEAD || { echo "candidate $CAND is not an ancestor"; ok=DIFFERENT; }
  git -C "$R" diff --quiet $CAND HEAD -- RLT-RL-003A && echo "RLT-RL-003A identical to the candidate" || { echo "RLT-RL-003A CHANGED since the candidate"; ok=DIFFERENT; }
  git -C "$R" diff --quiet $BASE HEAD -- . ':!RLT-RL-003A' ':!RLT-RL-ACCEPT-003A' && echo "every earlier folder unchanged since $BASE" || { echo "earlier folders CHANGED"; ok=DIFFERENT; }
  # Correction 002: portable seal against the files git tracks at each folder's sealing commit
  python3 -I "$HERE/tools/seal_check.py" "$R" RLT-RL-001E=$BASE RLT-RL-002=$BASE RLT-RL-ACCEPT-002=$BASE RLT-RL-003A=$CAND RLT-RL-ACCEPT-003A=HEAD > "$OUT/seal-check.json"
  tail -1 "$OUT/seal-check.json"; tail -1 "$OUT/seal-check.json" | grep -qx 'SEAL=SAME' || ok=DIFFERENT
  python3 -I -c "import json,sys; t=open(sys.argv[1]).read(); r=json.loads(t[:t.rindex('}')+1])
for d,v in r.items(): print(d, v.get('result'), 'verified', v.get('verified'), 'excluded', [x['path'] for x in v.get('excluded_generated',[])], 'problems', v.get('problems'))" "$OUT/seal-check.json"
  n=$(ls "$EV/superseded" | wc -l); echo "superseded evidence files: $n"; [ "$n" -eq 4 ] || ok=DIFFERENT
  python3 -I "$R/RLT-RL-001BD-ACCEPTANCE/tools/quotation.py" "$R" $BASE || ok=DIFFERENT
  echo "RESULT=$ok"; }

st_seal_tests() { python3 -I "$HERE/tools/seal_tests.py" "$R" "$W/sealtests" $CAND $BASE > "$OUT/seal-tests.json"; tail -1 "$OUT/seal-tests.json" | sed 's/SEAL_TESTS=PASS/RESULT=SAME/; s/SEAL_TESTS=FAIL/RESULT=DIFFERENT/'; }
st_build() {
  set -e; mkdir -p "$W/up" "$W/ext"
  for x in "3SAT:$PIN_3SAT" "pvnp:$PIN_PVNP" "relational-lysis-primitive:$PIN_PRIM"; do n=${x%%:*}; c=${x##*:}
    [ -d "$W/up/$n" ] || git clone -q "https://github.com/thinkthoughts/$n" "$W/up/$n"; git -C "$W/up/$n" checkout -q --detach "$c"
    [ "$(git -C "$W/up/$n" rev-parse HEAD)" = "$c" ] || { echo "$n not at pin"; exit 1; }; done
  [ -d "$W/ext/cadical" ] || git clone -q https://github.com/arminbiere/cadical "$W/ext/cadical"
  git -C "$W/ext/cadical" checkout -q --detach $PIN_CADICAL
  [ -x "$W/ext/cadical/build/cadical" ] || (cd "$W/ext/cadical" && ./configure > /dev/null && make -j2 > /dev/null)
  [ -d "$W/ext/drat-trim" ] || git clone -q https://github.com/marijnheule/drat-trim "$W/ext/drat-trim"
  git -C "$W/ext/drat-trim" checkout -q --detach $PIN_DRAT; gcc -O2 -o "$W/ext/drat-trim/drat-trim" "$W/ext/drat-trim/drat-trim.c"
  rm -rf "$W/rl3-parent"; mkdir -p "$W/rl3-parent"; cp -r "$R/RLT-RL-002" "$W/rl3-parent/"
  mkdir -p "$T"; cp -r "$RL3/tools" "$T/"; mkdir -p "$T/c"; cp "$RL3"/c/*.c "$T/c/"
  (cd "$T/c" && gcc -O2 -march=native -w -o mc mc.c && gcc -O2 -w -o runner runner.c && gcc -O2 -shared -fPIC -o shim.so shim.c -ldl && gcc -O2 -o check_model check_model.c)
  { echo "{"; for b in "$W/ext/cadical/build/cadical" "$W/ext/drat-trim/drat-trim" "$T/c/mc" "$T/c/runner" "$T/c/shim.so" "$T/c/check_model"; do
      echo "\"$(basename "$b")\": \"$(sha256sum "$b" | cut -c1-64)\","; done
    echo "\"python\": \"$(python3 -V 2>&1)\", \"gcc\": \"$(gcc --version | head -1)\"}"; } > "$OUT/binaries.json"
  cat "$OUT/binaries.json"
  echo "binary digests depend on the compiler; the developer's are in RLT-RL-003A/evidence/env.json and are reported, not compared"
  echo "RESULT=SAME"; }

st_gen() {
  rm -rf "$W/inst"; python3 -I "$T/tools/gen.py" "$W/up" "$W/rl3-parent" "$W/inst" "$T/c/mc" || { echo "RESULT=FAILED"; return; }
  a=$(sha256sum < "$W/inst/instances.jsonl" | cut -c1-64); b=$(sha256sum < "$EV/instances.jsonl" | cut -c1-64)
  echo "instances $a sealed $b"; [ "$a" = "$b" ] && echo "RESULT=SAME" || echo "RESULT=DIFFERENT"; }

# resumable: run_all reuses every logged run and rebuilds series stops from them
st_run() {
  # Correction 001 D-2: validate every logged record before the sealed run_all.py reuses it
  python3 -I "$HERE/tools/resume_check.py" "$OUT" "$W" "$T" "$(git -C "$R" rev-parse HEAD)" $CAND || { echo "RESULT=FAILED"; return; }
  python3 -I "$T/tools/run_all.py" "$W" "$T" && echo "RESULT=SAME" || echo "RESULT=FAILED"; }
# not resumable inside, cheap: rerun whole after the runs, so K-6 sees the final state of the clones
st_controls() { rm -f "$W/out/controls.jsonl"; python3 -I "$T/tools/controls.py" "$W" "$T" "{\"3SAT\":\"$PIN_3SAT\",\"pvnp\":\"$PIN_PVNP\",\"relational-lysis-primitive\":\"$PIN_PRIM\"}" && echo "RESULT=SAME" || echo "RESULT=FAILED"; }
st_pvnp() { rm -f "$W/out/pvnp.jsonl" "$W/out/prim.jsonl"; python3 -I "$T/tools/pvnp_prim.py" "$W" "$T" && echo "RESULT=SAME" || echo "RESULT=FAILED"; }
st_summarize() { python3 -I "$T/tools/summarize.py" "$W" "$T" > "$OUT/summarize-stdout.json" && echo "RESULT=SAME" || echo "RESULT=FAILED"; }
st_compare() {
  python3 -I "$HERE/tools/strict_verify.py" "$EV" "$W/out" --replay-python "$(python3 -V 2>&1)" > "$OUT/compare-strict.json"
  python3 -I "$RL3/tools/verify.py" "$EV" "$W/out" > "$OUT/compare-sealed-verify.json" 2>&1 || true
  echo "sealed verify.py, for the record only: $(tail -1 "$OUT/compare-sealed-verify.json")"
  v=$(tail -1 "$OUT/compare-strict.json"); echo "strict: $v"; echo "RESULT=${v#VERDICT=}"; }
st_k7() { python3 -I "$RL3/tools/verify.py" --tamper "$EV" "$W/k7" | tail -2; python3 -I "$RL3/tools/verify.py" --tamper "$EV" "$W/k7" | tail -1 | sed 's/K7=PASS/RESULT=SAME/; s/K7=FAIL/RESULT=DIFFERENT/'; }
st_comparator_tests() { python3 -I "$HERE/tools/comparator_tests.py" "$R" "$W/ctests" > "$OUT/comparator-tests.json"; tail -1 "$OUT/comparator-tests.json" | sed 's/STRICT_TESTS=PASS/RESULT=SAME/; s/STRICT_TESTS=FAIL/RESULT=DIFFERENT/'; }
st_correction_tests() { python3 -I "$HERE/tools/correction_tests.py" "$R" "$W/corrtests" > "$OUT/correction-tests.json"; tail -1 "$OUT/correction-tests.json" | sed 's/CORRECTION_TESTS=PASS/RESULT=SAME/; s/CORRECTION_TESTS=FAIL/RESULT=DIFFERENT/'; }
st_bookkeeping() {
  f="$OUT/bookkeeping-verdict.txt"
  if [ -f "$f" ]; then cat "$f"; head -1 "$f" | grep -q '^AGREED' && echo "RESULT=SAME" || echo "RESULT=DIFFERENT"
  else echo "awaiting the acceptor: read RLT-RL-ACCEPT-003A/BOOKKEEPING-REVIEW.md, then write $f"; echo "RESULT=BLOCKED"; fi; }

receipt() {
  # Correction 001 D-1: five separate sections; see CORRECTION-001.md for what ACCEPTANCE=SAME means
  python3 -I "$HERE/tools/receipt.py" "$OUT" $CAND "$(git -C "$R" rev-parse HEAD)" $ALL
  { printf "host\t%s\n" "$(uname -srm)"; printf "python\t%s\n" "$(python3 -V 2>&1)"; printf "gcc\t%s\n" "$(gcc --version | head -1)"; } >> "$OUT/receipt.tsv"; }

archive() {
  a="$OUT/rlt-rl-003a-acceptance.tar.gz"
  tmp=$(mktemp "${TMPDIR:-/tmp}/rl3a-archive.XXXXXX")
  tar -C "$OUT" -czf "$tmp" --exclude=work/up --exclude=work/ext --exclude=work/tmp --exclude=work/k7 --exclude=work/ctests --exclude=work/corrtests --exclude=work/sealtests --exclude='*.tar.gz' --exclude='*.tar.gz.sha256' . && mv "$tmp" "$a"
  (cd "$OUT" && sha256sum "$(basename "$a")" > "$(basename "$a").sha256" && cat "$(basename "$a").sha256"); }

if [ "${1:-}" = status ]; then
  for s in $ALL; do printf "%-18s %s\n" "$s" "$(res $s)"; done
  for f in c py controls pvnp; do printf "%-10s %s records\n" "$f" "$( [ -f "$W/out/$f.jsonl" ] && wc -l < "$W/out/$f.jsonl" || echo 0)"; done
  exit 0
fi
FORCED=${*:-}
for s in $FORCED; do case " $ALL " in *" $s "*) ;; *) echo "unknown stage: $s (stages: $ALL; or status)"; exit 2;; esac; done
for s in ${FORCED:-$ALL}; do
  if [ -z "$FORCED" ] && [ "$(res $s)" = SAME ]; then echo "$s: SAME (kept)"; continue; fi
  t0=$(date +%s)
  if [ "$s" != preflight ] && ! pycheck > "$OUT/$s.log" 2>&1; then echo "RESULT=FAILED" >> "$OUT/$s.log"
  else ( "st_$(echo $s | tr - _)" ) > "$OUT/$s.log" 2>&1; fi
  echo $(( $(date +%s) - t0 )) > "$OUT/$s.wall"
  r=$(grep '^RESULT=' "$OUT/$s.log" | tail -1 | cut -d= -f2); echo "${r:-FAILED}" > "$OUT/$s.result"; echo "$s: ${r:-FAILED}"
  case "$s" in preflight|seal|seal-tests|build|gen) [ "${r:-FAILED}" = SAME ] || { echo "stopping: $s must be SAME before measurement"; receipt; archive; exit 1; };; esac
done
receipt; archive

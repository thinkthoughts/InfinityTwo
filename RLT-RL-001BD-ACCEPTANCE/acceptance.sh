#!/bin/sh
# RLT-RL-001B to 001D2 — consolidated independent acceptance. Run from a clean full clone, as a normal user.
#
#   sh RLT-RL-001BD-ACCEPTANCE/acceptance.sh OUT_DIR
#
# Needs git, python3 (3.9+) with numpy, Rust 1.97.0 (rustup), 6 GB of free memory, 14 GB of disk, network. Writes only to OUT_DIR.
#   RL_COMMIT     expected commit of this branch (recommended)
#   RL_LEAN_BIN   bin directory of the official Lean 4.37.0-rc1; unset: downloaded and digest-checked (needs zstd)
#   RL_HEAT_LAKE  optional: an existing RLT-RL-001A/lean/heat/.lake holding the pinned Mathlib build; unset: fetched
#   RL_RLT, RL_RLT_RV   optional local clones to fetch the pins from; unset: github.com
#   RLT_SDK_OXILEAN_VERIFY, RLT_SDK_NANODA_PINNED, RLT_SDK_NANODA_PATCHED   the accepted backends, provenance files beside them; unset: NOT_RUN
#
# RL_ACCEPTANCE=PASS (exit 0): all twelve stages PASS, evidence sealed, archive read back. INCOMPLETE (exit 3): nothing failed, a stage
# was not run. FAIL (exit 1): anything else. The verdict is in OUT_DIR.receipt.txt beside OUT_DIR.tar.gz.
set -u
[ $# -eq 1 ] || { sed -n '2,17p' "$0" >&2; exit 64; }
HERE=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$HERE/.." && pwd); mkdir -p "$1"; OUT=$(cd "$1" && pwd)
[ -z "$(ls -A "$OUT")" ] && [ ! -e "$OUT.tar.gz" ] && [ ! -e "$OUT.receipt.txt" ] || { echo "$OUT is not empty, or its archive or receipt exists" >&2; exit 64; }
A="$ROOT/RLT-RL-001A"; B="$ROOT/RLT-RL-001B"; C="$ROOT/RLT-RL-001C"; D="$ROOT/RLT-RL-001D"; D2="$ROOT/RLT-RL-001D2"; T="$OUT/stages.tsv"; : > "$T"
BASE=74376ec1a459808162b7cea9d1899d0ca6efb852; RLT_PIN=6514e29a59e2805b7feded176763318afe05b1d5; RV_PIN=5b8a95e3541be478cee18e3a52305681daa41641
LEAN_URL=https://github.com/leanprover/lean4/releases/download/v4.37.0-rc1/lean-4.37.0-rc1-linux.tar.zst
LEAN_SHA=2e1bbb832870bb81b7131cb70b13aec2cc7ed9f22e2bdbb236b86076ae20382d; export PYTHONDONTWRITEBYTECODE=1
row() { printf '%s\t%s\t%s\n' "$1" "$2" "$3" >> "$T"; printf '%-20s %-8s %s\n' "$1" "$2" "$3"; }
stage() { n=$1; note=$2; shift 2; ( set -e; "$@" ) > "$OUT/$n.log" 2>&1; c=$?; [ $c -eq 0 ] && row "$n" PASS "$note" || row "$n" FAIL "exit $c, see $n.log"; return $c; }
same() { cmp "$1" "$2" || return 1; echo "same: $2"; }
names() { python3 -I -c "import json,sys; print(*json.load(open(sys.argv[1]))[sys.argv[2]])" "$HERE/targets.json" "$1"; }
pin() { git init -q "$1" && git -C "$1" fetch -q --depth 1 "$2" "$3" && git -C "$1" -c advice.detachedHead=false checkout -q FETCH_HEAD && [ "$(git -C "$1" rev-parse HEAD)" = "$3" ]; }

source_ok() {
  git -C "$ROOT" rev-parse HEAD; [ -z "$(git -C "$ROOT" status --porcelain)" ] || { echo "the checkout has changes"; return 1; }
  [ -z "${RL_COMMIT:-}" ] || [ "$(git -C "$ROOT" rev-parse HEAD)" = "$RL_COMMIT" ] || { echo "HEAD is not RL_COMMIT"; return 1; }
  git -C "$ROOT" merge-base --is-ancestor $BASE HEAD
  [ -z "$(git -C "$ROOT" diff --name-only $BASE HEAD | grep -v -E '^RLT-RL-001(B|C|D|D2|BD-ACCEPTANCE)/')" ] || { echo "accepted files changed"; return 1; }
  cd "$ROOT"; sha256sum -c "$HERE/SHA256SUMS" --quiet; [ "$(git ls-files RLT-RL-001B RLT-RL-001C RLT-RL-001D RLT-RL-001D2 RLT-RL-001BD-ACCEPTANCE | wc -l)" -eq "$(($(wc -l < "$HERE/SHA256SUMS") + 1))" ]
}
lean_ready() {
  if [ -z "${RL_LEAN_BIN:-}" ]; then
    curl -fsSL -o "$OUT/lean.tar.zst" "$LEAN_URL"; echo "$LEAN_SHA  $OUT/lean.tar.zst" | sha256sum -c -; zstd -dc "$OUT/lean.tar.zst" | tar -xf - -C "$OUT"; rm "$OUT/lean.tar.zst"; fi
  PATH="$LB:$PATH"; lean --version; lean --version | grep -q 0b77e12952ad39077d80d8bd6b66d601f225c321
  cp -r "$A/lean" "$OUT/lean"; cp "$B/witnesses/Witness.lean" "$C/controls/Controls.lean" "$D"/lean/*.lean "$D2"/lean/*.lean "$L/"
  printf 'import Finite\nimport Controls\n' > "$L/All.lean"; printf 'import Finite\nimport Controls\nimport Correspondence\n' > "$L/AllBD.lean"
  for m in Witness Finite Controls Fractions Correspondence All AllBD; do printf '\n[[lean_lib]]\nname = "%s"\n' $m >> "$L/lakefile.toml"; done
  (cd "$L" && lake build RLCore All AllBD)
  if [ -n "${RL_HEAT_LAKE:-}" ]; then ln -s "$RL_HEAT_LAKE" "$OUT/lean/heat/.lake"; else (cd "$OUT/lean/heat" && lake exe cache get); fi
  (cd "$OUT/lean/heat" && lake build RLHeat)
}
exports() {
  for m in RLCore Witness All AllBD; do (cd "$L" && lake env leanexport $m -- $(names $m)) > "$L/$m.ndjson"; done
  (cd "$OUT/lean/heat" && lake env leanexport RLHeat -- $(names RLHeat)) > "$L/RLHeat.ndjson"
  (cd "$L" && sha256sum RLCore.ndjson RLHeat.ndjson Witness.ndjson All.ndjson AllBD.ndjson) | tee "$OUT/exports.sha256"; same "$OUT/exports.sha256" "$HERE/exports.sha256"
}
inventory() {
  for m in RLCore RLHeat Witness; do python3 -I "$B/tools/inventory.py" "$L/$m.ndjson" $(names $m) > "$OUT/inventory-$m.json"; same "$OUT/inventory-$m.json" "$B/evidence/inventory-$m.json"; done
  for m in RLCore RLHeat; do PYTHONPATH="$OUT/rlt-rv/src" python3 "$B/tools/crosscheck.py" "$L/$m.ndjson" "$OUT/inventory-$m.json" "$A/evidence/lean/lean-audit.json"; done > "$OUT/crosscheck.txt"; same "$OUT/crosscheck.txt" "$B/evidence/crosscheck.txt"
}
reports() {
  python3 -I "$C/tools/report.py" "$L/All.ndjson" --demonstrations "$C/demonstrations.json" $(names Report) > "$OUT/report-finite.json"; same "$OUT/report-finite.json" "$C/evidence/report-finite.json"
  python3 -I "$C/tools/report.py" "$L/RLHeat.ndjson" $(names RLHeat) > "$OUT/report-heat.json"; same "$OUT/report-heat.json" "$C/evidence/report-heat.json"
}
finite() {
  python3 -I "$D/tools/check.py" "$L/All.ndjson" "$L" > "$OUT/checks-001D.json"; same "$OUT/checks-001D.json" "$D/evidence/checks.json"
  python3 -I "$D2/tools/check.py" "$L/AllBD.ndjson" "$L" > "$OUT/checks-001D2.json"; same "$OUT/checks-001D2.json" "$D2/evidence/checks.json"
}
rlt_source() {
  pin "$OUT/rlt" "${RL_RLT:-https://github.com/thinkthoughts/rlt}" $RLT_PIN; cd "$OUT/rlt"; CARGO_TARGET_DIR="$OUT/rlt-target" cargo build --release --locked
  for g in rlt006 rlt007s1 rlt007s2a rlt007s3 rlt007s4; do python3 -I scripts/gen-$g.py "$X"; done
  [ -z "$(git status --porcelain --untracked-files=no)" ] || { echo "the generators changed tracked files"; return 1; }; cp "$C/controls/L3.rlt" "$C/controls/R1.rlt" tests/
}
controls() {
  python3 "$C/controls/run.py" "$L/All.ndjson" "$OUT/rlt" "$X" > "$OUT/controls.json"; same "$OUT/controls.json" "$C/evidence/controls.json"
  python3 "$C/tools/rlt_report.py" "$OUT/rlt" "$X" tests/R1.rlt tests/L3.rlt > "$OUT/rlt-scratch.json"; same "$OUT/rlt-scratch.json" "$C/evidence/rlt-scratch.json"
}
library() {
  python3 "$C/tools/rlt_report.py" "$OUT/rlt" "$X" > "$OUT/rlt-library.json"; same "$OUT/rlt-library.json" "$C/evidence/rlt-library.json"
  python3 -I "$B/tools/finite_models.py" "$OUT/rlt" "$X" > "$OUT/finite-models.json"; same "$OUT/finite-models.json" "$B/evidence/finite-models.json"
  python3 -I -c "import json,sys; d=json.load(open(sys.argv[1]))['entries']; assert len(d)==159 and all(e['status']=='REPORTED' for e in d); print('159 of 159 reported')" "$OUT/rlt-library.json"
}

stage S01-SOURCE "checkout, accepted files, sealed evidence" source_ok   # plain calls: `set -e` is ignored inside a condition
[ $? -eq 0 ] || { echo "RL_ACCEPTANCE=FAIL"; exit 1; }
stage S02-QUOTATION "the author's comment is absent from history" python3 -I "$HERE/tools/quotation.py" "$ROOT" $BASE
L="$OUT/lean/core"; X="$OUT/rlt-target/release/rlt"; LB=${RL_LEAN_BIN:-$OUT/lean-4.37.0-rc1-linux/bin}
stage S03-LEAN "Lean 4.37.0-rc1; every module builds" lean_ready; PATH="$LB:$PATH"; export PATH
stage S04-EXPORTS "five exports with the registered digests" exports
pin "$OUT/rlt-rv" "${RL_RLT_RV:-https://github.com/thinkthoughts/rlt-rv}" $RV_PIN > "$OUT/rlt-rv.log" 2>&1
stage S05-INVENTORY "001B inventories and cross-check as recorded" inventory
stage S06-REPORTS "001C reports as recorded" reports
stage S07-FINITE "001D and 001D2 checks and faults as recorded" finite
stage S08-RLT-SOURCE "RLT at its pin; certificates regenerated" rlt_source
stage S09-CONTROLS "21 reporting controls as recorded" controls
stage S10-RLT-LIBRARY "159 library proofs, models and reports as recorded" library
if [ -z "${RLT_SDK_OXILEAN_VERIFY:-}" ] || [ -z "${RLT_SDK_NANODA_PINNED:-}" ] || [ -z "${RLT_SDK_NANODA_PATCHED:-}" ]; then row S11-REPLAY NOT_RUN "a backend is missing"; row S12-REPLAY-CONTROL NOT_RUN "a backend is missing"
elif python3 "$HERE/tools/replay.py" run "$OUT/rlt-rv" "$L/AllBD.ndjson" "$OUT/replay" "$RLT_SDK_OXILEAN_VERIFY" "$RLT_SDK_NANODA_PINNED" "$RLT_SDK_NANODA_PATCHED" > "$OUT/replay-run.log" 2>&1; then
  for s in "S11-REPLAY|every record accepted by three engines|" "S12-REPLAY-CONTROL|the exchanged proof rejected by three engines|--control"; do
    n=${s%%|*}; r=${s#*|}; python3 "$HERE/tools/replay.py" verify "$OUT/replay" ${r#*|} > "$OUT/$n.log" 2>&1; c=$?; v=$(sed -n 's/^REPLAY_VERDICT=//p' "$OUT/$n.log")
    case "$c/$v" in 0/VERIFIED) row "$n" PASS "${r%%|*}" ;; 3/TIMEOUT|3/UNSUPPORTED|3/NOT_RUN) row "$n" "$v" "see $n.log" ;; *) row "$n" FAIL "exit $c, verdict '$v'" ;; esac; done
else row S11-REPLAY FAIL "no replay record, see replay-run.log"; row S12-REPLAY-CONTROL FAIL "no replay record"; fi
python3 -I "$HERE/tools/finalize.py" "$OUT" "$ROOT"

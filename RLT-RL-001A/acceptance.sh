#!/bin/sh
# RLT-RL-001A — consolidated independent acceptance. Run from any clean checkout of branch rlt-rl-001a, as a normal user.
#
#   sh RLT-RL-001A/acceptance.sh OUT_DIR
#
# Needs git, python3 (3.8+), about 90 minutes, 6 GB of free memory, 12 GB of disk, network to github.com. Writes only to OUT_DIR and to lean/*/.lake.
#   RL_COMMIT                  expected 40-hex commit of this branch (recommended: refuses any other HEAD)
#   RL_LEAN_BIN                bin directory of the official Lean 4.37.0-rc1 (lean, lake, leanexport); unset: downloaded and digest-checked
#   RL_CORE_ONLY=1             skip the Mathlib module (saves about 6 GB); the result can then be INCOMPLETE at best
#   RL_SKIP_H=1                skip the 65-fault audit and its classification (about 55 minutes); INCOMPLETE at best
#   RL_RLT_RV                  clean checkout of thinkthoughts/rlt-rv at 5b8a95e3541be478cee18e3a52305681daa41641; unset: fetched
#   RLT_SDK_OXILEAN_VERIFY, RLT_SDK_OXILEAN_PROVENANCE, RLT_SDK_NANODA_PINNED, RLT_SDK_NANODA_PATCHED   the accepted backends; unset: NOT_RUN
#
# RL_ACCEPTANCE=PASS (exit 0): every stage PASS. INCOMPLETE (exit 3): nothing failed, something was NOT_RUN. FAIL (exit 1).
set -u
[ $# -eq 1 ] || { sed -n '2,17p' "$0" >&2; exit 64; }
HERE=$(cd "$(dirname "$0")" && pwd); ROOT=$(cd "$HERE/.." && pwd); mkdir -p "$1"; OUT=$(cd "$1" && pwd)
[ -z "$(ls -A "$OUT")" ] || { echo "$OUT is not empty" >&2; exit 64; }
PY=${PYTHON:-python3}; EV="$HERE/evidence"; UP="$OUT/upstream"; T="$OUT/stages.tsv"; : > "$T"
COMMIT=b79c4275c2fe1aa81ced189aba3a7786e02d363b; TREE=50dab2c882cd75affa412050538b3d8749afcf8e
RV_COMMIT=5b8a95e3541be478cee18e3a52305681daa41641
LEAN_URL=https://github.com/leanprover/lean4/releases/download/v4.37.0-rc1/lean-4.37.0-rc1-linux.tar.zst
LEAN_SHA=2e1bbb832870bb81b7131cb70b13aec2cc7ed9f22e2bdbb236b86076ae20382d
row() { printf '%s\t%s\t%s\n' "$1" "$2" "$3" >> "$T"; printf '%-22s %-8s %s\n' "$1" "$2" "$3"; }
stage() { n=$1; note=$2; shift 2; "$@" > "$OUT/$n.log" 2>&1; c=$?; [ $c -eq 0 ] && row "$n" PASS "$note" || row "$n" FAIL "exit $c, see $n.log"; return $c; }

source_ok() {
  git -C "$ROOT" rev-parse HEAD && git -C "$ROOT" status --porcelain --untracked-files=no
  [ -z "$(git -C "$ROOT" status --porcelain --untracked-files=no)" ] || { echo "tracked files changed"; return 1; }
  [ -z "${RL_COMMIT:-}" ] || [ "$(git -C "$ROOT" rev-parse HEAD)" = "$RL_COMMIT" ] || { echo "HEAD is not RL_COMMIT"; return 1; }
  (cd "$HERE" && sha256sum -c SHA256SUMS --quiet) || return 1
  git init -q "$UP" && git -C "$UP" fetch -q --depth 1 https://github.com/theorem46/InfinityTwo "$COMMIT" && git -C "$UP" -c advice.detachedHead=false checkout -q FETCH_HEAD || return 1
  [ "$(git -C "$UP" rev-parse HEAD)" = "$COMMIT" ] && [ "$(git -C "$UP" rev-parse 'HEAD^{tree}')" = "$TREE" ]
}
tests_reject_upstream() {
  INFINITYTWO_SCRIPTS="$UP/Scripts" "$PY" -m unittest "$ROOT/tests/test_contracts.py"; [ $? -eq 1 ]
}
patch_scope() {  # the corrections touch Scripts/ and tests/ only, and leave the published logs and README alone
  for f in README.md LICENSE .gitignore; do cmp "$ROOT/$f" "$UP/$f" || return 1; done
  diff -r "$ROOT/Experiment Logs" "$UP/Experiment Logs" && (cd "$UP" && git apply --check "$HERE/corrections/0001-upstream-candidate.patch") && cp -r "$UP" "$OUT/patched" \
    && (cd "$OUT/patched" && git apply "$HERE/corrections/0001-upstream-candidate.patch") && diff -r "$OUT/patched/Scripts" "$ROOT/Scripts" && diff -r "$OUT/patched/tests" "$ROOT/tests"
}
lean_ready() {
  if [ -n "${RL_LEAN_BIN:-}" ]; then PATH="$RL_LEAN_BIN:$PATH"; else
    command -v zstd >/dev/null || { echo "zstd is needed to unpack Lean, or set RL_LEAN_BIN"; return 1; }
    curl -fsSL -o "$OUT/lean.tar.zst" "$LEAN_URL" && echo "$LEAN_SHA  $OUT/lean.tar.zst" | sha256sum -c - && zstd -dc "$OUT/lean.tar.zst" | tar -xf - -C "$OUT" || return 1
    rm "$OUT/lean.tar.zst"; PATH="$OUT/lean-4.37.0-rc1-linux/bin:$PATH"; fi
  export PATH; lean --version && lean --version | grep -q 0b77e12952ad39077d80d8bd6b66d601f225c321
}

export PYTHONDONTWRITEBYTECODE=1
if ! stage S01-SOURCE "branch, sealed evidence, upstream pin" source_ok; then echo "RL_ACCEPTANCE=FAIL" | tee "$OUT/result.txt"; exit 1; fi
H=""; N="259 checks, 65 faults, logs identical"; [ -z "${RL_SKIP_H:-}" ] || { H=--skip-h; N="234 checks without Appendix H, logs identical"; }
stage S02-BASELINE "$N" "$PY" -I "$HERE/baseline/run_baseline.py" "$UP" "$OUT/baseline" $H
stage S03-PATCH-SCOPE "corrections apply to the pin; logs and README untouched" patch_scope
stage S04-CANDIDATE "corrected tree gives the published logs" "$PY" -I "$HERE/baseline/run_baseline.py" "$ROOT" "$OUT/candidate" --candidate $H
if [ -n "${RL_SKIP_H:-}" ]; then row S02H-FAULT-AUDIT NOT_RUN "RL_SKIP_H set"; row S05-FAULT-CLASSES NOT_RUN "RL_SKIP_H set"; else
  classes() { "$PY" -I "$HERE/baseline/classify_faults.py" "$UP/Scripts" "$OUT/fault-classes-upstream.json" && "$PY" -I "$HERE/baseline/classify_faults.py" "$ROOT/Scripts" "$OUT/fault-classes-candidate.json" \
    && "$PY" -I "$HERE/check.py" classes "$OUT" "$EV"; }
  stage S05-FAULT-CLASSES "how each fault is detected, as recorded" classes; fi
probes() { "$PY" -I "$HERE/controls/probes.py" "$UP/Scripts" "$OUT/probes-upstream.json" && "$PY" -I "$HERE/controls/probes.py" "$ROOT/Scripts" "$OUT/probes-candidate.json" \
  && "$PY" -I "$HERE/controls/found_later.py" "$UP/Scripts" "$OUT/found-later-upstream.json" && "$PY" -I "$HERE/controls/found_later.py" "$ROOT/Scripts" "$OUT/found-later-candidate.json" && "$PY" -I "$HERE/check.py" probes "$OUT" "$EV"; }
stage S06-PROBES "H-1 to H-8, X-1 to X-3, as recorded" probes
stage S07-CONTROLS "N-1, N-3, N-4" "$PY" -I "$HERE/controls/negative.py" "$UP" "$OUT/negative.json"
stage S08-TESTS "regression tests pass" "$PY" -m unittest "$ROOT/tests/test_contracts.py"
stage S09-TESTS-REJECT "the same tests fail on upstream (N-8)" tests_reject_upstream
comparators() { "$PY" -I "$HERE/comparators/compare.py" "$UP/Scripts" "$OUT/comparators.json" && "$PY" -I "$HERE/check.py" comparators "$OUT" "$EV"; }
stage S10-COMPARATORS "exact outputs equal, operation counts as recorded" comparators
if stage S11-LEAN-TOOLCHAIN "official Lean 4.37.0-rc1" lean_ready; then
  if [ -n "${RL_LEAN_BIN:-}" ]; then PATH="$RL_LEAN_BIN:$PATH"; else PATH="$OUT/lean-4.37.0-rc1-linux/bin:$PATH"; fi; export PATH
  lean_audit() { if [ -n "${RL_CORE_ONLY:-}" ]; then set -- --core-only; else (cd "$HERE/lean/heat" && lake exe cache get) || return 1; set --; fi
    "$PY" -I "$HERE/lean/audit.py" "$OUT/lean" --expect-exports "$EV/exports.json" "$@"; }
  stage S12-LEAN "proofs, axioms, export digests, N-5, N-6" lean_audit; L=$?
  [ -z "${RL_CORE_ONLY:-}" ] || row S12M-MATHLIB NOT_RUN "RL_CORE_ONLY set"
else L=1; row S12-LEAN NOT_RUN "no toolchain"; fi
if [ -z "${RLT_SDK_OXILEAN_VERIFY:-}" ] || [ -z "${RLT_SDK_NANODA_PINNED:-}" ]; then row S13-REPLAY NOT_RUN "RLT_SDK_OXILEAN_VERIFY and RLT_SDK_NANODA_PINNED are needed"
elif [ $L -ne 0 ]; then row S13-REPLAY NOT_RUN "no accepted export"
else
  RV=${RL_RLT_RV:-}
  replay() {
    if [ -z "$RV" ]; then RV="$OUT/rlt-rv"; git init -q "$RV" && git -C "$RV" fetch -q --depth 1 https://github.com/thinkthoughts/rlt-rv "$RV_COMMIT" && git -C "$RV" -c advice.detachedHead=false checkout -q FETCH_HEAD || return 1; fi
    set --; [ -z "${RL_CORE_ONLY:-}" ] || set -- --only RLCore
    [ -z "${RLT_SDK_NANODA_PATCHED:-}" ] || set -- "$@" --nanoda-patched "$RLT_SDK_NANODA_PATCHED"
    [ -z "${RLT_SDK_OXILEAN_PROVENANCE:-}" ] || set -- "$@" --oxilean-provenance "$RLT_SDK_OXILEAN_PROVENANCE"
    "$PY" "$HERE/reciprocal/replay.py" --rlt-rv "$RV" --exports "$OUT/lean" --out "$OUT/replay" --oxilean "$RLT_SDK_OXILEAN_VERIFY" --nanoda-pinned "$RLT_SDK_NANODA_PINNED" "$@" \
      && "$PY" -I "$HERE/check.py" replay "$OUT" "$EV"
  }
  stage S13-REPLAY "OxiLean and Nanoda on the same export bytes, as recorded" replay
  [ -n "${RLT_SDK_NANODA_PATCHED:-}" ] || row S13S-SENSITIVITY NOT_RUN "RLT_SDK_NANODA_PATCHED unset"
fi
if grep -q "	FAIL	" "$T"; then R=FAIL; X=1; elif grep -q "	NOT_RUN	" "$T"; then R=INCOMPLETE; X=3; else R=PASS; X=0; fi
{ echo "RL_ACCEPTANCE=$R"; echo "commit $(git -C "$ROOT" rev-parse HEAD)"; echo "host $(uname -srm)"; "$PY" --version; } > "$OUT/result.txt"
rm -f "$OUT"/lean/*.ndjson
(cd "$OUT" && find . -type f ! -path './upstream/*' ! -path './patched/*' ! -path './rlt-rv/*' ! -path './lean-4.37.0-rc1-linux/*' ! -name SHA256SUMS -print0 | sort -z | xargs -0 sha256sum > SHA256SUMS)
tar -czf "$OUT.tar.gz" -C "$OUT" --exclude=./upstream --exclude=./patched --exclude=./rlt-rv --exclude=./lean-4.37.0-rc1-linux . && sha256sum "$OUT.tar.gz"
echo "RL_ACCEPTANCE=$R"; exit $X

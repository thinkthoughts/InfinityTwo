#!/bin/sh
# One stage of the RLT-RL-001E / RLT-RL-002 consolidated acceptance. Called by accept.sh under rbound.py.
#   sh stage.sh NAME OUT          last line: RESULT SAME | DIFFERENT | NOT_RUN | BLOCKED, with a note
set -u
A=$(cd "$(dirname "$0")" && pwd); R=$(cd "$A/.." && pwd); N=$1; OUT=$2; W="$OUT/$N"; mkdir -p "$W"
E="$R/RLT-RL-001E"; F="$R/RLT-RL-002"; ok=0
P3=348d7a258546cbcd83fa00bd0e8013d37cedd1d5; PV=1c6810de094eb55497c94e315417175d88ae46fa; PP=cded662d138f7c1e62d37df9da932cbfbdb7a03a
cmp2() { python3 -I "$A/compare2.py" "$@" || ok=1; }
need() { for v in "$@"; do eval "x=\${$v:-}"; [ -n "$x" ] || { echo "RESULT BLOCKED $v unset"; exit 0; }; done; }
fin() { [ $ok -eq 0 ] && echo "RESULT SAME" || echo "RESULT DIFFERENT"; exit 0; }
rltclone() {  # a scratch RLT at 6514e29 for this stage, with the generated certificates its library cites, as in 001BD's acceptance
  need RL_RLT_SRC RL_RLT_EXE; rm -rf "$W/rlt"; git clone -q "$RL_RLT_SRC" "$W/rlt" && git -C "$W/rlt" -c advice.detachedHead=false checkout -q 6514e29a59e2805b7feded176763318afe05b1d5 || { echo "RESULT BLOCKED rlt clone"; exit 0; }
  (cd "$W/rlt" && for g in rlt006 rlt007s1 rlt007s2a rlt007s3 rlt007s4; do python3 -I scripts/gen-$g.py "$RL_RLT_EXE" > /dev/null || exit 1; done) || { echo "RESULT BLOCKED rlt generators"; exit 0; }
  [ -z "$(git -C "$W/rlt" status --porcelain --untracked-files=no)" ] || { echo "RESULT BLOCKED the generators changed tracked files"; exit 0; }; }
leanproj() {  # the 001A Lean project with Mathlib's packages linked in; this project's own libraries are built fresh in OUT
  need RL_LEAN_BIN RL_HEAT_LAKE; L="$OUT/lean"
  if [ ! -d "$L" ]; then cp -r "$R/RLT-RL-001A/lean" "$L" && mkdir -p "$L/heat/.lake" && ln -s "$RL_HEAT_LAKE/packages" "$L/heat/.lake/packages"
    cp "$E/lean/FinSat.lean" "$E/lean/FinSatControl.lean" "$F/lean/Compose.lean" "$L/heat/"
    printf '\n[[lean_lib]]\nname = "FinSat"\n\n[[lean_lib]]\nname = "Compose"\n' >> "$L/heat/lakefile.toml"; fi; }
archives() {  # pinned clones of the three archives and the primitive's Python
  S="$OUT/archives"; mkdir -p "$S"
  for x in "3sat $P3" "pvnp $PV" "relational-lysis-primitive $PP"; do set -- $x
    [ -d "$S/$1" ] || { git clone -q "https://github.com/thinkthoughts/$1" "$S/$1" && git -C "$S/$1" -c advice.detachedHead=false checkout -q "$2"; } || { echo "RESULT BLOCKED clone $1"; exit 0; }; done
  [ -x "$S/prim244/bin/python" ] || { python3 -m venv "$S/prim244" && "$S/prim244/bin/pip" -q install numpy==2.4.4 sympy==1.14.0 mpmath==1.3.0; } || { echo "RESULT BLOCKED pip"; exit 0; }
  printf '{"3sat": ["%s", "%s", "/usr/bin/python3"], "pvnp": ["%s", "%s", "/usr/bin/python3"], "primitive": ["%s", "%s", "%s"]}' \
    "$S/3sat" $P3 "$S/pvnp" $PV "$S/relational-lysis-primitive" $PP "$S/prim244/bin/python" > "$S/archives.json"; }
replay() {  # export NAME LIBRARY DECLS... then replay with the three engines and the control TARGET SOURCE
  need RLT_SDK_OXILEAN_VERIFY RLT_SDK_NANODA_PINNED RLT_SDK_NANODA_PATCHED RL_RLT_RV
  python3 "$E/tools/lean_replay.py" "$RL_RLT_RV" "$1" "$RLT_SDK_OXILEAN_VERIFY" "$RLT_SDK_NANODA_PINNED" "$RLT_SDK_NANODA_PATCHED" "$2" "$3" "$4" > "$W/replay.log" 2>&1; }
case "$N" in
seal)
  for d in RLT-RL-001E RLT-RL-002 RLT-RL-ACCEPT-002; do (cd "$R/$d" && sha256sum -c --quiet SHA256SUMS) > "$W/$d.sums.txt" 2>&1 && echo "$d sums ok" || { echo "$d sums FAILED"; ok=1; }; done
  git -C "$R" merge-base --is-ancestor e6cea62a198a6f485364864ce99bd822a8c86321 HEAD || { echo "not based on e6cea62"; ok=1; }
  git -C "$R" diff --quiet e6cea62a198a6f485364864ce99bd822a8c86321 HEAD -- . ':!RLT-RL-001E' ':!RLT-RL-002' ':!RLT-RL-ACCEPT-002' && echo "001A-D2 unchanged" || { echo "earlier stages CHANGED"; ok=1; }
  python3 -I "$R/RLT-RL-001BD-ACCEPTANCE/tools/quotation.py" "$R" e6cea62a198a6f485364864ce99bd822a8c86321 || ok=1
  fin;;
e-reproduce)
  rltclone; RLT_EXE="$RL_RLT_EXE" RLT="$W/rlt" sh "$E/reproduce.sh" "$W/out" > "$W/repro.txt" 2>&1; grep -q "^REPRODUCE=SAME" "$W/repro.txt" || ok=1; cat "$W/repro.txt"; fin;;
e-lean)
  leanproj; cd "$L/heat"; export PATH="$RL_LEAN_BIN:$PATH"
  lake build FinSat > "$W/build.log" 2>&1 || { echo "build failed"; ok=1; }
  lake env lean "$E/lean/Axioms.lean" > "$W/axioms.txt" 2>&1; cmp -s "$W/axioms.txt" "$E/evidence/lean/axioms.txt" && echo "axioms same" || { echo "axioms DIFFERENT"; ok=1; }
  if lake env lean FinSatControl.lean > "$W/control.log" 2>&1; then echo "control ACCEPTED (must be rejected)"; ok=1; else echo "control rejected"; fi
  lake env leanexport FinSat -- FinSat.soundness FinSat.et1 FinSat.et2 FinSat.et2_card FinSat.et2_full FinSat.et2a FinSat.et2c FinSat.et3a FinSat.et3b \
    FinSat.et3b_neg FinSat.et3_bounded FinSat.ec5 FinSat.ec5_not_f1 FinSat.ec5_infinite FinSat.ec5_sizes FinSat.ec6 > "$W/FinSat.ndjson"
  [ "$(sha256sum < "$W/FinSat.ndjson" | cut -c1-64)" = "$(cut -c1-64 "$E/evidence/lean/exports.sha256")" ] && echo "export digest same" || { echo "export digest DIFFERENT"; ok=1; }
  replay "$W/FinSat.ndjson" FinSat.ec6 FinSat.et1 "$W/replay.json"; cmp2 lean-replay "$E/evidence/lean/replay.json" "$W/replay.json"; fin;;
e-reporter)
  rltclone; mkdir -p "$W/rlt/tests/rl001e"; cp "$E"/rlt/*.rlt "$E"/rlt-v2/*.rlt "$W/rlt/tests/rl001e/"
  (cd "$W/rlt" && python3 "$E/tools/rlt_report2.py" . "$RL_RLT_EXE" tests/rl001e-v2 $(ls tests/rl001e/*.rlt)) > "$W/rl001e.json"; cmp2 reporter2 "$E/evidence/reporter2/rl001e-and-controls.json" "$W/rl001e.json"
  (cd "$W/rlt" && python3 "$E/tools/rlt_report2.py" . "$RL_RLT_EXE" tests/rl001e-v2) > "$W/library.json"; cmp2 reporter2 "$E/evidence/reporter2/library.json" "$W/library.json"; fin;;
e-et7)
  rltclone; (cd "$W/rlt" && python3 "$E/tools/et7.py" . "$RL_RLT_EXE" "$R/RLT-RL-001C/evidence/rlt-library.json" tests/rl001e-et7) > "$W/et7.json" 2> "$W/et7.log"
  cmp2 et7 "$E/evidence/et7/et7.json" "$W/et7.json"; fin;;
r-reproduce)
  # RL_SKIP_H=1 leaves 3SAT Appendix H out of the replay (r-ws replays it). reproduce.sh then reports H as its only replay
  # difference; that one difference is accepted when the fresh replay indeed lacks H and every other comparison is same.
  RL_SKIP_H=1 sh "$F/reproduce.sh" "$W/out" > "$W/repro.txt" 2>&1; tail -20 "$W/repro.txt"
  python3 -I - "$W/repro.txt" "$W/out/rp-3sat/replay.json" <<'PY' || ok=1
import json, sys
rows = [json.loads(l) for l in open(sys.argv[1]) if l.startswith('{"kind"')]
skipped = "H_mutation_audit" not in json.load(open(sys.argv[2]))["programs"]
bad = [r for r in rows if not r["same"] and not (r["kind"] == "replay" and r["differences"] == ["H_mutation_audit"] and skipped)]
l2 = any(l.startswith("L-2 export digest same") for l in open(sys.argv[1]))
rp = [json.loads(l) for l in open(sys.argv[1]) if l.startswith('{"export_sha256"')]
l2 = l2 and len(rp) == 1 and all(v["all_pass"] for v in rp[0]["export"].values()) and all(v["rejected_exactly_target"] for v in rp[0]["control"].values())
print(f"comparisons {len(rows)}, H left to r-ws: {skipped}, other differences {len(bad)}, L-2 digest and replay same: {l2}")
sys.exit(bool(bad) or len(rows) != 9 or not l2)
PY
  fin;;
r-mutants2)
  archives; python3 -I "$F/tools/mutate2.py" "$F/mutants/mutants.json" "$W/mutants2.json" "$S/archives.json" > "$W/mutants2.log" 2>&1
  cmp2 mutants2 "$F/evidence/mutants2/mutants2.json" "$W/mutants2.json"; fin;;
r-hmatrix)
  archives; python3 -I "$F/tools/h_matrix.py" "$S/3sat" $P3 "$W/h-matrix.json" > "$W/h-matrix.log" 2>&1
  cmp2 hmatrix "$F/evidence/hmatrix/h-matrix.json" "$W/h-matrix.json"; fin;;
r-lean)
  leanproj; cd "$L/heat"; export PATH="$RL_LEAN_BIN:$PATH"
  lake build Compose > "$W/build.log" 2>&1 || { echo "build failed"; ok=1; }
  lake env lean "$F/lean/AxiomsCompose.lean" > "$W/axioms.txt" 2>&1; cmp -s "$W/axioms.txt" "$F/evidence/lean2/axioms.txt" && echo "axioms same" || { echo "axioms DIFFERENT"; ok=1; }
  lake env leanexport Compose -- Compose.go_sh Compose.go_count_disj Compose.compose_disj_one Compose.l1 Compose.l3_correct Compose.l3_size \
    Compose.l3_ordered Compose.l3_no_redundant Compose.l3_nodup Compose.rgo_count Compose.ce3 > "$W/Compose.ndjson"
  [ "$(sha256sum < "$W/Compose.ndjson" | cut -c1-64)" = "$(cut -c1-64 "$F/evidence/lean2/exports.sha256")" ] && echo "export digest same" || { echo "export digest DIFFERENT"; ok=1; }
  replay "$W/Compose.ndjson" Compose.ce3 Compose.l3_size "$W/replay.json"; cmp2 lean-replay "$F/evidence/lean2/replay.json" "$W/replay.json"; fin;;
r-diff)
  leanproj; archives; mkdir -p "$W/comp"; git -C "$S/3sat" show $P3:Scripts/composition.py > "$W/comp/composition.py"
  gcc -O2 -o "$W/ce1" "$F/ce1/ce1.c" || { echo "RESULT BLOCKED gcc"; exit 0; }
  [ -f "$L/heat/.lake/build/lib/lean/Compose.olean" ] || (cd "$L/heat" && PATH="$RL_LEAN_BIN:$PATH" lake build Compose > "$W/build.log" 2>&1)
  python3 -I "$F/tools/diff_lean.py" "$W/comp" "$L/heat" "$RL_LEAN_BIN" "$W/ce1" "$W/diff-lean.json" > "$W/diff.log" 2>&1
  cmp2 diff "$F/evidence/diff/diff-lean.json" "$W/diff-lean.json"; fin;;
r-a8)
  archives; python3 -I "$F/tools/a8_extend.py" "$S/3sat/Scripts/S_lighthouse.py" "$W/a8-extended.json" > "$W/a8.log" 2>&1; cmp2 a8 "$F/evidence/a8/a8-extended.json" "$W/a8-extended.json"; fin;;
r-ws)
  need RL_RV_SDK; archives; V="$RL_RV_SDK"
  python3 -I "$F/tools/ws002b.py" "$F/workspace-src" "$S/relational-lysis-primitive" $PP "$W/src" > "$W/digests.txt"
  (cd "$W/src/submission" && rm -f "$W/sub.zip" && zip -qr -X "$W/sub.zip" .)
  rm -rf "$W/ws"; $V init "$W/ws" --requirements "$W/src/requirements.json" --title "RLT-RL-002 Amendment 002: consolidated replay roster with primitive Appendix O" > "$W/ws.log" \
    && $V -w "$W/ws" import submission "$W/sub.zip" --reviewer published-logs --adapter euler1747 >> "$W/ws.log" \
    && $V -w "$W/ws" import checks "$W/src/checks.json" >> "$W/ws.log" && $V -w "$W/ws" validate >> "$W/ws.log" || { echo "RESULT BLOCKED workspace"; exit 0; }
  $V -w "$W/ws" reconcile --allow-exec --expect-requirements "$(cut -d' ' -f1 "$F/evidence/workspace-002b/registry-digests.txt")" \
    --expect-checks "$(cut -d' ' -f2 "$F/evidence/workspace-002b/registry-digests.txt")" > "$W/reconcile.log" 2>&1
  $V -w "$W/ws" report >> "$W/ws.log" 2>&1; cmp2 ws "$F/evidence/workspace-002b/reconciliation.json" "$W/ws/reports/reconciliation.json"; tail -4 "$W/reconcile.log"; fin;;
*) echo "RESULT NOT_RUN unknown stage $N";;
esac

#!/usr/bin/env bash
# Read-only integrity record for the RLT-RL-004B acceptance addendum.
# Usage: bash verify-addendum.sh [REPO_DIR]   (default: current directory)
# Checks, from git objects and the working tree: the three sealed folders at the
# reconciliation commit equal their frozen trees, their manifests verify with the
# pinned hashes, and nothing outside the 004B folders differs from the 004A base.
set -euo pipefail
R="${1:-.}"; cd "$R"
BASE=154b03662948aa7af94952a0f4930b409d94a7a8
CAND=5909125c80a85c9c082522ce3399cabeed8158fb
HARD=c9706bb05ccf7c7a79deaa88c5f00225bd0ee5b9
RECO=b70b75c674c8071251e70d15bd6c55ff4d44c571
fail=0
chk(){ if [ "$2" = "$3" ]; then echo "PASS $1"; else echo "FAIL $1 ($2 != $3)"; fail=1; fi; }
chk "candidate tree at reconciliation = candidate" "$(git rev-parse $RECO:RLT-RL-004B)" "$(git rev-parse $CAND:RLT-RL-004B)"
chk "candidate tree at HEAD = candidate" "$(git rev-parse HEAD:RLT-RL-004B)" "$(git rev-parse $CAND:RLT-RL-004B)"
chk "hardening tree at reconciliation = c9706bb" "$(git rev-parse $RECO:RLT-RL-004B-ACCEPT)" "$(git rev-parse $HARD:RLT-RL-004B-ACCEPT)"
chk "hardening tree at HEAD = c9706bb" "$(git rev-parse HEAD:RLT-RL-004B-ACCEPT)" "$(git rev-parse $HARD:RLT-RL-004B-ACCEPT)"
chk "reconciliation tree at HEAD = b70b75c" "$(git rev-parse HEAD:RLT-RL-004B-RECONCILE)" "$(git rev-parse $RECO:RLT-RL-004B-RECONCILE)"
for pair in "RLT-RL-004B 04e248ff5441b65d347b84a0a2d47ecb563bcfec37619031c90e70f364f7bdcb" \
            "RLT-RL-004B-ACCEPT 191872fd2bb41613d5460128e29ea4a25adb6d2c4cbbe24fcc11a7223c052d96" \
            "RLT-RL-004B-RECONCILE 24c10e9403d94a4f9b7849c3396339f925b76399280e2fe93d3a308159cb8153"; do
  set -- $pair
  chk "$1 manifest hash" "$(sha256sum "$1/SHA256SUMS" | cut -c1-64)" "$2"
  if (cd "$1" && sha256sum -c --quiet SHA256SUMS); then echo "PASS $1 manifest entries"; else echo "FAIL $1 manifest entries"; fail=1; fi
done
out=$(git diff --name-only $BASE HEAD -- . ':!RLT-RL-004B' ':!RLT-RL-004B-ACCEPT' ':!RLT-RL-004B-RECONCILE' ':!RLT-RL-004B-ACCEPTANCE-ADDENDUM')
chk "paths outside the four 004B folders changed since base" "${out:-none}" "none"
if [ -z "$(git status --porcelain -- . ':!RLT-RL-004B-ACCEPTANCE-ADDENDUM')" ]; then echo "PASS worktree clean outside the addendum"; else echo "FAIL worktree"; fail=1; fi
[ $fail = 0 ] && echo "RESULT INTACT" || { echo "RESULT ALTERED"; exit 1; }

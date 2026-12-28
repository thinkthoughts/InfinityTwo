#!/usr/bin/env bash
# Rebuilds RLT-RL-004A/SHA256SUMS from the files git tracks there (lesson L-2). Run from the repository root after git add.
set -euo pipefail
cd "$(git rev-parse --show-toplevel)/RLT-RL-004A"
git ls-files . | grep -vx 'SHA256SUMS' | LC_ALL=C sort | while read -r f; do sha256sum "$f" | sed 's#  #  ./#'; done > SHA256SUMS
echo "sealed $(wc -l < SHA256SUMS) files"

#!/usr/bin/env bash
# RLT-RL-004B acceptance reconciliation 001, read-only (ADDENDUM-001.md §6).
# usage: reconcile-r001.sh ARCHIVE ARCHIVE_SHA256 RECONCILE_COMMIT WORKDIR
# ARCHIVE is the existing acceptance-h001.tar.gz of the VPS run; ARCHIVE_SHA256 is the value that run printed.
# Runs no experiment and writes nothing outside WORKDIR; the archive is read, never changed.
set -euo pipefail
A=$(realpath "$1"); H=$2; C=$3; W=$(realpath -m "$4"); mkdir -p "$W"; cd "$W"
B=$(sha256sum "$A" | cut -d' ' -f1)
git clone -q https://github.com/thinkthoughts/InfinityTwo repo; git -C repo checkout -q "$C"
[ "$(git -C repo rev-parse HEAD)" = "$C" ] || { echo "HEAD is not $C"; exit 1; }
python3 -I -B repo/RLT-RL-004B-RECONCILE/tools/reconcile_r001.py repo "$A" "$H" "$W/out" c9706bb05ccf7c7a79deaa88c5f00225bd0ee5b9 "$C"
[ "$(sha256sum "$A" | cut -d' ' -f1)" = "$B" ] && echo "ARCHIVE UNCHANGED BY THE RECONCILIATION ($B)" | tee -a "$W/out/reconciliation.tsv"
[ -z "$(git -C repo status --porcelain --ignored)" ] && echo "CHECKOUT=CLEAN" | tee -a "$W/out/reconciliation.tsv"
sha256sum "$W/out/reconciliation.json" "$W/out/reconciliation.tsv"

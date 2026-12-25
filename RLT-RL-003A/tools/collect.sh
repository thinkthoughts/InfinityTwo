#!/bin/sh
# Copy a finished developer run into RLT-RL-003A/evidence and seal the folder.  usage: collect.sh WORK RL3
set -eu
W=$1; RL3=$2; E="$RL3/evidence"
rm -rf "$E"; mkdir -p "$E/superseded"
for f in oracle sat closing c py controls pvnp prim certs; do cp "$W/out/$f.jsonl" "$E/"; done
cp "$W/out/summary.json" "$W/out/tables.md" "$E/"
cp "$W"/out/*superseded*.jsonl "$E/superseded/"
cp "$W/inst/instances.jsonl" "$E/"
{ echo "{"
  echo "\"python\": \"$(python3 -V 2>&1)\", \"gcc\": \"$(gcc --version | head -1)\", \"uname\": \"$(uname -srm)\","
  echo "\"cpus\": $(nproc), \"mem_kib\": $(awk '/MemTotal/{print $2}' /proc/meminfo),"
  echo "\"upstream\": {\"3SAT\": \"$(git -C "$W/up/3SAT" rev-parse HEAD)\", \"pvnp\": \"$(git -C "$W/up/pvnp" rev-parse HEAD)\", \"relational-lysis-primitive\": \"$(git -C "$W/up/relational-lysis-primitive" rev-parse HEAD)\"},"
  echo "\"cadical\": \"$(git -C "$W/ext/cadical" rev-parse HEAD)\", \"drat_trim\": \"$(git -C "$W/ext/drat-trim" rev-parse HEAD)\","
  echo "\"binaries_sha256\": {"
  for b in "$W/ext/cadical/build/cadical" "$W/ext/drat-trim/drat-trim" "$RL3/c/mc" "$RL3/c/runner" "$RL3/c/shim.so" "$RL3/c/check_model"; do echo "\"$(basename "$b")\": \"$(sha256sum "$b" | cut -c1-64)\","; done
  echo "\"_\": \"\"}, \"instructions_counter\": \"NOT_AVAILABLE (perf_event_open refused)\"}"; } > "$E/env.json"
python3 -c "import json;json.load(open('$E/env.json'))"
cd "$RL3" && find . -type f ! -name SHA256SUMS ! -path './c/mc' ! -path './c/runner' ! -path './c/shim.so' ! -path './c/check_model' | sort | xargs sha256sum > SHA256SUMS
du -sh "$E"; wc -l SHA256SUMS

#!/usr/bin/env bash
# RLT-RL-004B reconciliation 001: verification from a fresh clone, running no experiment. usage: verify-r001.sh COMMIT OUTDIR
set -euo pipefail
C=$1; O=$(realpath -m "$2"); mkdir -p "$O"; cd "$O"
git clone -q https://github.com/thinkthoughts/InfinityTwo repo; git -C repo checkout -q "$C"
[ "$(git -C repo rev-parse HEAD)" = "$C" ] || exit 1
S="$O/stages.txt"; echo "fresh clone $C $(date -Is)" > $S
(cd repo/RLT-RL-004B-RECONCILE && sha256sum -c --quiet SHA256SUMS) && echo "RECONCILE SEAL PASS" >> $S
python3 -I -B repo/RLT-RL-004B-RECONCILE/tools/tests_r001.py repo "$O/tests.json" > "$O/tests.txt"
python3 -I -c "import json,sys; t=json.load(open(sys.argv[1])); print('CONTROLS', len(t['tests']), 'ALL AS PREDICTED' if t['all_as_predicted'] else 'OTHERWISE %s' % t['otherwise'])" "$O/tests.json" >> $S
[ -z "$(git -C repo status --porcelain --ignored)" ] && echo CHECKOUT=CLEAN >> $S
cat $S

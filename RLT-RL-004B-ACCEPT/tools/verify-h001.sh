#!/usr/bin/env bash
# RLT-RL-004B hardening 001, verification from a fresh clone, running no experiment. usage: verify-h001.sh COMMIT OUTDIR
set -euo pipefail
COMMIT=$1; O=$(realpath -m "$2"); mkdir -p "$O"; cd "$O"
git clone -q https://github.com/thinkthoughts/InfinityTwo repo; git -C repo checkout -q "$COMMIT"
[ "$(git -C repo rev-parse HEAD)" = "$COMMIT" ] || exit 1
PY="python3 -I -B"; D=repo/RLT-RL-004B; A=repo/RLT-RL-004B-ACCEPT; S="$O/stages.txt"
echo "fresh clone $COMMIT $(date -Is)" > $S
$PY -c "import sys; sys.path.insert(0, '$A/tools'); import common_h as C; C.verify_candidate('repo'); print('CANDIDATE SEAL PASS')" >> $S
git -C repo diff --quiet 5909125c80a85c9c082522ce3399cabeed8158fb HEAD -- RLT-RL-004B && echo "CANDIDATE FOLDER IDENTICAL TO 5909125" >> $S
git -C repo diff --quiet 5909125c80a85c9c082522ce3399cabeed8158fb HEAD -- . ':!RLT-RL-004B-ACCEPT' && echo "ONLY RLT-RL-004B-ACCEPT CHANGED SINCE THE CANDIDATE" >> $S
(cd $A && sha256sum -c --quiet SHA256SUMS) && echo "HARDENING SEAL PASS" >> $S
$PY $A/tools/reproduce_gaps.py repo "$O/gaps-reproduced.json" > /dev/null
cmp "$O/gaps-reproduced.json" $A/evidence/gaps-reproduced.json && echo "GAPS REPRODUCED, IDENTICAL TO THE SEALED RECORD" >> $S
$PY $A/tools/tests_h.py repo "$O/tests.json" > "$O/tests.txt"
$PY -c "import json,sys; t=json.load(open(sys.argv[1])); print('TESTS', len(t['tests']), 'ALL AS PREDICTED' if t['all_as_predicted'] else 'OTHERWISE %s' % t['otherwise'])" "$O/tests.json" >> $S
$PY $A/tools/compare_h.py $D/evidence/dev $A/fixtures/dryrun-quick $D/plan "$O/compare-dryrun-quick.json" --quick >> $S
$PY $A/tools/receipt_h.py $D/evidence/dev $D/plan $D/registration.json "$O/receipt-dev-full" >> $S
$PY $A/tools/receipt_h.py $A/fixtures/dryrun-quick $D/plan $D/registration.json "$O/receipt-dryrun-quick" "$O/compare-dryrun-quick.json" --quick >> $S
[ -z "$(git -C repo status --porcelain --ignored)" ] && echo CHECKOUT=CLEAN >> $S
cat $S

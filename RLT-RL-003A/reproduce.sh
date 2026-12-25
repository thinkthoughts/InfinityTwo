#!/bin/sh
# RLT-RL-003A: rerun every measurement from the pinned sources and compare with the sealed evidence
# on machine-independent fields. Same as the acceptance procedure without the seal, K-7 and bookkeeping stages.
#   sh RLT-RL-003A/reproduce.sh OUT
exec sh "$(dirname "$0")/accept/accept.sh" "$1" build gen run controls pvnp summarize compare receipt

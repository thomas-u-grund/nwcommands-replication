#!/bin/bash
export BENCH=${BENCH:-$(cd "$(dirname "$0")/../.." && pwd)}; cd "$BENCH" || exit 1; mkdir -p logs results; source env/env7.sh; export BENCH SCR NW3 STATA R_LIBS_USER
while [ ! -f results/cnt/ALL_POOLS_DONE ]; do sleep 60; done
python3 scripts/benchmark/lsm_slope_run.py 4 > logs/lsm_slope.log 2>&1
touch results/lsm_slope.done

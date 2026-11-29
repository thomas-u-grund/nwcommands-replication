#!/bin/bash
export BENCH=${BENCH:-$(cd "$(dirname "$0")/../.." && pwd)}; cd "$BENCH" || exit 1; mkdir -p logs results; source env/env9.sh; export BENCH SCR NW3 STATA R_LIBS_USER
export BENCH_LANE=F BENCH_CPUS=4
python3 scripts/benchmark/plan_ergm_pin.py > logs/pin_ergm.log 2>&1
touch results/pin_ergm.done

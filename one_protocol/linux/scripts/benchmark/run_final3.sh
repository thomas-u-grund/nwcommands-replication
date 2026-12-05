#!/bin/bash
# quiet reruns of the Stata side (dynam, saom) and nwsbm v1.1.0 sbm study, on the final tags
export BENCH=${BENCH:-$(cd "$(dirname "$0")/../.." && pwd)}; cd "$BENCH" || exit 1; mkdir -p logs results; source env/env7.sh; export BENCH SCR NW3 STATA R_LIBS_USER MAXREPS=5 BENCH_PROCS=1
( export BENCH_LANE=A BENCH_CPUS=4; python3 scripts/benchmark/plan_dynam_f2q.py > logs/f3_dynam.log 2>&1; touch results/f3_dynam.done ) &
( export BENCH_LANE=B BENCH_CPUS=6; python3 scripts/benchmark/plan_saom_f2q.py main > logs/f3_saom_main.log 2>&1; python3 scripts/benchmark/plan_saom_f2q.py extra > logs/f3_saom_extra.log 2>&1; touch results/f3_saom.done ) &
( export BENCH_LANE=C BENCH_CPUS=8; python3 scripts/benchmark/plan_sbm_f3.py sbm > logs/f3_sbm.log 2>&1; touch results/f3_sbm.done ) &
wait; touch results/f3_all.done

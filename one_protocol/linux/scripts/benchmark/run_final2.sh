#!/bin/bash
# Clean main arm on the FINAL tags (core v3.36.0, nwsaom v1.9.2, nwdynam v1.11.1, nwlsm v1.0.6, nwsbm v1.0.2); timings/runs/final/
export BENCH=${BENCH:-$(cd "$(dirname "$0")/../.." && pwd)}; cd "$BENCH" || exit 1; mkdir -p logs results; source env/env7.sh; export BENCH SCR NW3 STATA R_LIBS_USER MAXREPS=5 BENCH_PROCS=1
( export BENCH_LANE=A BENCH_CPUS=4; python3 scripts/benchmark/plan_dynam_f2.py > logs/f2_dynam.log 2>&1; touch results/f2_dynam.done ) &
( export BENCH_LANE=B BENCH_CPUS=6; python3 scripts/benchmark/plan_saom_f2.py main > logs/f2_saom_main.log 2>&1; python3 scripts/benchmark/plan_saom_f2.py extra > logs/f2_saom_extra.log 2>&1; touch results/f2_saom.done ) &
( export BENCH_LANE=C BENCH_CPUS=8; python3 scripts/benchmark/plan_lsm_f2.py lsm > logs/f2_lsm.log 2>&1; python3 scripts/benchmark/plan_lsm_f2.py sbm > logs/f2_sbm.log 2>&1; touch results/f2_lsmsbm.done ) &
wait; touch results/f2_all.done

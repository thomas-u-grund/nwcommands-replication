#!/bin/bash
# v3.39.0 rerun of the main studies, protocol of run_final2.sh / run_final3.sh / run_pin.sh / threads / S14 (lanes A cpu4, B cpu6, C cpu8; ergm lane F cpu4)
cd ~/nwlinux_edge/RR2/repo || exit 1
source env/env_3390.sh
export BENCH SCR NW3 STATA R_LIBS_USER MAXREPS=5 BENCH_PROCS=1
mkdir -p logs results
log() { echo "$(date '+%F %T') $*" >> logs/run_3390_phases.txt; }
log "phase1 start (lanes A dynam, B saom main+extra, C lsm)"
( export BENCH_LANE=A BENCH_CPUS=4; python3 scripts/benchmark/plan_dynam_f2.py > logs/f2_dynam.log 2>&1 ) &
( export BENCH_LANE=B BENCH_CPUS=6; python3 scripts/benchmark/plan_saom_f2.py main > logs/f2_saom_main.log 2>&1; python3 scripts/benchmark/plan_saom_f2.py extra > logs/f2_saom_extra.log 2>&1 ) &
( export BENCH_LANE=C BENCH_CPUS=8; python3 scripts/benchmark/plan_lsm_f2.py lsm > logs/f2_lsm.log 2>&1 ) &
wait; log "phase1 done"
log "phase2 start (quiet reruns: dynam, saom, sbm 1.1.0)"
( export BENCH_LANE=A BENCH_CPUS=4; python3 scripts/benchmark/plan_dynam_f2q.py > logs/f3_dynam.log 2>&1 ) &
( export BENCH_LANE=B BENCH_CPUS=6; python3 scripts/benchmark/plan_saom_f2q.py main > logs/f3_saom_main.log 2>&1; python3 scripts/benchmark/plan_saom_f2q.py extra > logs/f3_saom_extra.log 2>&1 ) &
( export BENCH_LANE=C BENCH_CPUS=8; python3 scripts/benchmark/plan_sbm_f3.py sbm > logs/f3_sbm.log 2>&1 ) &
wait; log "phase2 done"
log "phase3 start (ergm_final, lane F cpu4, 7 repeats)"
( unset MAXREPS; export BENCH_LANE=F BENCH_CPUS=4; python3 scripts/benchmark/plan_ergm_pin.py > logs/pin_ergm.log 2>&1 )
log "phase3 done"
log "phase4 start (lsm threads)"
( python3 scripts/benchmark/plan_lsm_linux.py threads > logs/threads.log 2>&1 )
log "phase4 done"
log "phase5 start (S14 RSiena repeats 2-5)"
( export BENCH_CPUS=6; python3 scripts/benchmark/s14_rsiena_s500.py > logs/s14.log 2>&1 )
log "phase5 done"
touch results/rerun3390.done
log "ALL DONE"

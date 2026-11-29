#!/bin/bash
# group B timed jobs, strictly sequential, nothing else running
export BENCH=$HOME/nwlinux_edge/RR3; cd $BENCH
step() { echo "start $1 $(date -Is)" >> logs/chainB1.log; shift; "$@" >> logs/chainB1_$$.out 2>&1; echo "end rc=$? $(date -Is)" >> logs/chainB1.log; }
( source env/env.sh; export BENCH; step blas python3 scripts/benchmark/blas.py )
step steptime3 bash scripts/profiling/run_steptime3.sh
step tp_run4 bash scripts/profiling/tp_run4.sh
step k3run bash scripts/profiling/k3run.sh
step series_run bash scripts/profiling/series_run.sh
step series_runR bash scripts/profiling/series_runR.sh
step lsm_slope bash scripts/benchmark/run_lsm_slope.sh
step gfcache bash scripts/checks/run_gfcache.sh
touch results/chainB1.done

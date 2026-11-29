#!/bin/bash
export BENCH=$HOME/nwlinux_edge/RR3; cd $BENCH; source env/env.sh; export BENCH
step() { echo "start $1 $(date -Is)" >> logs/chainB2.log; n=$1; shift; "$@" >> logs/chainB2_$n.out 2>&1; echo "end $n rc=$? $(date -Is)" >> logs/chainB2.log; }
export BENCH_CPUS=8 BENCH_PROCS=1
step ergm_eq python3 scripts/benchmark/plan_ergm_eq.py
step control python3 scripts/benchmark/plan_control.py
touch results/chainB2.done

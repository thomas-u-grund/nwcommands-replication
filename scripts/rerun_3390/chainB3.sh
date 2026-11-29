#!/bin/bash
export BENCH=$HOME/nwlinux_edge/RR3; cd $BENCH
while [ ! -f results/chainB2.done ]; do sleep 30; done
step() { echo "start $1 $(date -Is)" >> logs/chainB3.log; n=$1; shift; "$@" >> logs/chainB3_$n.out 2>&1; echo "end $n rc=$? $(date -Is)" >> logs/chainB3.log; }
step core_time bash scripts/profiling/core_time_new.sh
step ergm_step bash -c 'source env/env.sh; export BENCH; python3 scripts/profiling/ergm_step.py'
step sbm_grid bash scripts/benchmark/sbm_grid.sh
step sbm_ari bash scripts/checks/run_sbm_ari.sh 110 $HOME/nwlinux_edge/RR2/scr/nw8b/nwsbm
touch results/chainB3.done

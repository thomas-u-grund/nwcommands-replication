#!/bin/bash
export BENCH=$HOME/nwlinux_edge/RR3; cd $BENCH
while [ ! -f results/chainB5.done ]; do sleep 20; done
step() { echo "start $1 $(date -Is)" >> logs/chainB6.log; n=$1; shift; "$@" >> logs/chainB6_$n.out 2>&1; echo "end $n rc=$? $(date -Is)" >> logs/chainB6.log; }
step blas bash -c 'source env/env.sh; export BENCH; python3 scripts/benchmark/blas.py'
step prof_all bash -c 'source env/env.sh; export BENCH; python3 scripts/profiling/prof_all.py'
touch results/chainB6.done

#!/bin/bash
export BENCH=$HOME/nwlinux_edge/RR3; cd $BENCH
step() { echo "start $1 $(date -Is)" >> logs/chainB5.log; n=$1; shift; "$@" >> logs/chainB5_$n.out 2>&1; echo "end $n rc=$? $(date -Is)" >> logs/chainB5.log; }
step decomp bash -c 'source env/env.sh; export BENCH; python3 scripts/profiling/shim/run_decomp.py > results/decomp_all.txt'
step sbm_ari bash scripts/checks/run_sbm_ari.sh 110 $HOME/nwlinux_edge/RR2/scr/nw8b/nwsbm
touch results/chainB5.done

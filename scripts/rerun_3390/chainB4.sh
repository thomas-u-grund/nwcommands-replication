#!/bin/bash
export BENCH=$HOME/nwlinux_edge/RR3; cd $BENCH
while [ ! -f results/chainB3.done ]; do sleep 30; done
step() { echo "start $1 $(date -Is)" >> logs/chainB4.log; n=$1; shift; "$@" >> logs/chainB4_$n.out 2>&1; echo "end $n rc=$? $(date -Is)" >> logs/chainB4.log; }
step build bash -c 'cd scripts/profiling/shim && gcc -shared -fPIC -O2 -o shim.so shim.c -ldl && cd .. && gcc -shared -fPIC -O2 -o libsampler.so sampler.c -ldl'
step decomp bash -c 'source env/env.sh; export BENCH; python3 scripts/profiling/shim/run_decomp.py > results/decomp_all.txt'
step cov bash run_cov.sh
step profiles bash scripts/profiling/profiles.sh
step prof_all bash -c 'source env/env.sh; export BENCH; python3 scripts/profiling/prof_all.py'
touch results/chainB4.done

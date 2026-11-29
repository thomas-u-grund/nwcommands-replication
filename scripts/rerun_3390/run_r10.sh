#!/bin/bash
# timed: nwsbm 1.1.0, restarts(10) and restarts(20) interleaved per network, 192 networks, core 4 (same as sbm_ari/sbm_grid)
export BENCH=$HOME/nwlinux_edge/RR3; cd $BENCH; source env/env4.sh; export BENCH SCR NW3 STATA
D=$SCR/nw8b/nwsbm
export SBMTAG=r10r20 NWC=$NW3/nwcommands BENCH_PLUS=$SCR/plus_empty BENCH_PROCS=1 BENCH_ADOPATH="$NW3/nwcommands:$NW3/nwcommands/lib:$NW3/nwcommands/lib/plugins/unix:$D:$D/lib:$D/lib/plugins/unix"
echo "start $(date -Is)" > results/sbm_r10.txt
(cd logs; taskset -c 4 timeout 5000 $STATA -b do $BENCH/scripts/checks/sbm_ari_grid_r10.do >/dev/null 2>&1; mv sbm_ari_grid_r10.log sbm_r10.log)
echo "end $(date -Is)" >> results/sbm_r10.txt; touch results/sbm_r10.done

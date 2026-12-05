#!/bin/bash
# usage: run_sbm_ari.sh TAG NWSBM_DIR   (core 4, as sbm_grid.sh; one run at a time)
export BENCH=${BENCH:-$(cd "$(dirname "$0")/../.." && pwd)}; cd "$BENCH" || exit 1; mkdir -p logs results; source env/env4.sh; export BENCH SCR NW3 STATA
TAG=$1; D=$2
export SBMTAG=$TAG NWC=$NW3/nwcommands BENCH_PLUS=$SCR/plus_empty BENCH_PROCS=1 BENCH_ADOPATH="$NW3/nwcommands:$NW3/nwcommands/lib:$NW3/nwcommands/lib/plugins/unix:$D:$D/lib:$D/lib/plugins/unix"
(cd logs; taskset -c 4 timeout 5000 $STATA -b do $BENCH/scripts/checks/sbm_ari_grid.do >/dev/null 2>&1; mv sbm_ari_grid.log sbm_ari_$TAG.log)
touch results/sbm_ari_$TAG.done

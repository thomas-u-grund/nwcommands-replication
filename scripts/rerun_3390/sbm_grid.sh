#!/bin/bash
export BENCH=${BENCH:-$(cd "$(dirname "$0")/../.." && pwd)}; cd "$BENCH" || exit 1; mkdir -p logs results; source env/env4.sh; export BENCH SCR NW3 STATA
export NWC=$NW3/nwcommands BENCH_PLUS=$SCR/plus_empty BENCH_PROCS=1 BENCH_ADOPATH="$NW3/nwcommands:$NW3/nwcommands/lib:$NW3/nwcommands/lib/plugins/unix:$SCR/nw8b/nwsbm:$SCR/nw8b/nwsbm/lib:$SCR/nw8b/nwsbm/lib/plugins/unix"
(cd logs; taskset -c 4 timeout 3000 $STATA -b do $BENCH/scripts/benchmark/sbm_grid.do >/dev/null 2>&1)
grep "^G " logs/sbm_grid.log > results/sbm_grid.txt; touch results/sbm_grid.done

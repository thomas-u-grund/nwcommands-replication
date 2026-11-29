#!/bin/bash
export BENCH=${BENCH:-$(cd "$(dirname "$0")/../.." && pwd)}; cd "$BENCH" || exit 1; mkdir -p logs results; source env/env.sh; export BENCH
C=$HOME/nwtest/r43/core_3351
: > results/mple_loop.log
for round in 1 2 3; do for tag in cand old cand old; do :; done; done
for round in 1 2 3; do
 for tag in cand old; do
  if [ $tag = cand ]; then T=$HOME/nwtest/r43/nwergm_115; else T=$HOME/nwtest/r43/nwergm_114; fi
  export NWC=$C BENCH_PLUS=$SCR/plus_empty BENCH_PROCS=1 BENCH_ADOPATH="$C:$C/lib:$C/lib/plugins/unix:$T:$T/lib:$T/lib/plugins/unix" MODEL=B5 SEED=1 OUT=/tmp/x EXTRA="" TAG=${tag}_$round
  (cd logs; taskset -c 6 timeout 900 $STATA -b do $BENCH/scripts/profiling/mple_loop.do >/dev/null 2>&1; grep -E "^MPLEFIT|^MPLEVAL" mple_loop.log >> $BENCH/results/mple_loop.log)
 done
done
touch results/mple_loop.done

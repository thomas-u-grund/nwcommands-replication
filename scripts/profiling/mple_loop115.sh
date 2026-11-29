#!/bin/bash
export BENCH=${BENCH:-$(cd "$(dirname "$0")/../.." && pwd)}; cd "$BENCH" || exit 1; mkdir -p logs results; source env/env.sh; export BENCH
rm -f /tmp/mple_vals_c115_*.txt /tmp/mple_vals_o114_*.txt; : > results/mple_loop115.log
for round in 1 2 3; do
 for tag in c115 o114; do
  if [ $tag = c115 ]; then T=$HOME/nwtest/r44/ergm; C=$HOME/nwtest/r44/core; else T=$HOME/nwtest/r43/nwergm_114; C=$HOME/nwtest/r43/core_3351; fi
  export NWC=$C BENCH_PLUS=$SCR/plus_empty BENCH_PROCS=1 BENCH_ADOPATH="$C:$C/lib:$C/lib/plugins/unix:$T:$T/lib:$T/lib/plugins/unix" MODEL=B5 SEED=1 OUT=/tmp/x EXTRA="" TAG=${tag}_$round
  (cd logs; taskset -c 6 timeout 900 $STATA -b do $BENCH/scripts/profiling/mple_loop2.do >/dev/null 2>&1; grep -E "^MPLEFIT" mple_loop2.log >> $BENCH/results/mple_loop115.log)
 done
done
touch results/mple_loop115.done

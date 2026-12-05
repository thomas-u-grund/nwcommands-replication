#!/bin/bash
export BENCH=${BENCH:-$(cd "$(dirname "$0")/../.." && pwd)}; B=$BENCH; cd "$B" || exit 1; mkdir -p logs results; source env/env.sh; export BENCH=$B
echo "tree,net,directed,cmd,rep,secs" > results/core_time.csv
for tree in old new; do
 if [ $tree = old ]; then C=$HOME/nwtest/r40/core; else C=$HOME/nwtest/r43/core_rc; fi
 for net in sbm_n200 sbm_n300; do for dir in 0 1; do
  W=$B/logs/ct_${tree}_${net}_$dir; mkdir -p $W/plus $W/pers
  { echo "sysdir set PLUS \"$W/plus\""; echo "sysdir set PERSONAL \"$W/pers\""; for d in $C $C/lib $C/lib/plugins/unix; do echo "adopath ++ \"$d\""; done; echo "do $B/scripts/profiling/core_time.do"; } > $W/run.do
  (cd $W; BENCH=$B DIRECTED=$dir NET=$net taskset -c 10 $STATA -b do run.do >/dev/null 2>&1)
  grep "^CT " $W/run.log | LC_ALL=C awk -v t=$tree '{print t","$6","$4","$2","$8","$10}' >> results/core_time.csv
 done; done
done
touch results/core_time.done

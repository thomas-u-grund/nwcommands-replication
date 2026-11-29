#!/bin/bash
export BENCH=${BENCH:-$(cd "$(dirname "$0")/../.." && pwd)}; B=$BENCH; cd "$B" || exit 1; mkdir -p logs results; source env/env4.sh; export BENCH=$B SCR NW3 STATA R_LIBS_USER
VG=$HOME/nwtest/valenv/bin/valgrind
NWC=$NW3/nwcommands; T=$NW3/nwergm; ADO="$NWC:$NWC/lib:$NWC/lib/plugins/unix:$T:$T/lib:$T/lib/plugins/unix"
cores=(4 6 8 10 12 14); j=0
for m in B1 B3; do for s in 1 2 3; do
  c=${cores[$((j%6))]}; j=$((j+1))
  LOGLIK=1 taskset -c $c $VG --tool=callgrind --trace-children=yes --callgrind-out-file=$B/results/cg6/er_${m}_$s.%p.out Rscript scripts/profiling/ergm_fit1b.R $m $s /tmp/x > results/cg6/er_${m}_$s.log 2>&1 &
  c=${cores[$((j%6))]}; j=$((j+1))
  (mkdir -p logs/cg6/${m}_$s; cd logs/cg6/${m}_$s; MODEL=$m SEED=$s OUT=/tmp/x6 BENCH_PLUS=$SCR/plus_empty NWC=$NWC BENCH_ADOPATH="$ADO" EXTRA="" BENCH_PROCS=1 taskset -c $c $VG --tool=callgrind --trace-children=yes --callgrind-out-file=$B/results/cg6/nw_${m}_$s.%p.out $STATA -b do $B/scripts/profiling/ergm_nw_count.do > $B/results/cg6/nw_${m}_$s.log 2>&1) &
  [ $((j%6)) -eq 0 ] && wait
done; done
wait; touch results/cg6/done

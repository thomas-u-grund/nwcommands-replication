#!/bin/bash
# callgrind of ergm::simulate and nwergm simulate (native prototype) at two intervals; results/cg4
export BENCH=${BENCH:-$(cd "$(dirname "$0")/../.." && pwd)}; B=$BENCH; cd "$B" || exit 1; mkdir -p logs results; source env/env.sh; export BENCH=$B; mkdir -p results/cg4 logs/cg4
VG=$HOME/nwtest/valenv/bin/valgrind; tree=$HOME/nwtest/r41/nwergm_sim
export NWC=$NW3/nwcommands BENCH_PLUS=$SCR/plus_empty BENCH_PROCS=1 BENCH_ADOPATH="$NW3/nwcommands:$NW3/nwcommands/lib:$NW3/nwcommands/lib/plugins/unix:$tree:$tree/lib:$tree/lib/plugins/unix"
cores=(4 6 8 10 12 14); j=0
for spec in "edges|-3|edges|edges" "gwesp|-3,0.5|edges+gwesp(0.5,fixed=TRUE)|edges gwesp(.5)"; do
 IFS='|' read -r lab th rf nf <<< "$spec"
 for I in 2000 102000; do
  c=${cores[$((j%6))]}; j=$((j+1))
  taskset -c $c $VG --tool=callgrind --cache-sim=yes --branch-sim=yes --trace-children=yes --callgrind-out-file=$B/results/cg4/er_${lab}_$I.%p.out Rscript scripts/profiling/tp_one.R 100 "$th" "$rf" $I > results/cg4/er_${lab}_$I.log 2>&1 &
  c=${cores[$((j%6))]}; j=$((j+1))
  (cd logs/cg4; N=100 THETA="$(echo $th | tr ',' ' ')" TERMS="$nf" INT=$I taskset -c $c $VG --tool=callgrind --cache-sim=yes --branch-sim=yes --trace-children=yes --callgrind-out-file=$B/results/cg4/nw_${lab}_$I.%p.out $STATA -b do $B/scripts/profiling/tp_one.do > $B/results/cg4/nw_${lab}_$I.log 2>&1) &
  if [ $((j%6)) -eq 0 ]; then wait; fi
 done
done
wait; touch results/cg4/done

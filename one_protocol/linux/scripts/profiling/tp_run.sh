#!/bin/bash
# Sampler throughput (slope over the interval, microseconds per MC step), ergm::simulate vs nwergm simulate native prototype; one pinned core, n=100 undirected.
export BENCH=${BENCH:-$(cd "$(dirname "$0")/../.." && pwd)}; cd "$BENCH" || exit 1; mkdir -p logs results; source env/env.sh; export BENCH
tree=$HOME/nwtest/r41/nwergm_sim
export NWC=$NW3/nwcommands BENCH_PLUS=$SCR/plus_empty BENCH_PROCS=1 BENCH_ADOPATH="$NW3/nwcommands:$NW3/nwcommands/lib:$NW3/nwcommands/lib/plugins/unix:$tree:$tree/lib:$tree/lib/plugins/unix"
echo "prog,model,rep,t2000,t12000,us_per_step" > results/tp_slope.csv
while IFS='|' read -r label th rform nform; do
 for rep in 1 2 3; do
  l=$(taskset -c 10 Rscript scripts/profiling/ergm_tp.R 100 "$th" "$rform" 2>/dev/null | grep "^ergm")
  t1=$(echo "$l" | sed 's/.*times \([0-9.]*\) \/ \([0-9.]*\) s.*/\1/'); t2=$(echo "$l" | sed 's/.*times \([0-9.]*\) \/ \([0-9.]*\) s.*/\2/')
  echo "ergm,$label,$rep,$t1,$t2,$(python3 -c "print(1e6*($t2-$t1)/(20*100000))")" >> results/tp_slope.csv
  export N=100 THETA="$(echo $th | tr ',' ' ')" TERMS="$nform"
  l=$(cd logs; taskset -c 10 $STATA -b do $BENCH/scripts/profiling/ergm_tp.do >/dev/null 2>&1; grep "^TP interval" ergm_tp.log)
  a=$(echo "$l" | sed -n 1p | awk '{print $5}'); b=$(echo "$l" | sed -n 2p | awk '{print $5}')
  echo "nwergm,$label,$rep,$a,$b,$(python3 -c "print(1e6*($b-$a)/(20*100000))")" >> results/tp_slope.csv
 done
done <<'LIST'
edges|-3|edges|edges
triangle|-3,0.1|edges+triangle|edges triangle
gwesp|-3,0.5|edges+gwesp(0.5,fixed=TRUE)|edges gwesp(.5)
gwdegree|-3,0.3|edges+gwdegree(0.5,fixed=TRUE)|edges gwdegree(.5)
kstar2|-3,0.01|edges+kstar(2)|edges kstar(2)
LIST
touch results/tp_slope.done

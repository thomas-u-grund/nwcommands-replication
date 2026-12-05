#!/bin/bash
export BENCH=${BENCH:-$(cd "$(dirname "$0")/../.." && pwd)}; cd "$BENCH" || exit 1; mkdir -p logs results; source env/env.sh; export BENCH
kv() { awk -v k="$1" '{for(i=1;i<NF;i++) if($i==k){print $(i+1); exit}}'; }
echo "prog,model,seed,k3,secs,neff" > results/saom_series_R.csv
for m in M1 M2 M3 M4 M5 M6; do for s in 1 2 3; do for k in 100 2000; do
  l=$(taskset -c 10 Rscript scripts/profiling/saom_series.R $m $s $k 2>/dev/null | grep "^DIAG"); echo "RSiena,$m,$s,$k,$(echo $l | kv secs),$(echo $l | kv n)" >> results/saom_series_R.csv
done; done; done; touch results/saom_series_R.done

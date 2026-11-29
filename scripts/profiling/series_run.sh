#!/bin/bash
export BENCH=${BENCH:-$(cd "$(dirname "$0")/../.." && pwd)}; cd "$BENCH" || exit 1; mkdir -p logs results; source env/env.sh; export BENCH
export NWC=$NW3/nwcommands BENCH_PLUS=$SCR/plus_empty BENCH_PROCS=1 BENCH_ADOPATH="$NW3/nwcommands:$NW3/nwcommands/lib:$NW3/nwcommands/lib/plugins/unix:$NW3/nwsaom:$NW3/nwsaom/lib:$NW3/nwsaom/lib/plugins/unix"
kv() { awk -v k="$1" '{for(i=1;i<NF;i++) if($i==k){print $(i+1); exit}}'; }
echo "prog,model,seed,k3,secs" > results/saom_series.csv
for m in M1 M2 M3 M4 M5 M6; do for s in 1 2 3; do for k in 100 2000; do
  l=$(taskset -c 10 Rscript scripts/profiling/saom_series.R $m $s $k 2>/dev/null | grep "^DIAG"); echo "RSiena,$m,$s,$k,$(echo $l | kv secs)" >> results/saom_series.csv
  export MODEL=$m SEED=$s K3=$k; (cd logs; taskset -c 10 timeout 600 $STATA -b do $BENCH/scripts/profiling/saom_series.do >/dev/null 2>&1); ns=$(grep "^DIAG" logs/saom_series.log | kv secs); echo "nwsaom,$m,$s,$k,$ns" >> results/saom_series.csv
done; done; done
touch results/saom_series.done

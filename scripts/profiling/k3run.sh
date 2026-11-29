#!/bin/bash
export BENCH=${BENCH:-$(cd "$(dirname "$0")/../.." && pwd)}; cd "$BENCH" || exit 1; mkdir -p logs results; source env/env.sh; export NWC=$NW3/nwcommands BENCH_PLUS=$SCR/plus_empty BENCH_PROCS=1 BENCH_ADOPATH="$NW3/nwcommands:$NW3/nwcommands/lib:$NW3/nwcommands/lib/plugins/unix:$NW3/nwsaom:$NW3/nwsaom/lib:$NW3/nwsaom/lib/plugins/unix"
kv() { awk -v k="$1" '{for(i=1;i<NF;i++) if($i==k){print $(i+1); exit}}'; }
echo "prog,model,seed,k3,secs,n" > results/saom_k3.csv
for m in N1 U2 R1 C1; do for s in 1 2 3; do for k in 100 2000; do
  l=$(K3=$k taskset -c 8 Rscript scripts/profiling/saom_k3.R $m $s 2>/dev/null | grep "^DIAG"); echo "RSiena,$m,$s,$k,$(echo $l | kv secs),$(echo $l | kv n)" >> results/saom_k3.csv
  export MODEL=$m SEED=$s K3=$k; (cd logs; taskset -c 8 timeout 600 $STATA -b do $BENCH/scripts/profiling/saom_k3.do >/dev/null 2>&1); ns=$(grep "^DIAG" logs/saom_k3.log | awk '{print $3}'); echo "nwsaom,$m,$s,$k,$ns," >> results/saom_k3.csv
done; done; done
touch results/saom_k3.done

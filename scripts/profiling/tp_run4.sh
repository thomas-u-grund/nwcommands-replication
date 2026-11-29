#!/bin/bash
# Sampler throughput on nwergm 1.16.1 (tag v1.16.1, commit f5e4cef; scr/nw10) and ergm 4.12.0: intervals 2000, 52000, 102000, burn-in 200000, nsim 20, 100 actors undirected, seed 1, untimed warm-up, core 6, 3 repeats; five terms; nwergm in modes net (generate()) and stats (output(stats)), ergm with output stats and network.
# slope in microseconds per MC step: least squares over the three points (x = 20 x interval); slope2 = (t102000 - t2000) / (20 x 100000); resid = t52000 - fitted (seconds, linearity check)
export BENCH=${BENCH:-$(cd "$(dirname "$0")/../.." && pwd)}; cd "$BENCH" || exit 1; mkdir -p logs results; source env/env9.sh; export BENCH SCR STATA R_LIBS_USER
NW10=$SCR/nw10
export NWC=$NW10/nwcommands BENCH_PLUS=$SCR/plus_empty BENCH_PROCS=1 BENCH_ADOPATH="$NW10/nwcommands:$NW10/nwcommands/lib:$NW10/nwcommands/lib/plugins/unix:$NW10/nwergm:$NW10/nwergm/lib:$NW10/nwergm/lib/plugins/unix"
{ echo "command: scripts/profiling/tp_run4.sh (Rscript scripts/profiling/ergm_tp4.R 100 THETA FORMULA stats|network; stata -b do scripts/profiling/ergm_tp4.do; taskset -c 6; 3 repeats)"; echo "versions: nwergm 1.16.1 (tag v1.16.1, commit f5e4cef, plugin md5 883bcb62... as 1.16.0), nwcommands 3.36.1, ergm 4.12.0, stata-mp 19.5, R $(Rscript -e 'cat(as.character(getRversion()))')"; echo "validity: scripts/profiling/tp_valid4.do, results/tp_valid4.txt (repeated generate() name: 0 asymmetric draws, 0 draws different from output(stats))"; echo "start $(date -Is)"; } > results/tp_slope4.txt
echo "prog,model,rep,mode,t2000,t52000,t102000,slope_us,slope2_us,resid_s" > results/tp_slope4.csv
emit() { python3 -I -c "
import sys
p,m,r,mode=sys.argv[1:5]; t=[float(x) for x in sys.argv[5:8]]; x=[2000*20,52000*20,102000*20]
mx=sum(x)/3; mt=sum(t)/3; b=sum((a-mx)*(c-mt) for a,c in zip(x,t))/sum((a-mx)**2 for a in x)
print('%s,%s,%s,%s,%.4f,%.4f,%.4f,%.4f,%.4f,%.4f'%(p,m,r,mode,t[0],t[1],t[2],b*1e6,(t[2]-t[0])/2e6*1e6,t[1]-(mt+b*(x[1]-mx))))" "$@"; }
while IFS='|' read -r label th rform nform; do
 for rep in 1 2 3; do
  for out in stats network; do
   l=$(taskset -c 6 Rscript scripts/profiling/ergm_tp4.R 100 "$th" "$rform" $out 2>/dev/null | grep "^TP4")
   emit ergm $label $rep $out $(echo "$l" | awk '{print $3,$4,$5}') >> results/tp_slope4.csv
  done
  export N=100 THETA="$(echo $th | tr ',' ' ')" TERMS="$nform"
  (cd logs; taskset -c 6 $STATA -b do $BENCH/scripts/profiling/ergm_tp4.do >/dev/null 2>&1)
  for mode in net stats; do
   l=$(grep "^TP4 $mode" logs/ergm_tp4.log)
   emit nwergm $label $rep $mode $(echo "$l" | awk '{print $3,$4,$5}') >> results/tp_slope4.csv
  done
 done
done <<'LIST'
edges|-3|edges|edges
gwesp|-3,0.5|edges+gwesp(0.5,fixed=TRUE)|edges gwesp(.5)
triangle|-3,0.1|edges+triangle|edges triangle
gwdegree|-3,0.3|edges+gwdegree(0.5,fixed=TRUE)|edges gwdegree(.5)
kstar2|-3,0.01|edges+kstar(2)|edges kstar(2)
LIST
echo "end $(date -Is)" >> results/tp_slope4.txt; touch results/tp_slope4.done

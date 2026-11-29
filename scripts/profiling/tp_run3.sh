#!/bin/bash
# Sampler throughput, nwergm 1.16.0: slope over the interval (2000 vs 102000, burn-in 200000, nsim 20, 100 actors undirected, seed 1), microseconds per MC step; ergm 4.12.0 simulate vs released nwergm simulate; core 6, 3 repeats.
# Second version (scripts/profiling/ergm_tp3.do with untimed warm-up and two timed pairs, both output modes). The first version (scripts/profiling/ergm_tp.do without warm-up) gave a negative nwergm gwesp slope because the first simulate call of a Stata process costs about 1 s more.
export BENCH=${BENCH:-$(cd "$(dirname "$0")/../.." && pwd)}; cd "$BENCH" || exit 1; mkdir -p logs results; source env/env9.sh; export BENCH SCR NW3 STATA R_LIBS_USER
tree=$NW3/nwergm
export NWC=$NW3/nwcommands BENCH_PLUS=$SCR/plus_empty BENCH_PROCS=1 BENCH_ADOPATH="$NW3/nwcommands:$NW3/nwcommands/lib:$NW3/nwcommands/lib/plugins/unix:$tree:$tree/lib:$tree/lib/plugins/unix"
{ echo "command: scripts/profiling/tp_run3.sh (Rscript scripts/profiling/ergm_tp.R 100 THETA FORMULA; stata -b do scripts/profiling/ergm_tp3.do; taskset -c 6; 3 repeats; intervals 2000 and 102000, burn-in 200000, nsim 20, 100 actors, undirected, seed 1)"; echo "versions: nwcommands 3.36.1, nwergm 1.16.0, ergm 4.12.0, stata-mp 19.5; env9.sh"; echo "columns: mode = net (generate() networks, as in the old tp_slope.csv), stats (output(stats), as the R side); t2000, t102000 = mean of the two timed calls at that interval (nwergm) or the single call (ergm); us_per_step = 1e6 (t102000 - t2000) / (20 x 100000)"; echo "start $(date -Is)"; } > results/tp_slope3.txt
echo "prog,model,rep,mode,t2000,t102000,us_per_step" > results/tp_slope3.csv
while IFS='|' read -r label th rform nform; do
 for rep in 1 2 3; do
  l=$(taskset -c 6 Rscript scripts/profiling/ergm_tp.R 100 "$th" "$rform" 2>/dev/null | grep "^ergm")
  t1=$(echo "$l" | sed 's/.*times \([0-9.]*\) \/ \([0-9.]*\) s.*/\1/'); t2=$(echo "$l" | sed 's/.*times \([0-9.]*\) \/ \([0-9.]*\) s.*/\2/')
  echo "ergm,$label,$rep,stats,$t1,$t2,$(python3 -c "print(1e6*($t2-$t1)/(20*100000))")" >> results/tp_slope3.csv
  export N=100 THETA="$(echo $th | tr ',' ' ')" TERMS="$nform"
  (cd logs; taskset -c 6 $STATA -b do $BENCH/scripts/profiling/ergm_tp3.do >/dev/null 2>&1)
  python3 -I - "$label" "$rep" >> results/tp_slope3.csv <<'PY'
import sys, re, collections
d = collections.defaultdict(list)
for l in open("logs/ergm_tp3.log"):
    m = re.match(r"TP3 (\w+) (\d+)\s+([0-9.]+)", l)
    if m: d[(m.group(1), int(m.group(2)))].append(float(m.group(3)))
for mode in ("net", "stats"):
    a = sum(d[(mode, 2000)]) / len(d[(mode, 2000)]); b = sum(d[(mode, 102000)]) / len(d[(mode, 102000)])
    print("nwergm,%s,%s,%s,%.4f,%.4f,%.4f" % (sys.argv[1], sys.argv[2], mode, a, b, 1e6 * (b - a) / 2e6))
PY
 done
done <<'LIST'
edges|-3|edges|edges
gwesp|-3,0.5|edges+gwesp(0.5,fixed=TRUE)|edges gwesp(.5)
triangle|-3,0.1|edges+triangle|edges triangle
LIST
echo "end $(date -Is)" >> results/tp_slope3.txt; touch results/tp_slope3.done

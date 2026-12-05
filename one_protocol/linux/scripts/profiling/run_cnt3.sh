#!/bin/bash
# nwergm 1.16.0 callgrind and planned-proposal counts (gap-filling c). STRICTLY one job at a time, core 6.
#  1. planned proposals (gdb): OUTPFX=cnt3 count_planned2.py A..F  -> results/cnt3_A..F.csv   (replaces cnt2_113_*.csv and cnt2_151_L.csv)
#  2. callgrind of ergm::simulate and nwergm simulate (1.16.0, native plugin), 100 actors, nsim 20, burn-in 200000, interval 2000 vs 102000,
#     branch+cache simulation, specs edges / gwesp / triangle (as scripts/profiling/tp_cg4.sh)  -> results/cg4_1160/, summary results/cnt3_kernel.csv
#  3. callgrind of complete fits B1, B3 seeds 1-3 (as scripts/benchmark/prop_cg2.sh)             -> results/cg6_1160/, summary results/cnt3_fits.csv
export BENCH=${BENCH:-$(cd "$(dirname "$0")/../.." && pwd)}; B=$BENCH; cd "$B" || exit 1; mkdir -p logs results; source env/env9.sh; export BENCH=$B SCR NW3 STATA R_LIBS_USER
VG=$HOME/nwtest/valenv/bin/valgrind; C=6
S=results/cnt3_status.txt
{ echo "versions: nwcommands 3.43.2, nwergm 1.17.1, ergm 4.12.0, stata-mp 19.5, $($VG --version); env9.sh; core $C"; echo "start $(date -Is)"; } > $S
# 1
export OUTPFX=cnt3
for p in A:B1 B:B4 C:B5 D:B6 E:Lazega F:Mesa; do python3 -I scripts/profiling/count_planned2.py ${p%%:*} $C ${p##*:} > logs/cnt3_${p%%:*}.log 2>&1; done
echo "planned done $(date -Is)" >> $S
# 2
mkdir -p results/cg4_1160 logs/cg4_1160
NWC=$NW3/nwcommands; T=$NW3/nwergm
export NWC BENCH_PLUS=$SCR/plus_empty BENCH_PROCS=1 BENCH_ADOPATH="$NWC:$NWC/lib:$NWC/lib/plugins/unix:$T:$T/lib:$T/lib/plugins/unix"
for spec in "edges|-3|edges|edges" "gwesp|-3,0.5|edges+gwesp(0.5,fixed=TRUE)|edges gwesp(.5)" "triangle|-3,0.1|edges+triangle|edges triangle"; do
 IFS='|' read -r lab th rf nf <<< "$spec"
 for I in 2000 102000; do
  taskset -c $C $VG --tool=callgrind --cache-sim=yes --branch-sim=yes --trace-children=yes --callgrind-out-file=$B/results/cg4_1160/er_${lab}_$I.%p.out Rscript scripts/profiling/tp_one.R 100 "$th" "$rf" $I > results/cg4_1160/er_${lab}_$I.log 2>&1
  (cd logs/cg4_1160; N=100 THETA="$(echo $th | tr ',' ' ')" TERMS="$nf" INT=$I taskset -c $C $VG --tool=callgrind --cache-sim=yes --branch-sim=yes --trace-children=yes --callgrind-out-file=$B/results/cg4_1160/nw_${lab}_$I.%p.out $STATA -b do $B/scripts/profiling/tp_one.do > $B/results/cg4_1160/nw_${lab}_$I.log 2>&1)
  echo "kernel $lab $I done $(date -Is)" >> $S
 done
done
python3 -I scripts/profiling/cnt3_parse_kernel.py > logs/cnt3_kernel_parse.log 2>&1
# 3
mkdir -p results/cg6_1160
for m in B1 B3; do for s in 1 2 3; do
  LOGLIK=1 taskset -c $C $VG --tool=callgrind --trace-children=yes --callgrind-out-file=$B/results/cg6_1160/er_${m}_$s.%p.out Rscript scripts/profiling/ergm_fit1b.R $m $s /tmp/x > results/cg6_1160/er_${m}_$s.log 2>&1
  mkdir -p logs/cg6_1160/${m}_$s; (cd logs/cg6_1160/${m}_$s; MODEL=$m SEED=$s OUT=/tmp/x6 BENCH_PLUS=$SCR/plus_empty NWC=$NWC BENCH_ADOPATH="$BENCH_ADOPATH" EXTRA="" BENCH_PROCS=1 taskset -c $C $VG --tool=callgrind --trace-children=yes --callgrind-out-file=$B/results/cg6_1160/nw_${m}_$s.%p.out $STATA -b do $B/scripts/profiling/ergm_nw_count.do > $B/results/cg6_1160/nw_${m}_$s.log 2>&1)
  echo "fit $m $s done $(date -Is)" >> $S
done; done
python3 -I scripts/profiling/cnt3_parse_fits.py > logs/cnt3_fits_parse.log 2>&1
echo "end $(date -Is)" >> $S; touch results/cnt3.done

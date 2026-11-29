#!/bin/bash
# Replacement for the (missing) driver of Table cg: callgrind of one fit of series models M2 and M6 with phase-3 length K3 = 20 and 220 (seed 1), RSiena and nwsaom;
# instructions/calls per phase-3 simulation = (long - short) / 200 via cgparse.py.  Usage: cg_series.sh CORE   (one fit at a time on that core)
export BENCH=${BENCH:-$HOME/nwlinux_edge/RR3}; cd $BENCH; source env/env.sh; export BENCH; C=$1; VG=$HOME/nwtest/valenv/bin/valgrind
mkdir -p results/cg_series logs/cgs
export NWC=$NW3/nwcommands BENCH_PLUS=$SCR/plus_empty BENCH_PROCS=1 BENCH_ADOPATH="$NW3/nwcommands:$NW3/nwcommands/lib:$NW3/nwcommands/lib/plugins/unix:$NW3/nwsaom:$NW3/nwsaom/lib:$NW3/nwsaom/lib/plugins/unix"
for m in M2 M6; do for k in 20 220; do
  rm -f results/cg_series/rs_${m}_$k.*.out results/cg_series/nw_${m}_$k.*.out
  (cd logs/cgs; taskset -c $C $VG --tool=callgrind --trace-children=yes --callgrind-out-file=$BENCH/results/cg_series/rs_${m}_$k.%p.out Rscript $BENCH/scripts/profiling/saom_series.R $m 1 $k > rs_${m}_$k.log 2>&1)
  (cd logs/cgs; MODEL=$m SEED=1 K3=$k taskset -c $C $VG --tool=callgrind --trace-children=yes --callgrind-out-file=$BENCH/results/cg_series/nw_${m}_$k.%p.out $STATA -b do $BENCH/scripts/profiling/saom_series.do > nw_${m}_$k.log 2>&1)
done; done
touch results/cg_series.done

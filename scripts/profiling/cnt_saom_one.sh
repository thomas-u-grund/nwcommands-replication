#!/bin/bash
# callgrind of one complete SAOM fit without warm-up.  Usage: cnt_saom_one.sh MODEL SEED rsiena|nwsaom CORE
export BENCH=${BENCH:-$(cd "$(dirname "$0")/../.." && pwd)}; B=$BENCH; cd "$B" || exit 1; mkdir -p logs results; source env/env7.sh; export BENCH SCR NW3 STATA R_LIBS_USER
M=$1; S=$2; P=$3; C=$4; VG=$HOME/nwtest/valenv/bin/valgrind
W=$B/logs/cnt/${P}_${M}_${S}; mkdir -p $W; rm -f $B/results/cnt/${P}_${M}_${S}.*.out
OUTF=$B/results/cnt/${P}_${M}_${S}.%p.out
if [ "$P" = rsiena ]; then
  (cd $W; BENCH=$B taskset -c $C $VG --tool=callgrind --trace-children=yes --callgrind-out-file=$OUTF Rscript $B/scripts/profiling/saom_cnt.R $M $S $W/out.txt 1 > $W/log.txt 2>&1)
else
  NWC=$NW3/nwcommands; NWS=$NW3/nwsaom
  (cd $W; MODEL=$M SEED=$S OUT=$W/out.txt CORES=1 BENCH=$B BENCH_PLUS=$SCR/plus_empty BENCH_PROCS=1 NWC=$NWC \
   BENCH_ADOPATH="$NWC:$NWC/lib:$NWC/lib/plugins/unix:$NWS:$NWS/lib:$NWS/lib/plugins/unix" \
   taskset -c $C $VG --tool=callgrind --trace-children=yes --callgrind-out-file=$OUTF $STATA -b do $B/scripts/profiling/saom_cnt.do > $W/log.txt 2>&1)
fi
touch $B/results/cnt/${P}_${M}_${S}.done

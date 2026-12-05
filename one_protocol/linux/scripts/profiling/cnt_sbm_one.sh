#!/bin/bash
# callgrind of one complete block-model fit without warm-up.  Usage: cnt_sbm_one.sh NET SEED sbm|blockmodels|nwsbm CORE [TAG]
export BENCH=${BENCH:-$(cd "$(dirname "$0")/../.." && pwd)}; B=$BENCH; cd "$B" || exit 1; mkdir -p logs results; source env/env7.sh; export BENCH SCR NW3 STATA R_LIBS_USER
N=$1; S=$2; P=$3; C=$4; VG=$HOME/nwtest/valenv/bin/valgrind
W=$B/logs/cnt/${P}_${N}_${S}; mkdir -p $W; rm -f $B/results/cnt/${P}_${N}_${S}.*.out
OUTF=$B/results/cnt/${P}_${N}_${S}.%p.out
if [ "$P" = nwsbm ]; then
  NWC=$NW3/nwcommands; NWS=$SCR/nw8b/nwsbm
  (cd $W; NET=$N SEED=$S OUT=$W/out.txt BENCH=$B BENCH_PLUS=$SCR/plus_empty BENCH_PROCS=1 NWC=$NWC \
   BENCH_ADOPATH="$NWC:$NWC/lib:$NWC/lib/plugins/unix:$NWS:$NWS/lib:$NWS/lib/plugins/unix" \
   taskset -c $C $VG --tool=callgrind --trace-children=yes --callgrind-out-file=$OUTF $STATA -b do $B/scripts/profiling/sbm_cnt.do > $W/log.txt 2>&1)
else
  (cd $W; BENCH=$B R_LIBS_USER=$HOME/nwtest/Rlib_lsm:$R_LIBS_USER taskset -c $C $VG --tool=callgrind --trace-children=yes --callgrind-out-file=$OUTF Rscript $B/scripts/profiling/sbm_cnt.R $N $S $W/out.txt $P > $W/log.txt 2>&1)
fi
touch $B/results/cnt/${P}_${N}_${S}.done

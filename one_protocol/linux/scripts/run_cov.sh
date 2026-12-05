#!/bin/bash
# Section 2.3 coverage runs on the one-protocol trees (not timed); original coverage/*.do unchanged (copied to covbench/coverage).
export BENCH=$HOME/nwtest/one; source $BENCH/env/env.sh; SCRX=$BENCH/scr
export BENCH=$HOME/nwtest/one/covbench BENCH_PLUS=$SCRX/plus_empty BENCH_PROCS=1 NWC=$SCRX/trees/nwcommands
A=$SCRX/trees; ad=$A/nwcommands:$A/nwcommands/lib:$A/nwcommands/lib/plugins/unix
for p in $A/nwergm $A/nwsaom $A/nwdynam $A/nwlsm $A/nwsbm; do ad=$ad:$p:$p/lib:$p/lib/plugins/unix; done
export BENCH_ADOPATH=$ad
cd $BENCH/logs || exit 1
for d in saom_cov saom_cov3 lsm_sbm_cov dynam_cov; do echo "start $d $(date -Is)"; taskset -c 8 $STATA -b do $BENCH/coverage/$d.do >/dev/null 2>&1; echo "end $d rc=$? $(date -Is)"; done
touch $BENCH/cov.done

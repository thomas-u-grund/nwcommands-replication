#!/bin/bash
# Section 2.3 coverage runs on 3.39.0 trees (not timed). Replacement driver: original coverage/*.do from bench_linux/coverage, unchanged.
export BENCH=$HOME/nwlinux_edge/RR3; source $BENCH/env/env.sh; SCRX=$HOME/nwlinux_edge/RR2/scr
export BENCH=$HOME/nwlinux_edge/RR3/covbench BENCH_PLUS=$SCRX/plus_empty BENCH_PROCS=1 NWC=$SCRX/treeA/nwcommands
A=$SCRX/treeA; Bt=$SCRX/treeB; ad=$A/nwcommands:$A/nwcommands/lib:$A/nwcommands/lib/plugins/unix
for p in $A/nwergm $A/nwsaom $A/nwdynam $Bt/nwlsm $Bt/nwsbm; do ad=$ad:$p:$p/lib:$p/lib/plugins/unix; done
export BENCH_ADOPATH=$ad
cd $BENCH/logs
for d in saom_cov saom_cov3 lsm_sbm_cov dynam_cov; do echo "start $d $(date -Is)"; taskset -c 8 $STATA -b do $BENCH/coverage/$d.do >/dev/null 2>&1; echo "end $d rc=$? $(date -Is)"; done
touch $BENCH/cov.done

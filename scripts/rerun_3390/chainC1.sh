#!/bin/bash
export BENCH=$HOME/nwlinux_edge/RR3; cd $BENCH; source env/env7.sh; export BENCH SCR NW3 R_LIBS_USER
rm -f results/saom_chain.txt
for m in M3 M4 M5 M6 M2; do taskset -c 6 Rscript scripts/profiling/saom_chain.R $m 2>/dev/null | grep "^CHAIN" >> results/saom_chain.txt; done
for m in R1 U2; do DIAGOUT=$BENCH/results/saom_diag_$m.txt taskset -c 6 Rscript scripts/profiling/saom_diag.R $m 1 > logs/saom_diag_$m.out 2>&1; done
touch results/chainC1.done

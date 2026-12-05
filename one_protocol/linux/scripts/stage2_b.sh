#!/bin/bash
# stage 2 part b: strictly sequential timed/diagnostic steps, then callgrind pool. Mirrors vcheck/bench/scripts/rerun_3390 chains B1..B6, C1.
export BENCH=$HOME/nwtest/one; cd $BENCH; source env/env.sh; export BENCH SCR NW3 STATA R_LIBS_USER
step() { n=$1; shift; echo "start $n $(date -Is)" >> logs/stage2/b.log; "$@" >> logs/stage2/b_$n.out 2>&1; echo "end $n rc=$? $(date -Is)" >> logs/stage2/b.log; }
step k3run bash scripts/profiling/k3run.sh
step series_run bash scripts/profiling/series_run.sh
step series_runR bash scripts/profiling/series_runR.sh
step core_time bash scripts/core_time_new.sh
step ergm_step python3 scripts/profiling/ergm_step.py
step sbm_grid bash scripts/benchmark/sbm_grid.sh
step sbm_ari bash scripts/checks/run_sbm_ari.sh 112 $SCR/trees/nwsbm
step build bash -c 'cd scripts/profiling/shim && gcc -shared -fPIC -O2 -o shim.so shim.c -ldl'
step decomp bash -c 'python3 scripts/profiling/shim/run_decomp.py > results/decomp_all.txt'
step cov bash scripts/run_cov.sh
step profiles bash scripts/profiling/profiles.sh
step prof_all python3 scripts/profiling/prof_all.py
step saom_chain bash -c 'rm -f results/saom_chain.txt; for m in M3 M4 M5 M6 M2; do taskset -c 6 Rscript scripts/profiling/saom_chain.R $m 2>/dev/null | grep "^CHAIN" >> results/saom_chain.txt; done; for m in R1 U2; do DIAGOUT=$BENCH/results/saom_diag_$m.txt taskset -c 6 Rscript scripts/profiling/saom_diag.R $m 1 > logs/saom_diag_$m.out 2>&1; done'
step d4 bash -c 'for e in default default_c gather_compute; do taskset -c 6 Rscript scripts/checks/d4_conv.R $e > results/d4_goldfish_$e.txt 2>&1; done; MODELS=1 taskset -c 6 $STATA -b do scripts/checks/d4_conv_nw.do > results/d4_nwdynam.txt 2>&1'
step cntpool python3 scripts/profiling/cnt_pool.py logs/stage2/cnt_jobs.txt 2,4,6,8,10,12
step cntcsv python3 scripts/profiling/make_cnt_csv.py
touch logs/stage2/b.done

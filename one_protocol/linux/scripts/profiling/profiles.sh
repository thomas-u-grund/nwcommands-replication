#!/bin/bash
# R-level profiles (not timing runs): where the time of one R fit goes
export BENCH=${BENCH:-$(cd "$(dirname "$0")/../.." && pwd)}; cd "$BENCH" || exit 1; mkdir -p logs results; source env/env.sh; export BENCH
L=$HOME/nwtest/Rlib_lsm:$R_LIBS_USER
PROFOUT=results/prof_ergm_B6.txt taskset -c 8 Rscript scripts/profiling/prof_wrap.R scripts/benchmark/ergm_one.R B6 1 /tmp/p1.tsv >/dev/null 2>&1
PROFOUT=results/prof_ergm_B4.txt taskset -c 8 Rscript scripts/profiling/prof_wrap.R scripts/benchmark/ergm_one.R B4 1 /tmp/p2.tsv >/dev/null 2>&1
PROFOUT=results/prof_goldfish_C1_e5000_n20.txt taskset -c 8 Rscript scripts/profiling/prof_wrap.R scripts/benchmark/dynam_gf.R e5000_n20 C1 default_c /tmp/p3.tsv >/dev/null 2>&1
PROFOUT=results/prof_latentnet_n100.txt R_LIBS_USER=$L taskset -c 8 Rscript scripts/profiling/prof_wrap.R scripts/benchmark/lsm_one.R lsm_n100 1 /tmp/p4.tsv >/dev/null 2>&1
PROFOUT=results/prof_sbm_n200.txt R_LIBS_USER=$L taskset -c 8 Rscript scripts/profiling/prof_wrap.R scripts/benchmark/sbm_one.R sbm_n200 1 /tmp/p5.tsv sbm >/dev/null 2>&1
touch results/profiles.done

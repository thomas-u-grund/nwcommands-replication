#!/bin/bash
# goldfish 1.6.12 default_c, D1 (C1_e20000_n100): preprocessing reuse, 5 repeats, one process each, core 6, one thread. Output logs/gfc/rep<k>.txt
export BENCH=${BENCH:-$(cd "$(dirname "$0")/../.." && pwd)}; cd "$BENCH" || exit 1; mkdir -p logs results; source env/env7.sh; export BENCH SCR NW3 STATA R_LIBS_USER OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for k in 1 2 3 4 5; do taskset -c 6 Rscript scripts/checks/gf_cache.R e20000_n100 logs/gfc/rep$k.txt > logs/gfc/rep$k.log 2>&1; done
touch results/gfcache.done

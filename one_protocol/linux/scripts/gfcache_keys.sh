#!/bin/bash
# rerun of gf_cache.R (D1, goldfish 1.6.12 default_c), 5 repeats, keeping the per-key output files (the benchlib rows kept only the scratch time). core 6, 1 thread.
export BENCH=$HOME/nwtest/one; cd $BENCH; source env/env.sh; export BENCH OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for k in 1 2 3 4 5; do taskset -c 6 Rscript scripts/checks/gf_cache.R e20000_n100 results/gfcache_keys/rep$k.txt default_c > results/gfcache_keys/rep$k.log 2>&1; done
touch results/gfcache_keys/DONE

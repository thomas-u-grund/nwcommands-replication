# Template of the environment used for the 3.39.0 rerun (the original env/env*.sh pointed to machine-specific folders).
# Copy, set the four variables, then: source env_template.sh
export BENCH=${BENCH:-<path of this repository>}            # repository root
export SCR=${SCR:-<folder with the package checkouts>}      # contains treeA (nwcommands nwergm nwsaom nwdynam) and treeB (nwlsm nwsbm) or one folder per package
export NW3=$SCR/<folder holding nwcommands, nwergm, nwsaom, nwdynam>   # was nw7 = treeA
export STATA=${STATA:-<path of stata-mp>}
export R_LIBS_USER=<R library with RSiena 1.6.14>:<R library with ergm 4.12.0, goldfish 1.6.12, sbm, blockmodels>:<user library, R 4.6>
export PYTHONDONTWRITEBYTECODE=1
# valgrind 3.28.0 for the count jobs (callgrind with --cache-sim=yes --branch-sim=yes for the kernel runs): export VG=<path>/valgrind
# Timed jobs: taskset -c <one physical core>; Stata single-threaded (BENCH_PROCS=1); an empty PLUS/PERSONAL folder (BENCH_PLUS) for every Stata run.

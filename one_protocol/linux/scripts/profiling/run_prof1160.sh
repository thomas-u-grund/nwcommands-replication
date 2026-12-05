#!/bin/bash
# nwergm 1.16.0 profiles (gap-filling d): same four jobs as scripts/profiling/prof_all.py (R_ergm and S_nwergm, B6 and Lazega), one at a time on core 6; outputs results/prof2/<name>_1160.txt
export BENCH=${BENCH:-$(cd "$(dirname "$0")/../.." && pwd)}; cd "$BENCH" || exit 1; mkdir -p logs results; source env/env9.sh; export BENCH SCR NW3 STATA R_LIBS_USER
{ echo "command: python3 -I scripts/profiling/prof_all_1160.py (jobs R_ergm_B6, R_ergm_Lazega, S_nwergm_B6, S_nwergm_Lazega; sampling profiler via LD_PRELOAD libsampler.so, taskset core 6)"; echo "versions: nwcommands 3.43.2, nwergm 1.17.1, ergm 4.12.0, stata-mp 19.5; env9.sh"; echo "start $(date -Is)"; } > results/prof2/prof_1160.txt
python3 -I scripts/profiling/prof_all_1160.py > logs/prof1160.log 2>&1
echo "end $(date -Is)" >> results/prof2/prof_1160.txt; touch results/prof1160.done

#!/bin/bash
# nwergm 1.16.0 time per step (gap-filling b): fit time without gdb / counted steps (mc_steps3, loglik 0), seeds 1-3, core 6, one job at a time
export BENCH=${BENCH:-$(cd "$(dirname "$0")/../.." && pwd)}; cd "$BENCH" || exit 1; mkdir -p logs results; source env/env9.sh; export BENCH SCR NW3 STATA R_LIBS_USER
{ echo "command: python3 -I scripts/profiling/step_time3.py (taskset core 6; steps from results/cnt3_*.csv loglik 0; models B4 B5 B6 Lazega Mesa, seeds 1-3, no-loglik)"; echo "versions: nwcommands 3.36.1, nwergm 1.16.0, ergm 4.12.0, stata-mp 19.5; env9.sh"; echo "start $(date -Is)"; } > results/step_time3.txt
python3 -I scripts/profiling/step_time3.py > logs/step_time3.log 2>&1
echo "end $(date -Is)" >> results/step_time3.txt; touch results/step_time3.done

#!/bin/bash
# nwergm 1.16.0 step counts (gap-filling a). One job at a time, pinned to core 6. Sidecar: results/mc_steps3.txt
export BENCH=${BENCH:-$(cd "$(dirname "$0")/../.." && pwd)}; cd "$BENCH" || exit 1; mkdir -p logs results; source env/env9.sh; export BENCH SCR NW3 STATA R_LIBS_USER OUTPFX=mc_steps3
{ echo "command: OUTPFX=mc_steps3 python3 -I scripts/profiling/count_steps2.py LANE 6 MODEL  (A=B1 B=B4 C=B5 D=B6 E=Lazega F=Mesa), LLMODES='1 0', seeds 1-7, taskset core 6"
  echo "env9.sh: nwcommands $(grep -m1 -o 'version [0-9.]*' $NW3/nwcommands/nwcommands.ado) nwergm $(grep -m1 -o 'version [0-9.]*' $NW3/nwergm/nwergm.ado)"; echo "start $(date -Is)"; } > results/mc_steps3.txt
for p in A:B1 B:B4 C:B5 D:B6 E:Lazega F:Mesa; do python3 -I scripts/profiling/count_steps2.py ${p%%:*} 4 ${p##*:} > logs/mc_steps3_${p%%:*}.log 2>&1; done
echo "end $(date -Is)" >> results/mc_steps3.txt; touch results/mc_steps3.done

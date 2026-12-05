#!/bin/bash
# peer gap requests: planned proposal counts for B2 (G) and B3 (H), then the ERGM equal-settings arms. One job at a time.
export BENCH=$HOME/nwtest/one; cd $BENCH; source env/env9.sh; export BENCH SCR NW3 STATA R_LIBS_USER
echo "$(date -Is) start cnt3_GH" >> logs/stage2/c.log
export OUTPFX=cnt3
for p in G:B2 H:B3; do python3 -I scripts/profiling/count_planned2.py ${p%%:*} 6 ${p##*:} > logs/cnt3_${p%%:*}.log 2>&1; done
echo "$(date -Is) end cnt3_GH; start ergm_eq" >> logs/stage2/c.log
( export BENCH_CPUS=8 BENCH_PROCS=1 MAXREPS=5; python3 scripts/benchmark/plan_ergm_eq_one.py > logs/stage2/ergm_eq.out 2>&1 )
echo "$(date -Is) end ergm_eq" >> logs/stage2/c.log; touch logs/stage2/c.done

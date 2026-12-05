#!/bin/bash
# stage 2, part a: ergm step counts, time per step, planned proposals + callgrind, profiles, sampler throughput. One job at a time (core 6).
cd ~/nwtest/one; for s in run_steps3 run_steptime3 run_cnt3 run_prof1160 tp_run3 tp_run4; do
 echo "$(date -Is) start $s" >> logs/stage2/a.log; bash scripts/profiling/$s.sh > logs/stage2/$s.out 2>&1; echo "$(date -Is) end $s rc $?" >> logs/stage2/a.log; done
touch logs/stage2/a.done

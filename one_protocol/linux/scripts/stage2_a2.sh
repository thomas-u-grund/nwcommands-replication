#!/bin/bash
cd ~/nwtest/one; for s in run_steptime3 run_prof1160 tp_run3 tp_run4; do
 echo "$(date -Is) start $s" >> logs/stage2/a2.log; bash scripts/profiling/$s.sh > logs/stage2/$s.out 2>&1; echo "$(date -Is) end $s rc $?" >> logs/stage2/a2.log; done
touch logs/stage2/a2.done

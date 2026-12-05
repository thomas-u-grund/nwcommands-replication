#!/bin/bash
cd ~/nwtest/more
for m in S50 S100 S200 S500 L1 G1; do
  ( perl -e 'alarm 1500; exec @ARGV' python3 scripts/alaam/alaamee_fit.py $m sa 1 0 /home/USER/nwtest/more/alaam/work/probe/${m}_sa > logs/probe_${m}_sa.log 2>&1 ) &
  ( perl -e 'alarm 1500; exec @ARGV' python3 scripts/alaam/alaamee_fit.py $m ee 1 0 /home/USER/nwtest/more/alaam/work/probe/${m}_ee 5000 > logs/probe_${m}_ee.log 2>&1 ) &
done
wait
touch /home/USER/nwtest/more/alaam/work/probe/DONE

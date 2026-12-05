cd $BENCH/scripts/benchmark
( export BENCH_LANE=A BENCH_CPUS=4; python3 plan_one.py ergm B1,B1_noll > $BENCH/logs/smoke_ergm.log 2>&1; python3 plan_one.py dynam C1_e200_n20 > $BENCH/logs/smoke_dynam.log 2>&1 ) &
( export BENCH_LANE=B BENCH_CPUS=6; python3 plan_one.py saom_main N1 > $BENCH/logs/smoke_saom.log 2>&1; python3 plan_one.py saom_extra X1 > $BENCH/logs/smoke_saomx.log 2>&1 ) &
( export BENCH_LANE=C BENCH_CPUS=8; python3 plan_one.py lsm lsm_n50 > $BENCH/logs/smoke_lsm.log 2>&1; python3 plan_one.py sbm sbm_n50 > $BENCH/logs/smoke_sbm.log 2>&1; python3 plan_one.py rem S1_nodsnd_nidrec_e200 > $BENCH/logs/smoke_rem.log 2>&1 ) &
wait; touch $BENCH/logs/smoke.done

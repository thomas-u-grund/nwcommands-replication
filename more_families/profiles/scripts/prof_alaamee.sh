# cProfile of one ALAAMEE EE run (50,000 iterations). Usage: prof_alaamee.sh MODEL CPU   (env BENCH)
source $BENCH/env.sh
W=$BENCH/resultsB/cprof/work_$1; mkdir -p $W
taskset -c $2 python3 -m cProfile -o $BENCH/resultsB/cprof/$1_ee.prof $BENCH/scripts/alaam/alaamee_fit.py $1 ee 1 0 $W > $BENCH/resultsB/cprof/$1_ee.stdout 2>&1
touch $BENCH/resultsB/cprof/$1.done

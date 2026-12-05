# cProfile of one ALAAMEE SA fit (seed 1; GoF skipped). Usage: prof_alaamee_sa.sh MODEL CPU
source $BENCH/env.sh
W=$BENCH/resultsB/cprof/work_$1_sa; mkdir -p $W
taskset -c $2 python3 -m cProfile -o $BENCH/resultsB/cprof/$1_sa.prof $BENCH/scripts/alaam/alaamee_fit.py $1 sa 1 0 $W > $BENCH/resultsB/cprof/$1_sa.stdout 2>&1
touch $BENCH/resultsB/cprof/$1_sa.done

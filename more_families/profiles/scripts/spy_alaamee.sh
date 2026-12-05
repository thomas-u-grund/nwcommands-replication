# py-spy (sampling, 100 Hz, no instrumentation) of one ALAAMEE fit. Usage: spy_alaamee.sh MODEL METHOD(ee|sa) CPU   (env BENCH; py-spy in $BENCH/scr/pyspy_venv)
source $BENCH/env.sh
W=$BENCH/resultsB/pyspy/work_$1_$2; mkdir -p $W
taskset -c $3 $BENCH/scr/pyspy_venv/bin/py-spy record -r 100 -f raw -o $BENCH/resultsB/pyspy/$1_$2.raw -- python3 $BENCH/scripts/alaam/alaamee_fit.py $1 $2 1 0 $W > $BENCH/resultsB/pyspy/$1_$2.stdout 2>&1
touch $BENCH/resultsB/pyspy/$1_$2.done

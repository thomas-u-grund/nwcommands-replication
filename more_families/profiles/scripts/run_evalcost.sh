source $BENCH/env.sh
for s in S1_nodsnd_nidrec S5_covariates; do for z in e200 e1000 e5000_n20 e5000 e5000_n100 e20000; do taskset -c 8 Rscript $BENCH/scripts/partA/rel_evalcost.R $z $s 2>/dev/null | grep -E "^S[15]_" >> $BENCH/resultsA/A4_relevent_evalcost.csv; done; done
touch $BENCH/resultsA/evalcost_DONE

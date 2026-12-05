source $BENCH/env.sh; export OUTP=$BENCH/resultsA/prof
for c in "e5000 S1_nodsnd_nidrec" "e1000 S3_degree4_inertia" "e5000 S5_covariates" "e20000 S1_nodsnd_nidrec"; do
  taskset -c ${REL_CPU:-4} Rscript $BENCH/scripts/partA/rel_count.R $c TRUE 1 2>&1 | grep ^cell >> $BENCH/resultsA/A3_relevent_counts_prof.txt
done
touch $BENCH/resultsA/relprof_DONE

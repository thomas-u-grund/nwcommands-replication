source $BENCH/env.sh
for c in "e200 S1_nodsnd_nidrec" "e1000 S1_nodsnd_nidrec" "e200 S3_degree4_inertia" "e1000 S5_covariates" "e5000 S5_covariates" "e5000_n100 S5_covariates"; do for h in TRUE FALSE; do
  taskset -c ${REL_CPU:-6} Rscript $BENCH/scripts/partA/rel_count.R $c $h 2>&1 | grep ^cell >> $BENCH/resultsA/A3_relevent_counts.txt
done; done
touch $BENCH/resultsA/relcount_DONE

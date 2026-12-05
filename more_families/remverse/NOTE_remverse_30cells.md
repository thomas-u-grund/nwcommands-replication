# remverse vs nwrem vs relevent (REM cells S1, S3, S5 x e200, e5000, e20000)
Versions: remify 4.1.0, remstats 4.1.0, remstimate 3.1.0 (separate user library), R 4.6.0 reference BLAS; nwrem 1.7.3 and relevent 1.2.1 times = one-protocol rows (no re-run: machine and releases unchanged).
Protocol: fresh process per fit, untimed warm-up (e200, same set, whole pipeline), data read outside the timers, one pinned P-core, 1 thread, 3 lanes, 5 repeats, 7200 s limit. Timers: remify, remstats (first=1), remstimate (frequentist MLE, ncores=1) separately; total = sum.
## Effect matching (verified; statistics array evaluated at the nwrem and relevent estimates reproduces their log likelihood to <1e-6 on e200 and e5000, all three sets)
NODSnd=outdegreeSender(prop), NIDRec=indegreeReceiver(prop), NIDSnd=indegreeSender(prop), NODRec=outdegreeReceiver(prop), FrPSndSnd=inertia(prop), FrRecSnd=reciprocity(prop) (1/(n-1) for empty history in both), CovSnd=send, CovRec=receive, CovInt=average (relevent/nwrem use x_j+x_k, remstats (x_j+x_k)/2, so coef(average)=2*coef(CovInt); converted back). remify: ordinal=TRUE, full risk set, actors=all n. remstats first=1 (default first=2 drops event 1 from the likelihood: ll differs by a constant). Ordinal: no baseline. Exact match, no differences in the model.
## Results, all 30 cells (medians of 5; all 150 fits ok). Columns as in the first note; converged_5 = fits with converged=TRUE out of 5.
| cell | n_ok | prep_s(remify+remstats) | est_s(remstimate) | total_s | nwrem_s | relevent_hessT_s | total/nwrem | maxrss_MB | ll_remverse | ll_nwrem | dll | converged_5 | iters | max|d|/SE_nwrem | max|d|/SE_remstimate | SE ratio remstimate/nwrem (min-max) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S1_nodsnd_nidrec_e200 | 5 | 0.007 | 0.049 | 0.057 | 0.0060 | 0.14 | 10 | 85 | -1164.006684 | -1164.006684 | -6.0e-08 | 5/5 | 48 | 0.0002 | 0.0003 | 0.76-0.77 |
| S1_nodsnd_nidrec_e1000 | 5 | 0.030 | 0.840 | 0.870 | 0.0110 | 1.13 | 79 | 136 | -6553.159787 | -6553.159787 | -1.0e-07 | 5/5 | 86 | 0.0003 | 0.0005 | 0.72-0.77 |
| S1_nodsnd_nidrec_e5000_n20 | 5 | 0.081 | 1.654 | 1.735 | 0.0160 | 3.31 | 108 | 170 | -27783.200789 | -27783.200789 | -6.0e-08 | 5/5 | 65 | 0.0003 | 0.0004 | 0.69-0.82 |
| S1_nodsnd_nidrec_e5000 | 5 | 0.502 | 9.542 | 10.045 | 0.0250 | 16.65 | 402 | 644 | -37440.452721 | -37440.452721 | -7.0e-08 | 5/5 | 73 | 0.0003 | 0.0004 | 0.68-0.81 |
| S1_nodsnd_nidrec_e5000_n100 | 5 | 1.804 | 50.145 | 51.944 | 0.0460 | 59.82 | 1129 | 2353 | -44844.870409 | -44844.870409 | -8.1e-07 | 0/5 | 100 | 0.0009 | 0.0012 | 0.73-0.74 |
| S1_nodsnd_nidrec_e20000 | 5 | 7.435 | 122.242 | 129.677 | 0.2050 | 427.21 | 633 | 9169 | -176520.712840 | -176520.712840 | -3.0e-08 | 5/5 | 58 | 0.0002 | 0.0003 | 0.66-0.87 |
| S2_degree4_e200 | 5 | 0.009 | 0.094 | 0.103 | 0.0070 | 0.30 | 15 | 91 | -1163.738986 | -1163.738986 | -7.0e-08 | 5/5 | 65 | 0.0002 | 0.0003 | 0.77-0.83 |
| S2_degree4_e1000 | 5 | 0.043 | 1.520 | 1.562 | 0.0190 | 3.20 | 82 | 166 | -6552.940679 | -6552.940675 | -4.5e-06 | 0/5 | 100 | 0.0020 | 0.0027 | 0.73-0.82 |
| S2_degree4_e5000_n20 | 5 | 0.133 | 3.689 | 3.822 | 0.0190 | 9.01 | 201 | 275 | -27741.615152 | -27741.615151 | -1.0e-07 | 5/5 | 99 | 0.0003 | 0.0003 | 0.82-0.92 |
| S2_degree4_e5000 | 5 | 0.819 | 20.425 | 21.244 | 0.0300 | 50.92 | 708 | 1208 | -37434.983445 | -37434.983440 | -5.0e-06 | 0/5 | 100 | 0.0018 | 0.0025 | 0.74-0.87 |
| S2_degree4_e5000_n100 | 5 | 3.140 | 81.984 | 85.121 | 0.0570 | 154.80 | 1493 | 4618 | -44814.457897 | -44814.457894 | -2.4e-06 | 0/5 | 100 | 0.0014 | 0.0019 | 0.75-0.82 |
| S2_degree4_e20000 | 5 | 12.456 | 267.293 | 279.712 | 0.2490 | 907.46 | 1123 | 18235 | -176375.951383 | -176375.951382 | -7.0e-08 | 5/5 | 79 | 0.0002 | 0.0003 | 0.70-0.92 |
| S3_degree4_inertia_e200 | 5 | 0.009 | 0.107 | 0.116 | 0.0110 | 7.10 | 11 | 98 | -1126.827065 | -1126.827064 | -6.0e-08 | 5/5 | 48 | 0.0002 | 0.0003 | 0.79-0.98 |
| S3_degree4_inertia_e1000 | 5 | 0.064 | 2.423 | 2.487 | 0.0570 | 109.17 | 44 | 207 | -6498.005148 | -6498.005146 | -2.7e-06 | 0/5 | 100 | 0.0014 | 0.0019 | 0.77-1.00 |
| S3_degree4_inertia_e5000_n20 | 5 | 0.181 | 5.611 | 5.792 | 0.1460 | 322.42 | 40 | 348 | -27697.100141 | -27697.100141 | -9.0e-08 | 5/5 | 99 | 0.0002 | 0.0003 | 0.84-0.98 |
| S3_degree4_inertia_e5000 | 5 | 1.205 | 32.029 | 33.240 | 0.6350 | 2715.32 | 52 | 1770 | -37242.344062 | -37242.344058 | -3.6e-06 | 0/5 | 100 | 0.0016 | 0.0019 | 0.77-0.98 |
| S3_degree4_inertia_e5000_n100 | 5 | 4.468 | 129.845 | 134.333 | 1.3140 | NA (0/1 ok) | 102 | 6885 | -44497.722414 | -44497.722405 | -9.0e-06 | 0/5 | 100 | 0.0025 | 0.0031 | 0.78-0.95 |
| S3_degree4_inertia_e20000 | 5 | 18.194 | 435.668 | 453.505 | 9.3480 | NA (0/1 ok) | 49 | 27299 | -175669.861908 | -175669.861908 | -7.0e-08 | 5/5 | 81 | 0.0002 | 0.0003 | 0.74-0.93 |
| S4_recency_e200 | 5 | 0.010 | 0.059 | 0.069 | 0.0090 | 0.41 | 8 | 89 | -1130.789561 | -1130.789561 | -3.0e-08 | 5/5 | 37 | 0.0002 | 0.0002 | 0.80-0.95 |
| S4_recency_e1000 | 5 | 0.072 | 1.332 | 1.404 | 0.0480 | 4.46 | 29 | 167 | -6516.697055 | -6516.697055 | -9.0e-08 | 5/5 | 85 | 0.0003 | 0.0004 | 0.74-0.97 |
| S4_recency_e5000_n20 | 5 | 0.256 | 2.679 | 2.937 | 0.1180 | 13.05 | 25 | 276 | -27761.969851 | -27761.969851 | -5.0e-08 | 5/5 | 69 | 0.0002 | 0.0003 | 0.78-0.98 |
| S4_recency_e5000 | 5 | 1.273 | 15.706 | 16.985 | 0.5800 | 89.80 | 29 | 1209 | -37326.011915 | -37326.011915 | -6.0e-08 | 5/5 | 74 | 0.0003 | 0.0004 | 0.70-0.98 |
| S4_recency_e5000_n100 | 5 | 4.714 | 82.339 | 87.123 | 0.7780 | 206.81 | 112 | 4619 | -44496.645060 | -44496.645059 | -5.8e-07 | 0/5 | 100 | 0.0007 | 0.0010 | 0.75-0.97 |
| S4_recency_e20000 | 5 | 25.377 | 202.602 | 227.840 | 6.6730 | 969.39 | 34 | 18234 | -176053.405584 | -176053.405584 | -4.0e-08 | 5/5 | 58 | 0.0002 | 0.0003 | 0.68-0.98 |
| S5_covariates_e200 | 5 | 0.011 | 0.082 | 0.093 | 0.0090 | 0.57 | 10 | 94 | -1160.261316 | -1160.261316 | -3.1e-07 | 5/5 | 43 | 0.0002 | 0.0003 | 0.73-1.00 |
| S5_covariates_e1000 | 5 | 0.045 | 1.733 | 1.779 | 0.0220 | 5.47 | 81 | 191 | -6550.431219 | -6550.431219 | 5.0e-08 | 5/5 | 88 | 0.0003 | 0.0004 | 0.72-1.00 |
| S5_covariates_e5000_n20 | 5 | 0.134 | 3.720 | 3.853 | 0.0260 | 15.49 | 148 | 317 | -27673.869077 | -27673.869078 | 2.4e-07 | 5/5 | 78 | 0.0003 | 0.0004 | 0.73-1.00 |
| S5_covariates_e5000 | 5 | 0.879 | 21.438 | 22.317 | 0.0400 | 83.70 | 558 | 1487 | -37405.459166 | -37405.459165 | -7.9e-07 | 5/5 | 80 | 0.0003 | 0.0004 | 0.71-1.00 |
| S5_covariates_e5000_n100 | 5 | 3.410 | 105.678 | 109.110 | 0.0760 | 300.43 | 1436 | 5754 | -44802.266728 | -44802.266726 | -1.7e-06 | 0/5 | 100 | 0.0013 | 0.0018 | 0.73-0.98 |
| S5_covariates_e20000 | 5 | 14.164 | 273.429 | 287.618 | 0.3370 | 1388.89 | 853 | 22767 | -176265.062691 | -176265.062691 | -2.0e-08 | 5/5 | 61 | 0.0002 | 0.0004 | 0.70-1.00 |

Profiles: results/prof_S3_e5000.txt, results/prof_S1_e20000.txt (script scripts/profile_rv.R). S3 e5000 first profile taken while the timed lanes ran is kept as results/prof_S3_e5000_during_lanes_discard.txt (not used).
Raw: raw/rv_fixed.csv (first 9 cells), raw/rv2.csv (21 cells), raw/summary30.csv.

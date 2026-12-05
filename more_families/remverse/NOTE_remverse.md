# remverse vs nwrem vs relevent (REM cells S1, S3, S5 x e200, e5000, e20000)
Versions: remify 4.1.0, remstats 4.1.0, remstimate 3.1.0 (separate user library), R 4.6.0 reference BLAS; nwrem 1.7.3 and relevent 1.2.1 times = one-protocol rows (no re-run: machine and releases unchanged).
Protocol: fresh process per fit, untimed warm-up (e200, same set, whole pipeline), data read outside the timers, one pinned P-core, 1 thread, 3 lanes, 5 repeats, 7200 s limit. Timers: remify, remstats (first=1), remstimate (frequentist MLE, ncores=1) separately; total = sum.
## Effect matching (verified; statistics array evaluated at the nwrem and relevent estimates reproduces their log likelihood to <1e-6 on e200 and e5000, all three sets)
NODSnd=outdegreeSender(prop), NIDRec=indegreeReceiver(prop), NIDSnd=indegreeSender(prop), NODRec=outdegreeReceiver(prop), FrPSndSnd=inertia(prop), FrRecSnd=reciprocity(prop) (1/(n-1) for empty history in both), CovSnd=send, CovRec=receive, CovInt=average (relevent/nwrem use x_j+x_k, remstats (x_j+x_k)/2, so coef(average)=2*coef(CovInt); converted back). remify: ordinal=TRUE, full risk set, actors=all n. remstats first=1 (default first=2 drops event 1 from the likelihood: ll differs by a constant). Ordinal: no baseline. Exact match, no differences in the model.
## Results (medians of 5; all fits ok)
| cell | n_ok | prep_s(remify+remstats) | est_s(remstimate) | total_s | nwrem_s | relevent_hessT_s | total/nwrem | maxrss_MB | ll_remverse | ll_nwrem | dll | converged | iters | max|d|/SE_nwrem | max|d|/SE_remstimate | SE ratio remstimate/nwrem (min-max) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S1_nodsnd_nidrec_e200 | 5 | 0.007 | 0.049 | 0.057 | 0.0060 | 0.14 | 10 | 85 | -1164.006684 | -1164.006684 | -6.0e-08 | 5/5 | 48 | 0.0002 | 0.0003 | 0.76-0.77 |
| S1_nodsnd_nidrec_e5000 | 5 | 0.502 | 9.542 | 10.045 | 0.0250 | 16.65 | 402 | 644 | -37440.452721 | -37440.452721 | -7.0e-08 | 5/5 | 73 | 0.0003 | 0.0004 | 0.68-0.81 |
| S1_nodsnd_nidrec_e20000 | 5 | 7.435 | 122.242 | 129.677 | 0.2050 | 427.21 | 633 | 9169 | -176520.712840 | -176520.712840 | -3.0e-08 | 5/5 | 58 | 0.0002 | 0.0003 | 0.66-0.87 |
| S3_degree4_inertia_e200 | 5 | 0.009 | 0.107 | 0.116 | 0.0110 | 7.10 | 11 | 98 | -1126.827065 | -1126.827064 | -6.0e-08 | 5/5 | 48 | 0.0002 | 0.0003 | 0.79-0.98 |
| S3_degree4_inertia_e5000 | 5 | 1.205 | 32.029 | 33.240 | 0.6350 | 2715.32 | 52 | 1770 | -37242.344062 | -37242.344058 | -3.6e-06 | 0/5 | 100 | 0.0016 | 0.0019 | 0.77-0.98 |
| S3_degree4_inertia_e20000 | 5 | 18.194 | 435.668 | 453.505 | 9.3480 | NA (0/1 ok) | 49 | 27299 | -175669.861908 | -175669.861908 | -7.0e-08 | 5/5 | 81 | 0.0002 | 0.0003 | 0.74-0.93 |
| S5_covariates_e200 | 5 | 0.011 | 0.082 | 0.093 | 0.0090 | 0.57 | 10 | 94 | -1160.261316 | -1160.261316 | -3.1e-07 | 5/5 | 43 | 0.0002 | 0.0003 | 0.73-1.00 |
| S5_covariates_e5000 | 5 | 0.879 | 21.438 | 22.317 | 0.0400 | 83.70 | 558 | 1487 | -37405.459166 | -37405.459165 | -7.9e-07 | 5/5 | 80 | 0.0003 | 0.0004 | 0.71-1.00 |
| S5_covariates_e20000 | 5 | 14.164 | 273.429 | 287.618 | 0.3370 | 1388.89 | 853 | 22767 | -176265.062691 | -176265.062691 | -2.0e-08 | 5/5 | 61 | 0.0002 | 0.0004 | 0.70-1.00 |

Notes: ll is log L (nwrem scale). max|d|/SE = largest coefficient difference to nwrem in SEs (nwrem SEs, and remstimate's own SEs).
* remstimate SEs are NOT the nwrem/relevent SEs: remstimate's reported Hessian differs from the observed information of the same likelihood (numerical Hessian at the MLE reproduces nwrem/relevent SEs); remstimate SEs are 0.66-1.00 of them. Independent of first=1/2. Cause not investigated.
* S3 e5000: remstimate stopped at its iteration limit (100) in 5/5 fits, converged=FALSE, ll 3.6e-6 below nwrem; no tolerance/iteration control is exposed for the MLE.
* relevent S3 e20000 timed out (7200 s) in the one-protocol run; relevent S3 e5000 2715 s.
* Peak memory = VmHWM of the process (MB); the e20000 cells hold a dyad x event statistics array (27 GB for S3).
Raw: raw/rv_fixed.csv (header repaired; lanes wrote it concurrently), raw/summary.csv; scripts: scripts/.

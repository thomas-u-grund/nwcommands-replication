# Part A: nwrem 1.7.3 vs relevent 1.2.1, where the time goes and the check of the large ratios

All timings: Linux box (i7-12700K), one pinned core (`taskset`, core 8 for Stata/nwrem shim runs, other P-cores for the R runs; never two timed jobs on the two threads of one core at the same time), 1 thread, R reference BLAS, Stata 19.5 MP with `set processors 1`. Data and cells of `~/nwtest/more` (raw/rem173.csv). Scripts are in `scripts/partA/` (paths from `$BENCH`, default `$HOME/nwtest/more`).

## A.1 Independent likelihood (`A1_brute.csv`, `scripts/partA/brute.py`)
Plain numpy, one loop over events. At event m the statistics are recomputed from the whole history 1..m-1 by bincount (degree shares = counts / (m-1), 1/(n-1) at the first event; FrPSndSnd/FrRecSnd = pair count / sender's (receiver's) count, 1/(n-1) when that count is 0; covariates CovSnd[j], CovRec[k], CovInt[j]+[k]). log L = sum_m [ theta.x(s_m,r_m) - log sum over all n(n-1) ordered pairs exp(theta.x) ]. No incremental updates, no factorisation of the sum. The statistic definitions are those of the nwrem help file / relevent help (conventions for "nothing yet"); the brute force reproduces nwrem and relevent to 1e-6, so they are the same.

| cell | brute ll at nwrem estimate | nwrem e(ll) | brute ll at relevent estimate | relevent ll in raw CSV (= -`value`) | CSV ll / 2 |
|---|---|---|---|---|---|
| S1_e200 | -1164.00668436 | -1164.00668436 | -1164.00668436 | -2328.01336872 | -1164.00668436 |
| S1_e1000 | -6553.15978691 | -6553.15978691 | -6553.15978692 | -13106.31957383 | -6553.15978692 |
| S3_e200 | -1126.82706448 | -1126.82706448 | -1126.82706456 | -2253.65412912 | -1126.82706456 |
| S5_e1000 | -6550.43121854 | -6550.43121867 | -6550.43121864 | -13100.86243727 | -6550.43121864 |
| S5_e5000 | -37405.45916569 | -37405.45916498 | -37405.45916571 | -74810.91833142 | -37405.45916571 |
| S5_e5000_n100 | -44802.26672613 | -44802.26672610 | -44802.26672614 | -89604.53345228 | -44802.26672614 |

Relation: relevent's optimisation objective (`rem.dyad.n2llik`, returned as `$value`) is on the deviance scale, -2 log L (positive, e.g. +2328.01 in S1_e200). The `ll` column of our raw CSV is `-value` = +2 log L, so it is exactly twice nwrem's e(ll) (= log L); factor 2, no offset (differences about 1e-9 relative). The hessian TRUE and FALSE fits are at the same maximum. Both programs reach the same likelihood; the estimates differ only by the optimiser tolerance (relative 1e-5 in the worst coefficient).

## A.2 What the timers include
* relevent (benchmark timer: `system.time(rem.dyad(...))`, `scripts/rem_one.R`): everything inside `rem.dyad`: the null deviance, `accum.interact`, `acl.deg` (in and out) = the statistics built from the edge list, `optim(method="BFGS")` with **no gradient supplied** (numerical gradient: 2p extra objective calls each), and with `hessian=TRUE` the finite-difference Hessian of `optim`, then `qr.solve` for cov. (The `compute.time` field of the fit starts after the null deviance; it differs by milliseconds.) The statistics themselves (the history-dependent degrees) are computed inside the C objective at every call, over the whole history.
* nwrem (`scripts/rem_nw.do`): the whole `nwrem` command with the data already loaded: option parsing, covariate checks, Mata `RemFitX` (copy of the events and covariates into a frame, the Newton iteration (`rem_newton`), every plugin evaluation returning log likelihood, analytic gradient and analytic Hessian), inversion of the Hessian for V, return values. Statistics are computed inside the plugin at every evaluation (incrementally per event), likelihood/gradient/Hessian in one call. e(V) is always computed; the like-for-like comparison is relevent with hessian=TRUE.

## A.3 Number of evaluations
nwrem plugin calls inside the timer (LD_PRELOAD shim, `B_shim_rem.csv`, median of 3 seeds; code 20 = evaluation with ll+gradient+Hessian, code 30 = collinearity check at theta=0, code 99 = protocol check): 4 to 6 evaluations per fit (S1_e200 5, S1_e1000 4, S1_e5000 4, S1_e20000 6, S3_e1000 5, S5_e1000 4, S5_e5000 4, S5_e5000_n100 4, S5_e20000 6) + 1 + 1 other calls. Newton with exact Hessian needs about 3 to 5 steps. (I did not use gdb; the shim logs every call of the plugin entry point.)

relevent (my wrapper around `rem.dyad.n2llik`, `A3_relevent_counts.txt`, one fit each, hessian TRUE / FALSE): objective calls S1_e200 65/49, S1_e1000 47/31, S3_e200 282/138, S5_e1000 222/122, S5_e5000 243/143, S5_e5000_n100 230/130, S1_e5000 50 (T), S3_e1000 261 (T), S1_e20000 85 (T). optim counts (fn/gr): S5_e5000_n100 40/9. Objective calls = fn + gr x 2p (numerical gradient) + (hessian TRUE) 4p^2 calls for the numerical Hessian: S5_e5000_n100: 40 + 9x10 + 100 = 230.

Profile (Rprof, 10 ms, function level, `A3_relevent_profile.csv`; hessian TRUE, one fit, core 4):
| cell | total s | statistics (accum.interact, acl.deg) | objective C code: fn calls of BFGS | numerical gradient | optimHess | optim overhead + other R |
|---|---|---|---|---|---|---|
| S1_e5000 | 17.0 | 13.6 % | 17.2 % | 41.3 % | 27.6 % | 0.2 % |
| S3_e1000 | 112.5 | 0.1 % | 8.0 % | 36.7 % | 55.1 % | 0.0 % |
| S5_e5000 | 84.6 | 2.7 % | 17.2 % | 40.0 % | 40.0 % | 0.0 % |
| S1_e20000 | 426.7 | 7.4 % | 31.6 % | 43.6 % | 17.4 % | 0.0 % |
Meaning: more than 86 % of relevent's time is the C objective (the split between fn / gradient / Hessian is by the number of calls times the mean time of a call, because Rprof cannot see which optim stage called it; 'optimHess' = calls beyond fn + gradient calls). The statistics build (`accum.interact`, `acl.deg`) matters only in the cheap cells. R-level overhead of optim is below 1 %. S1_e20000 took 427 s here (core 4) and 399 s in the benchmark (median of 3; the run was done once as asked).

## A.4 Cost of one evaluation (`A4_scaling.csv`, `A4_relevent_evalcost.csv`)
| set, cell | relevent one objective call | per event x ordered pair | nwrem one evaluation (ll+g+H) | per event x actor | ratio |
|---|---|---|---|---|---|
| S1 e200 (n20) | 2 ms | 26 ns | 0.06 ms | 15 ns | 33 |
| S1 e1000 (n30) | 21 ms | 24 ns | 0.41 ms | 13.5 ns | 52 |
| S1 e5000 (n50) | 0.287 s | 23 ns | 3.27 ms | 13 ns | 88 |
| S1 e5000 (n100) | 1.14 s | 23 ns | 6.7 ms | 13 ns | 169 |
| S1 e20000 (n100) | 4.56 s | 23 ns | 28 ms | 14 ns | 162 |
| S5 e1000 | 26 ms | 30 ns | 0.69 ms | 23 ns | 38 |
| S5 e5000 (n50) | 0.333 s | 27 ns | 5.6 ms | 22.5 ns | 59 |
| S5 e5000 (n100) | 1.30 s | 26 ns | 11.9 ms | 24 ns | 109 |
| S5 e20000 (n100) | 5.2 s | 26 ns | 48 ms | 24 ns | 108 |
relevent: constant 23 to 30 ns per event x ordered pair, i.e. O(events x actors^2) per call, as the C loop over the full risk set implies. nwrem: constant 13 ns (S1) or 23 ns (S5) per event x actor, i.e. O(events x actors) per call, while returning also gradient and Hessian. nwrem timings are from the shim (time inside the plugin call).

Source (nwrem 1.7.3, `native/rem_sim.c`): header comment lines 62-69: every statistic is U[j]+W[k]+sparse S(j,k); the normaliser Z = (sum_j e^a_j)(sum_k e^b_k) minus the diagonal, plus a correction over the sparse dyads only, O(n + number of dyads in contact) per event instead of O(n^2). The code: degree shares are recomputed from running counts per event over n actors (lines 536-543); the sums that leave out the diagonal are prefix/suffix sums (`excl_sum`, line 420; used in `run()` lines 618-619); the separable first and second moments for gradient and Hessian are sums over n (lines 620-640); the sparse correction loops over dyads in contact only (from line 649); counts and lists are updated incrementally after each event by `state_update` (line 306, called at line 840). The fast evaluator gives up and the dense O(n^2) evaluator takes over when exp() overflows, the normaliser underflows or the correction cancels more than six digits (lines 67-69, 604, 722). Covariate (CovSnd/CovRec/CovInt) and degree effects are separable (O(n)); frpsndsnd/frrecsnd/recency/triadic effects have sparse dyadic parts (cost grows with the dyads in contact: S3_e1000 6.8 ms per evaluation vs S1_e1000 0.4 ms).

## What explains 4,090 (S5_e5000_n100; relevent hessT 302.7 s, nwrem 0.074 s)
relevent 307 s in the profiling run = 230 objective calls x 1.319 s = 303.3 s (98.7 %); nwrem 74 ms = 4 plugin evaluations x 11.9 ms = 47.6 ms (64 %) + about 27 ms in Stata/Mata around them. So the ratio = 57 times fewer evaluations x 110 times cheaper evaluation / 1.5 (nwrem's fixed overhead) ~ 4,000. Both fits reach the same likelihood (A.1). The two causes are algorithmic: (1) analytic gradient and Hessian vs optim's finite differences (about 4p^2 + 2p extra calls); (2) O(n) vs O(n^2) per event. Not a defect of relevent's code per se: relevent's cost per objective call equals what a brute-force numpy loop costs (A.1: 0.2 s per evaluation for S5_e5000 numpy, 0.33 s relevent).

## What I could not measure
* The statistics-building share inside the C objective (it is part of every call; no separate timer exists).
* A gdb breakpoint count was not used; the shim counts plugin entries instead (same quantity).
* The split of relevent's time into fn / numerical gradient / optimHess is derived from call counts, not from a profile of the callers.
* Profiling is one fit per cell (S1_e20000 once, as asked); the shim split of nwrem is the median of 3 seeds.

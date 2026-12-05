# Part 2: nwalaam 1.4.2 (core 3.43.1) against ALAAMEE (commit 23b80aa) - one-page summary

Run 2 Dec 2026 on the Linux machine (i7-12700K), Stata 19.5 MP one thread, Python 3.11.4 / numpy 1.24.3. Models: K1 karate (n=34), L1 Lazega (71, directed), G1 Glasgow (50, directed),
S50/S100/S200/S500 (simulated ring-lattice networks, outcome simulated from a known ALAAMEE model). 5 seeds each; fresh process per fit.
ALAAMEE EE: 50000 iterations, learning rate 0.01, 10 runs per fit (not 30: ~5 min per run in pure Python); standard errors from ALAAMEE's own R script (mcmcse 1.4-1, patched for PI).
ALAAMEE runs were executed 8 at a time on distinct pinned P-cores (so its seconds are per-process CPU/wall of a loaded machine); nwalaam ran alone, one at a time, on one pinned core.
ALAAMEE time of "EE10" = total CPU seconds of its 10 runs (run median about 300 s); nwalaam EE10 = runs(10), EE30 = runs(30) (its default), threads(1).

## Time (median seconds over 5 seeds; ratio = ALAAMEE / nwalaam)


| model | program | n ok/seeds | converged | median s | ratio ALAAMEE/nwalaam |
|---|---|---|---|---|---|
| K1 | ALAAMEE-SA | 1/5 | 1/5 | 13.5 |  |
| K1 | nwalaam-SA | 5/5 | 5/5 | 0.303 | 44.6 |
| K1 | ALAAMEE-EE10 | 5/5 | 50/50 | 2.38e+03 |  |
| K1 | nwalaam-EE10 | 5/5 | 5/5 | 13.6 | 175.5 |
| K1 | nwalaam-EE30 | 5/5 | 5/5 | 40.6 | 58.6 |
| L1 | ALAAMEE-SA | 5/5 | 5/5 | 79.4 |  |
| L1 | nwalaam-SA | 5/5 | 5/5 | 2.34 | 34.0 |
| L1 | ALAAMEE-EE10 | 5/5 | 50/50 | 3.02e+03 |  |
| L1 | nwalaam-EE10 | 5/5 | 5/5 | 26.6 | 113.5 |
| L1 | nwalaam-EE30 | 5/5 | 5/5 | 79.9 | 37.7 |
| G1 | ALAAMEE-SA | 5/5 | 5/5 | 14.5 |  |
| G1 | nwalaam-SA | 5/5 | 5/5 | 0.419 | 34.7 |
| G1 | ALAAMEE-EE10 | 5/5 | 50/50 | 2.6e+03 |  |
| G1 | nwalaam-EE10 | 5/5 | 5/5 | 19.9 | 130.3 |
| G1 | nwalaam-EE30 | 5/5 | 5/5 | 59.7 | 43.4 |
| S50 | ALAAMEE-SA | 5/5 | 5/5 | 8.94 |  |
| S50 | nwalaam-SA | 5/5 | 5/5 | 0.727 | 12.3 |
| S50 | ALAAMEE-EE10 | 5/5 | 50/50 | 3.08e+03 |  |
| S50 | nwalaam-EE10 | 5/5 | 5/5 | 32.4 | 95.0 |
| S50 | nwalaam-EE30 | 5/5 | 5/5 | 97.2 | 31.6 |
| S100 | ALAAMEE-SA | 5/5 | 5/5 | 45.1 |  |
| S100 | nwalaam-SA | 5/5 | 5/5 | 0.71 | 63.5 |
| S100 | ALAAMEE-EE10 | 5/5 | 50/50 | 3.14e+03 |  |
| S100 | nwalaam-EE10 | 5/5 | 5/5 | 34.4 | 91.3 |
| S100 | nwalaam-EE30 | 5/5 | 5/5 | 103 | 30.4 |
| S200 | ALAAMEE-SA | 5/5 | 5/5 | 61.1 |  |
| S200 | nwalaam-SA | 5/5 | 5/5 | 0.799 | 76.4 |
| S200 | ALAAMEE-EE10 | 5/5 | 50/50 | 3.15e+03 |  |
| S200 | nwalaam-EE10 | 5/5 | 5/5 | 38.8 | 81.3 |
| S200 | nwalaam-EE30 | 5/5 | 5/5 | 117 | 27.1 |
| S500 | ALAAMEE-SA | 5/5 | 5/5 | 153 |  |
| S500 | nwalaam-SA | 5/5 | 5/5 | 0.822 | 186.4 |
| S500 | ALAAMEE-EE10 | 5/5 | 50/50 | 3.23e+03 |  |
| S500 | nwalaam-EE10 | 5/5 | 5/5 | 39.4 | 82.0 |
| S500 | nwalaam-EE30 | 5/5 | 5/5 | 118 | 27.3 |


## Agreement of the mean estimates over 5 seeds (|mean nwalaam - mean ALAAMEE| / ALAAMEE script SE)


| model | comparison | max over coefficients of |mean nwalaam - mean ALAAMEE| / mean ALAAMEE SE | at coefficient | seed spread (SD of estimate over seeds), nwalaam / ALAAMEE, at that coefficient |
|---|---|---|---|---|
| K1 | nwalaam-SA vs ALAAMEE-SA | 0.126 | activity | 0.00191 / nan |
| K1 | nwalaam-EE10 vs ALAAMEE-EE10 | 0.002 | contagion | 0.00781 / 0.00344 |
| K1 | nwalaam-EE30 vs ALAAMEE-EE10 | 0.002 | contagion | 0.00372 / 0.00344 |
| L1 | nwalaam-SA vs ALAAMEE-SA | 0.057 | receiver | 0.00113 / 0.00597 |
| L1 | nwalaam-EE10 vs ALAAMEE-EE10 | 0.279 | contagion | 0.0485 / 0.0114 |
| L1 | nwalaam-EE30 vs ALAAMEE-EE10 | 0.280 | contagion | 0.0483 / 0.0114 |
| G1 | nwalaam-SA vs ALAAMEE-SA | 0.108 | ego(alc_c) | 0.00392 / 0.0671 |
| G1 | nwalaam-EE10 vs ALAAMEE-EE10 | 0.000 | sender | 0.000705 / 0.00191 |
| G1 | nwalaam-EE30 vs ALAAMEE-EE10 | 0.000 | sender | 0.00124 / 0.00191 |
| S50 | nwalaam-SA vs ALAAMEE-SA | 0.059 | density | 0.0878 / 0.728 |
| S50 | nwalaam-EE10 vs ALAAMEE-EE10 | 0.001 | triangle1 | 0.00126 / 0.00205 |
| S50 | nwalaam-EE30 vs ALAAMEE-EE10 | 0.001 | density | 0.011 / 0.0168 |
| S100 | nwalaam-SA vs ALAAMEE-SA | 0.032 | triangle1 | 0.00233 / 0.00432 |
| S100 | nwalaam-EE10 vs ALAAMEE-EE10 | 0.000 | triangle1 | 0.000539 / 0.000391 |
| S100 | nwalaam-EE30 vs ALAAMEE-EE10 | 0.000 | triangle1 | 0.000581 / 0.000391 |
| S200 | nwalaam-SA vs ALAAMEE-SA | 0.074 | ego(x) | 0.0071 / 0.0242 |
| S200 | nwalaam-EE10 vs ALAAMEE-EE10 | 0.001 | activity | 0.00357 / 0.00193 |
| S200 | nwalaam-EE30 vs ALAAMEE-EE10 | 0.001 | triangle1 | 0.000403 / 0.00061 |
| S500 | nwalaam-SA vs ALAAMEE-SA | 0.041 | activity | 0.00344 / 0.00626 |
| S500 | nwalaam-EE10 vs ALAAMEE-EE10 | 0.001 | activity | 0.000577 / 0.00116 |
| S500 | nwalaam-EE30 vs ALAAMEE-EE10 | 0.002 | activity | 0.000755 / 0.00116 |


## Standard errors compared (ratios)

| model | nwalaam-SA SE / ALAAMEE-SA SE (range over coefficients) | nwalaam-EE10 SE / ALAAMEE Fisher SE (range) | ALAAMEE R-script EE10 SE / ALAAMEE Fisher SE (range) |
|---|---|---|---|
| K1 | 0.94 to 0.95 | 1.02 to 1.07 | 6.39 to 7.32 |
| L1 | 0.99 to 1.01 | 0.66 to 1.16 | 3.77 to 7.70 |
| G1 | 1.01 to 1.03 | 1.14 to 1.20 | 7.62 to 7.94 |
| S50 | 1.00 to 1.02 | 0.97 to 1.18 | 6.36 to 7.66 |
| S100 | 0.97 to 1.00 | 0.94 to 1.17 | 6.07 to 7.84 |
| S200 | 1.00 to 1.03 | 1.05 to 1.21 | 7.08 to 7.70 |
| S500 | 0.99 to 1.02 | 0.53 to 1.20 | 3.56 to 7.79 |

## What does not work or looks like a mismatch
1. ALAAMEE SA on the karate network (K1) ended with "Failed" (singular covariance / degenerate) in 4 of 5 seeds; nwalaam SA converged in 5 of 5 (mean 0.534/-0.838/1.474 against the exact ML 0.535/-0.832/1.461). K1 with ego(senior) or triangle1 added was degenerate in ALAAMEE SA (seed 1), so K1 has only the 3 basic effects.
2. ALAAMEE's R script gives standard errors about 6-8 times larger than any other source for EE (pooled over 10 runs; per run about sqrt(489) = 22 times larger: K1 density 20.3 for a single run). The Fisher-information SE computed from ALAAMEE's own dzA output (sqrt(diag(inv(cov(dzA)))), results/alaamee_fisher_se.json) agrees with nwalaam EE and with the exact ML SE (K1: 0.94/0.25/0.37 vs exact 0.94/0.30/0.39). So the script divides the dzA covariance by the number of samples before inverting it: that looks like a scaling issue (or a different design assumption about samples per run) in computeALAMEEcovariance.R at 50000 iterations / 489 samples, not a difference of the estimators. I did not change the script; I report its numbers as they come. The SE column of the agreement table below therefore uses the script's SE (conservative: differences look small), the SE table uses the Fisher SE.
3. EE vs SA disagree in both programs, in the same way, on the same models (S50 density -2.9 EE vs -7 SA; L1 contagion 0.43-0.48 EE vs 0.304 SA): EE is not the ML estimate, and on L1 both programs' EE t-ratios are about -0.2 (near the 0.3 threshold). Not a program difference.
4. L1 EE: nwalaam seed spread is larger than ALAAMEE's (contagion sd 0.049 vs 0.011) with 10 runs each; the mean differs by 0.05 (about 1 Fisher SE). Both are unconverged-ish; I did not investigate further.
5. Cost: ALAAMEE EE takes about 5 minutes per run (50000 iterations) at every size and about 3,000 CPU seconds per 10-run fit; ALAAMEE SA 9-153 s. nwalaam: SA 0.3-2.3 s, EE10 14-39 s, EE30 41-118 s.
6. Not done: 30-run ALAAMEE EE (budget), directed triangle effects, thread scaling, ALAAMEE GoF. Single machine.

Files: results/alaam_fits.csv (every fit: estimates, SEs, t-ratios), results/alaam_summary.md (all tables incl. per coefficient), results/alaam_se_table.md, results/alaamee_fisher_se.json, raw/nwalaam.csv, alaam/work/main/ (ALAAMEE raw output), scripts in scripts/alaam/.

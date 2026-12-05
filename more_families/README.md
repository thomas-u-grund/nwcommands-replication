# Further families (nwrem, nwalaam): Linux results: nwrem 1.7.3 vs relevent, nwalaam 1.4.2 vs ALAAMEE (2 December 2026)

Files for the JSS paper from the Linux machine (the same box as the other Linux benchmarks). Results of one run each; nothing here was edited by hand.

## Versions
| Component | Version |
|---|---|
| nwrem | v1.7.3 (commit b78138e) |
| nwalaam | v1.4.2 (commit c4faec3) |
| nwcommands (core) | v3.43.1 (commit a82bf11) |
| ALAAMEE (github.com/stivalaa/ALAAMEE) | commit 23b80aa (20 Jul 2025); it has no version string |
| relevent | 1.2.1 |
| R | 4.6.0, reference BLAS/LAPACK (libblas.so.3.10.0) |
| Stata | StataNow 19.5 MP |
| Python / numpy | 3.11.4 / 1.24.3 |
| R packages for ALAAMEE's covariance script | optparse 1.9.1, mcmcse 1.4-1 (built from the CRAN archive with one added line `#define PI 3.14159265358979323846` at the top of src/msvec.cpp because gcc 11 does not compile it; fftwtools needed by newer mcmcse is not installed), RcppArmadillo |

## Machine
12th Gen Intel Core i7-12700K, 12 cores / 20 threads, 125 GB RAM, Linux 6.5.0-21-generic.

## Part 1: nwrem vs relevent (`raw/rem173.csv`, 362 rows)
- 5 effect sets (S1 to S5) x 6 sizes (e200, e1000, e5000_n20, e5000, e5000_n100, e20000), relevent with hessian TRUE and FALSE, nwrem. Data: `data/rem/`.
- Protocol as the other benchmark families: fresh process per fit, untimed warm-up fit (e200, S1), programs alternating, up to 5 reps (3 if a first-round fit took more than 200 s, 1 if more than 400 s or a timeout), 600 s kill, and relevent skipped on larger cells after a timeout or a fit above 300 s on a smaller cell of the same effect set. Seed = repetition number (nwrem).
- `rem_nw.do`: `version 17` of the earlier version changed to `version 19` (10 cells of e200/e1000 give identical results with both).
- Pinning: every fit pinned to CPU 8 (`taskset -c 8`, single-thread BLAS variables set). The `hdr.do` used here (`scripts/hdr.do`) does not contain the lines `local bp : env BENCH_PROCS` / `set processors` that the replication repo's `scripts/benchmark/hdr.do` has, so the nwrem fits did **not** run `set processors 1`; they were pinned to one CPU.
- Peak memory was not recorded. The relevent log-likelihood column is not on nwrem's scale (a factor of about 2) and is not compared.
- Results: `results/rem173_summary.csv`, `rem173_table.md` (median seconds, ratios, largest difference of the mean estimates in relevent-SE units), `rem173_vs_stored.txt` (rep-1 rows against earlier nwrem versions: identical to 1.3.0 and 1.4.0, differing by up to 8.8e-3 relative from 1.0.10 and 1.2.0).
- Scripts: `scripts/plan_rem173.py` (driver, uses scripts/benchmark/benchlib.py of the replication repo, with BENCH_CPUS=8), `rem_nw.do`, `rem_one.R`, `hdr.do`, `agg_rem173.py`.

## Part 2: nwalaam vs ALAAMEE (`raw/nwalaam.csv`, 105 fits; `results/alaam_fits.csv`, all fits)
- 7 models x 5 seeds: K1 karate (34 nodes, faction; density, activity, contagion; exact ML known), L1 Lazega friendship (71, directed, corporate practice; density, contagion, sender, receiver, ego(age_c)), G1 Glasgow wave 1 (50, directed, smoker1 = smoke1 > 1; density, contagion, sender, receiver, ego(alc_c)), S50/S100/S200/S500 (simulated ring lattices, k = 6, rewiring 0.1, outcome simulated with ALAAMEE's sampler at theta = (-2.5, 0.10, 0.50, 0.05, 0.50); density, activity, contagion, triangle1, ego(x)). Seeds of the simulation: 20261202 + n. Data: `data_alaam/` (edges.csv and nodes.csv, plus the ALAAMEE-format files net.net, outcome.txt, binattr.txt, contattr.txt).
- nwalaam: one fresh Stata process per fit, `set processors 1`, pinned to CPU 8, alone on the machine; SA (default): `nwalaam y net, effects(...) seed(s)`; EE: `method(ee) seed(s) threads(1) runs(10)` and `runs(30)` (default 50000 iterations, thinning 100, burn-in 1000, learning rate 0.01); seeds 1 to 5; untimed warm-up (karate SA). Version string in the raw file: nwalaam 1.4.2.
- ALAAMEE: EE run per process, `estimateALAAMEE.run_on_network_attr(..., EEiterations=50000, run=r)` (default learning rate 0.01), 10 runs per fit, Python seed 1000*seed + r; SA: `estimateALAAMSA.run_on_network_attr(...)` (ALAAMEE's own loop of up to 20 SA runs until all |t| < 0.1), GoF skipped, Python seed = seed. EE standard errors by `R/computeALAMEEcovariance.R theta_values_net dzA_values_net` of the ALAAMEE repo, all 10 runs, which skips iterations up to 1000 and flags convergence at |t| <= 0.3. ALAAMEE jobs ran 8 at a time, each pinned to its own P-core (cores 0,2,...,14); the R step on CPU 16.
- The 30-run EE of ALAAMEE was not run (about 5 minutes per run).
- Results: `results/SUMMARY_part2.md` (one page, with the points that do not work), `alaam_summary.md` (all tables), `alaam_se_table.md`, `alaamee_fisher_se.json` (Fisher-information SE from ALAAMEE's own dzA output, diagnostic), `alaamee_md5.txt` (md5 of every file of the original ALAAMEE work folder).
- `alaamee_work/<model>_<sa|ee>_s<seed>/`: fit_*.out (per-process result files), cov.txt and cov.err (R script output) for the EE folders, and stdout_sa_0.log (ALAAMEE console output, including the "Failed" messages) for every SA fit. `alaamee_traces/<model>_ee_traces.tgz`: the theta_values_net_<run>.txt and dzA_values_net_<run>.txt files of all runs of all seeds of a model (what the R covariance step reads); extract into the matching `<model>_ee_s<seed>/` folders (the tar paths already have that layout) and run the R script there.
- Scripts in `scripts/alaam/`: `export_data.do`, `make_sims.py`, `common.py`, `alaamee_fit.py`, `run_alaamee_all.py`, `alaam_nw.do`, `run_nwalaam_all.py`, `agg_alaam.py`, `fisher_se.py`, `se_table.py`, `probe.sh` (a timing probe, not used for results). `common.py` still lists the karate variants K2, K3, K4 used only to test a degenerate specification.

## Reproduce
The scripts are those that were run; the home folder of the Linux account is written `/home/USER` here (replace it by your own, or set `HOME` accordingly).

1. Put the tags above in `trees/nwcommands`, `trees/nwrem`, `trees/nwalaam` under a folder `~/nwtest/more` (the paths in the scripts are absolute) and clone ALAAMEE to `~/nwtest/more/alaam/ALAAMEE`.
2. Part 1: `export BENCH=$HOME/nwtest/more BENCH_CPUS=8` and `R_LIBS_USER` for relevent, then `python3 scripts/plan_rem173.py`, then `python3 scripts/agg_rem173.py`.
3. Part 2: `stata-mp -b do scripts/alaam/export_data.do`, `python3 scripts/alaam/make_sims.py`, `python3 scripts/alaam/run_alaamee_all.py K1,L1,G1,S50,S100,S200,S500 1,2,3,4,5 10 0,2,4,6,8,10,12,14`, `python3 scripts/alaam/run_nwalaam_all.py K1,L1,G1,S50,S100,S200,S500 1,2,3,4,5 8`, `python3 scripts/alaam/agg_alaam.py`, `fisher_se.py`, `se_table.py`.

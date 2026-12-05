# Part B: ALAAMEE vs nwalaam, where the time goes

Same box and rules as Part A (pinned P-cores, Stata `set processors 1`, nwalaam `threads(1)`). Scripts: `scripts/partA/` (paths from `$BENCH`, default `$HOME/nwtest/more`). Models K1 (karate), L1 (Lazega), S200, S500 (simulated WS networks), as in `scripts/alaam/common.py`.

## Key fact for all per-iteration numbers
In BOTH programs one EE "iteration" is one call of the sampler with 1000 proposals (ALAAMEE: `sampler_m = 1000` in `equilibriumExpectationBorisenko.py:46`; nwalaam: `proposals(1000)` default, `nwalaam.ado:35`). One EE run = 50,000 iterations = 5 x 10^7 proposals in both. ALAAMEE additionally runs Algorithm S (100 iterations) first; its theta file has 601 rows (t = -100 ... 49900, one row per 100 iterations), checked for all 350 EE runs: all have `eeiter = 50000`, last t = 49900. nwalaam: `e(iterations)` = 50000, `e(proposals)` = 1000, `e(runs_used)` = 10 in all shim fits (`B_shim_alaam.csv`). So the two programs do the same amount of EE work; ALAAMEE 4.8 to 6.4 ms per iteration is 4.8 to 6.4 microseconds per proposal, nwalaam 27 to 79 us per iteration is 27 to 79 ns per proposal.

## B.3 Time per EE iteration (`B3_per_iteration.csv`; ALAAMEE: 50 EE runs per model; nwalaam: 5 fits of 10 runs)
| model | ALAAMEE ms/iter (median, min-max) | nwalaam us/iter (median) | ratio |
|---|---|---|---|
| K1 | 4.75 (4.21-4.91) | 27.1 | 175 |
| G1 | 5.18 | 39.8 | 130 |
| L1 | 6.02 | 53.1 | 113 |
| S50 | 6.15 | 64.8 | 95 |
| S100 | 6.27 | 68.7 | 91 |
| S200 | 6.29 | 77.6 | 81 |
| S500 | 6.44 (5.94-6.71) | 78.8 | 82 |
ALAAMEE time per iteration is nearly flat in the model size (about 4.8 to 6.4 ms, the cost is per proposal and per effect, not per node); nwalaam grows from 27 to 79 us with the number of effects (3 -> 6) and the degree of the nodes.

## B.2 nwalaam: iterations, proposals and the shim split (`B_shim_alaam.csv`, `B_shim_alaam_summary.csv`)
Method as Table 17: `shim_arg.so` (the repository's `shim.c` plus argv[0] logging) wraps every plugin entry; `probe.plugin` marks begin/end of the `nwalaam` command; split = before the first plugin call / inside plugin calls / between calls / after the last call; median of 3 seeds, one pinned core (8).
| model, method | total s | before first | inside plugin | between | after last | plugin calls (3 seeds) |
|---|---|---|---|---|---|---|
| K1 SA | 0.302 | 1.1 % | 94.2 % | 1.9 % | 2.7 % | 5, 5, 11 (1, 1, 7 SA repetitions) |
| K1 EE10 | 13.82 | 0.0 % | 99.9 % | 0.0 % | 0.0 % | 5 |
| L1 SA | 2.27 | 0.3 % | 99.2 % | 0.2 % | 0.4 % | 7, 6, 8 (3, 2, 4 repetitions) |
| L1 EE10 | 26.4 | 0.0 % | 99.9 % | 0.0 % | 0.0 % | 5 |
| S200 SA | 0.82 | 0.5 % | 98.1 % | 0.5 % | 1.0 % | 5, 5, 5 (1 repetition each) |
| S200 EE10 | 39.5 | 0.0 % | 100.0 % | 0.0 % | 0.0 % | 5 |
| S500 SA | 0.84 | 0.6 % | 97.3 % | 1.2 % | 0.9 % | 5, 5, 5 (1 each) |
| S500 EE10 | 40.4 | 0.0 % | 99.9 % | 0.0 % | 0.0 % | 5 |
The wrapped calls are codes 10, 11, 12 (set-up and observed statistics), 21 (one per SA repetition) or 22 (one for all EE runs), and 99 (protocol check).
Work per fit (nwalaam reports it): SA: `e(repetitions)` (1 to 7 here) repetitions, each = phase 1 (saiter = 500 iterations) + phase 2 (4 subphases of 500, 1000, 2000, 4000 iterations = 7500) + phase 3 (4 x saiter = 2000 iterations) = 10,000 iterations of 1000 proposals = 10^7 proposals per repetition (`unw_alaam.do:652-700`, `alaam_sim.c` code 21), at most 20 repetitions and 3 start stages. EE (10 runs): 10 runs x 50,000 iterations x 1000 proposals = 5 x 10^8 proposals, ONE plugin call (code 22), EE acceptance rate .23 (K1), .21 (L1), .57 (S200), .62 (S500). nwrem shim (Part A): `../resultsA/B_shim_rem.csv`.

## B.1 ALAAMEE
SA counts from the stdout logs of all 5 seeds x 7 models (`B_alaamee_sa_counts.csv`): one SA "run" is one pass of ALAAMEE's Robbins-Monro (phase 1: 16 steps of 10N proposals for K1 (iters per step = 10 N), phase 2: five subphases, phase 3: 1000 steps of 10 N proposals after a burn-in of 1000 N); the loop repeats up to 20 times until all |t| < 0.1. Runs (loops) per fit: G1 2,2,3,2,2; K1 3,4,18,4,5 (only seed 1 converged); L1 1,9,1,6,7; S50 1,1,1,3,1; S100 3,2,3,3,3; S200 2,2,1,2,1; S500 2,1,1,2,2. Steps (sampler calls) and proposals per fit are in the CSV: e.g. K1 seed 1: 3 runs, 8,031 steps, 2.8 x 10^6 proposals; L1 seed 2: 9 runs, 23,741 steps, 1.75 x 10^7 proposals; S500 seed 1: 2 runs, 4,566 steps, 2.4 x 10^7 proposals. SA proposals per fit are 1.5e6 to 2.6e7, i.e. SA of ALAAMEE does far fewer proposals than EE (5e7 per run), at about 4.5 to 7 us per proposal.

Profiles (one EE run, 50,000 iterations, seed 1, GoF skipped). Two profilers:
* py-spy 100 Hz, no instrumentation (`B_alaamee_pyspy.csv`; samples of the leaf Python frame; time in numpy C code is attributed to the Python line/wrapper that called it): the shares below are the ones to trust.
* cProfile (`B_alaamee_cprofile.csv`): deterministic, doubles the run time (510 s vs 210 s for K1) and inflates the cost of small functions; shown for call counts.

py-spy shares of samples, EE run:
| model | change statistic functions | graph accessors | sampler loop (python) | random numbers | numpy (np.sum, np.zeros, np.exp, wrappers) | other | sampled seconds |
|---|---|---|---|---|---|---|---|
| K1 | 9 % | 3 % | 13 % | 18 % | 58 % | 0 % | 209 |
| L1 | 22 % | 3 % | 13 % | 15 % | 47 % | 0 % | 268 |
| S200 | 21 % | 4 % | 15 % | 14 % | 46 % | 0 % | 277 |
| S500 | 22 % | 4 % | 15 % | 14 % | 46 % | 0 % | 289 |
SA fits (py-spy): K1 seed 1 (3 runs) 8 / 3 / 13 / 15 / 60 %; L1 seed 1 21 / 3 / 14 / 13 / 49 %; S200 seed 1 21 / 3 / 14 / 13 / 50 %. I/O (writing the theta / dzA files every 100 iterations) is below 0.1 %, other ALAAMEE code (estimator) below 0.2 %.
Meaning: ALAAMEE spends about half of its time in numpy calls (`np.zeros(n)`, `np.sum(theta*sign*changestats)`, `np.exp`) made once per proposal on length-3 to 6 arrays: per-call Python/numpy overhead, not arithmetic; 14 to 18 % in `random.randint` / `random.uniform`; 9 to 22 % in the change-statistic functions themselves (larger with more effects and for `changeoOc`, the continuous covariate). Counts (cProfile): the sampler is called 50,100 times per EE run (50,000 + 100 of Algorithm S); the change-statistic functions are called once per effect per proposal: 3,006 per iteration for K1 (3 effects x 1000 proposals), 5,010 for L1 (5), 6,012 for S200 (6); 1.5 x 10^8 (K1) to 3 x 10^8 (S200) calls per run. SA of K1 seed 1: 8,034 sampler calls, 2.8 x 10^6 proposals.

## What I could not measure
* py-spy attributes C time inside numpy to the calling Python line; I did not use `--native`, so "numpy" is the share of samples in numpy wrappers and in sampler lines that call np.*, not a split between numpy's C code and its Python glue.
* cProfile shares are distorted by the instrumentation (the runs take twice as long); py-spy is the primary source for shares, cProfile for call counts.
* The profiles are single runs (seed 1) of one EE run per model; EE run times in the benchmark vary by 1 to 5 % between seeds (B3 table).
* nwalaam's inner split (sampler vs. statistic updates inside the C plugin) is not measured; the plugin is one call per phase (SA) or per fit (EE), so the shim shows only that 94 to 100 % of the time is inside the plugin.
* K1 SA: only seed 1 converged in ALAAMEE, as reported earlier; profile for that seed.

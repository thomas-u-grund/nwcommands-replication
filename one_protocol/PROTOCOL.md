# One protocol for all seven model families (started 3 December 2026)

## Releases (tags)
- nwcommands v3.43.2 (cf50020)
- nwergm v1.17.1 (decb68b)
- nwsaom v1.10.2 (f33260a)
- nwdynam v1.11.3 (84b7e32)
- nwlsm v1.0.8 (6e72668)
- nwsbm v1.1.2 (7011f36)
- nwrem v1.7.3 (b78138e)
- nwalaam v1.4.2 (c4faec3)

Reference programs, unchanged: ergm 4.12.0, RSiena 1.6.14 (the same build as before), goldfish 1.6.12, latentnet 2.12.0, sbm 1.0.0,
blockmodels 1.2.1, relevent 1.2.1, R 4.6.0 with reference BLAS/LAPACK; ALAAMEE commit 23b80aa (Python 3.11.4, numpy 1.24.3 or the
nearest available, recorded); the same data, models, effects and settings as in the earlier runs.

## Rules, the same for every program and family
1. Each fit in a fresh process, after an untimed warm-up fit in the same process; the timer covers the estimation call only, printing suppressed.
2. One thread, pinned to one logical processor of a physical performance core, sibling idle; `set processors 1` in Stata; BLAS/OpenMP threads 1.
3. At most three fits at once, on three different performance cores; nothing else running on the machine. The programs of a cell run in turn in the same lane.
4. Five repeats of every cell (also the ERGMs, which had seven), repeat r with seed r where the program takes a seed.
5. Limit of 7200 s per fit for every program (raised from 3600 s on 3 December 2026, during the run; fits already finished were not affected). After a timeout, that program is not repeated in that cell. No cell is skipped because of another cell.
6. One raw row per fit (columns as in benchlib.py), with load, number of other processes and start time; resumable; failed and timed-out fits kept as rows.

## Per family
- ERGM, SAOM, DyNAM (goldfish compiled and default engine, nwdynam), latent space, block models: the cells of the main studies, including their
  sensitivity runs that enter the summary table (prepared statistics reused; R with MKL for B3), run under the same rules.
- ALAAM: models K1, L1, G1, S50, S100, S200, S500. Methods: SA (both), EE with 10 runs (both; the 10 runs in sequence inside one fit on one core,
  time = estimation of the 10 runs; ALAAMEE's standard errors from its R script computed afterwards and timed separately), EE with 30 runs (nwalaam only, extra).
  ALAAMEE without goodness of fit, as before. Keep its trace files so that the Fisher standard errors can be computed.
- REM: the 30 cells; relevent with and without the Hessian; nwrem.

## Order
Smoke test (smallest cell of each family, every program), then the full timing runs. Short families first, ALAAMEE EE and large relevent cells last.
Afterwards, Linux only and with the same releases: the work counts, profiles, agreement and coverage runs behind Sections 2 and 5 of the paper.

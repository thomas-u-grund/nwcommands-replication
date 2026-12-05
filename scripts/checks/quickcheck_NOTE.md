## Quick check (setup check, not the benchmark)

`scripts/checks/quickcheck.sh` fits one small model in each of six families in both programs (ALAAMs are left out: their reference ALAAMEE has to be fetched separately) (ERGM on Lazega: `ergm` / `nwergm`; SAOM on the Glasgow waves 1 and 2: `RSiena` / `nwsaom`;
DyNAM on 200 events among 20 actors: `goldfish` engine `default_c` / `nwdynam`; latent space model on 50 actors: `latentnet` / `nwlsm`; SBM on 50 actors: `sbm` / `nwsbm`; relational events, 200 events among 20 actors: `remverse` and `relevent` / `nwrem`),
prints one table with the estimates of both programs, the largest difference in standard-error units (ergm 0.5, SAOM 0.5, DyNAM 0.01, relational events 0.1, for `remverse` in standard errors of `nwrem`; the latent space model intercept within 1.0 and the SBM
with the same number of blocks and ICL within 1) and the times, and ends with `QUICKCHECK PASS` or `QUICKCHECK FAIL` (exit status 0 or 1).
It needs checkouts of the seven packages at the release tags (nwcommands v3.43.2, nwergm v1.17.1, nwsaom v1.10.2, nwdynam v1.11.3, nwlsm v1.0.8, nwsbm v1.1.2, nwrem v1.7.3; one folder per package under `PKGS`), R with ergm, RSiena, goldfish, latentnet, sbm, relevent, remify, remstats and remstimate, and Stata MP; it runs about one minute and is not the benchmark: one repeat, one seed, loose tolerances; the times are those of a single fit call.
Usage: `PKGS=<folder with the seven checkouts> STATA=<stata-mp> [RLIB_EXTRA=<additional R library, e.g. with remverse>] [QC_CPU=<core>] scripts/checks/quickcheck.sh`. Data and scripts are read from this repository (`BENCH`, default: the repository root). The script prints the package versions it found (git tag or the version line of the .pkg file).

Short timing check (`timingcheck.sh`, same environment variables; needs only nwcommands, nwergm and ergm): benchmark cell E7 with the benchmark's runner
scripts, five timed fits per program; reference output in `results/timingcheck_output.txt`. Times and ratio depend on the computer.

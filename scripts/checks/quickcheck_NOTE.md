## Quick check (setup check, not the benchmark)

`scripts/checks/quickcheck.sh` fits one small model per family in both programs (ERGM on Lazega: `ergm` / `nwergm`; SAOM on the Glasgow waves 1 and 2: `RSiena` / `nwsaom`;
DyNAM on 200 events among 20 actors: `goldfish` engine `default_c` / `nwdynam`; latent space model on 50 actors: `latentnet` / `nwlsm`; SBM on 50 actors: `sbm` / `nwsbm`),
prints one table with the estimates of both programs, the largest difference in standard-error units (ergm 0.5, SAOM 0.5, DyNAM 0.01; the latent space model intercept within 1.0 and the SBM
with the same number of blocks and ICL within 1) and the times, and ends with `QUICKCHECK PASS` or `QUICKCHECK FAIL` (exit status 0 or 1).
It needs checkouts of the six packages at the release tags (nwcommands v3.39.0, nwergm v1.16.1, nwsaom v1.9.2, nwdynam v1.11.2, nwlsm v1.0.6, nwsbm v1.1.0; one folder per package under `PKGS`), R with ergm, RSiena, goldfish, latentnet and sbm, and Stata MP; it runs about one minute and is not the benchmark: one repeat, one seed, loose tolerances; the times are those of a single fit call.
Usage: `PKGS=<folder with the six checkouts> STATA=<stata-mp> [RLIB_EXTRA=<R library with latentnet>] [QC_CPU=<core>] scripts/checks/quickcheck.sh`. Data and scripts are read from this repository (`BENCH`, default: the repository root). The script prints the package versions it found (git tag or the version line of the .pkg file).

## Quick check (setup check, not the benchmark)

`scripts/checks/quickcheck.sh` fits one small model per family in both programs (ERGM on Lazega: `ergm` / `nwergm`; SAOM on the Glasgow waves 1 and 2: `RSiena` / `nwsaom`;
DyNAM on 200 events among 20 actors: `goldfish` engine `default_c` / `nwdynam`; latent space model on 50 actors: `latentnet` / `nwlsm`; SBM on 50 actors: `sbm` / `nwsbm`),
prints one table with the estimates of both programs, the largest difference in standard-error units (ergm 0.5, SAOM 0.5, DyNAM 0.01; the latent space model intercept within 1.0 and the SBM
with the same number of blocks and ICL within 1) and the times, and ends with `QUICKCHECK PASS` or `QUICKCHECK FAIL` (exit status 0 or 1).
It needs the pinned packages of `ENVIRONMENT.md` (the folders of `env/env7.sh`; there `nwergm` is 1.15.1, while the ERGM benchmarks of the paper ran on 1.16.0 with `env/env9.sh`), runs about one minute and is not the benchmark: one repeat, one seed, loose tolerances; the times are those of a single fit call.
Usage: `SCR=<folder with the package checkouts> scripts/checks/quickcheck.sh` (data and scripts are read from the archive; `STATA=<executable>` if Stata is not at `/usr/local/bin/stata-mp`; `QC_CPU=<core>` optionally pins it with `taskset`).

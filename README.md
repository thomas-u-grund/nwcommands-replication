# Replication materials: Network Models in Stata with nwcommands

Data, benchmark runs and the scripts that produced them, for the comparison of nwergm, nwsaom, nwdynam, nwlsm and nwsbm (Stata) with ergm, RSiena,
goldfish, latentnet, sbm and blockmodels (R), and for the study of where the computing time goes. Versions and commits: `ENVIRONMENT.md`.

## Three ways in

| What | Command | Time | Needs |
|---|---|---|---|
| Rebuild the tables, figures and the paper from the saved results | `./replicate.sh` | minutes | Python 3 with matplotlib and Pillow, LaTeX |
| Quick run: one small model per family in both programs (a setup check, not a benchmark) | `PKGS=<folder> STATA=<stata-mp> scripts/checks/quickcheck.sh` | about 1 minute | Stata MP, R and its packages, the six packages at their tags (`scripts/checks/quickcheck_NOTE.md`); written and tested on Linux |
| Rerun the benchmarks | see "Rerunning" | days | as above |

`replicate.sh` takes the numbers of most tables from the files below. Some numbers in the text, `fig_compiled_share` and one table (`cg_saom.tex`) were
entered by hand from files in `results/`; `REPLICATION_MAP.md` lists, table by table, the data, the script that produced them and the script that builds the table.

## Layout

| Path | Content |
|---|---|
| `paper/` | manuscript source and the scripts that write `tables/` and `figures/` |
| `data/` | input networks and event logs |
| `timings/paper/` | the timings of the main benchmarks, one row per fit (estimates, standard errors, convergence, versions) |
| `timings/runs/rerun_3390/` | the main runs as recorded; `timings/paper/` is built from them by `scripts/benchmark/merge_raw_paper.py` (which leaves out the SAOM specification X8, not part of the study). `control/`: concurrency check |
| `timings/second_machine/rerun_3390/` | the Windows machine: raw runs, environment file, kernel experiment, comparison |
| `results/` | work counts, profiles, agreement, partition and other checks; `gfcache_reps/`, `sbm_ari_raw/`, `sbm_cross_raw/`: raw files behind them |
| `coverage/` | which effects and options run in the Stata packages and in R (scripts and result lines) |
| `scripts/benchmark/` | benchmark driver (`benchlib.py`), study plans (`plan_*.py`), one-fit scripts for R and Stata, data generators |
| `scripts/profiling/` | counts of work, profiles, timing of the sampler kernels |
| `scripts/checks/` | quick run, `concurrency.py`, block-model agreement, worked examples; `coverage_diag/`: four SAOM effects examined in detail |
| `scripts/rerun_3390/` | the drivers of the Linux runs (`run_3390.sh` for the main studies, `chain*.sh` for the other experiments) |
| `scripts/windows/` | the drivers of the Windows runs (`WINDOWS_README.md`) |
| `env/` | environment settings: `templates/` to start from, `rerun_3390/` as used |

## Rerunning
Start from `env/templates/env_template.sh`. `scripts/rerun_3390/run_3390.sh` shows the order and the CPU assignment of the main studies. The drivers
contain folder names of the benchmark machine, which have to be adapted. Several plan scripts write new runs to `timings/runs/final/`, `first/` or
`ergm_final/`, which they create; `plan_ergm_eq.py` first needs the output of an ERGM plan in `timings/runs/first/ergm.csv`. **The full rerun has not
been repeated from this layout.** Helper libraries: `BUILD_NOTES.md`. Needed: Stata MP (licence not included), R and the packages in `ENVIRONMENT.md`,
Python 3, and for the counting runs valgrind and gdb.

## What cannot be reproduced from this repository
- Raw callgrind outputs and raw sample profiles (only parsed results are included); the MKL libraries; the optimised-BLAS copy of R on Windows was set up by hand.
- `results/saom_agreement/` (the column "max diff (SE)" of the SAOM table) is a saved summary that no script here rebuilds. It was computed on an earlier run of the
  same specifications; parameter names, estimates, standard errors, convergence and status of all 270 fits are identical in the runs included here.
- `results/cnt3_G.csv` and `cnt3_H.csv` (two models of the step-count table) were counted with nwergm 1.16.0 and not repeated with 1.16.1; the counts that
  were repeated for the other models are identical.
- The coverage files do not contain the comparison of observed statistics between nwsaom and RSiena.
- Times depend on the machine: the repository reproduces the protocol, not the seconds.

## Data
The ERGM networks `lazega_*` and `mesa*` and the SAOM networks in `data/saom/` come from data sets distributed with R packages (ergm, RSiena);
cite the original sources, and check their terms before redistributing. The other data are simulated by `scripts/benchmark/gen_*.R`.

## Licence and citation
Code: GPL-3. See `CITATION.cff`.

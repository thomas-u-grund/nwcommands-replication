# Replication materials: Fitting Statistical Network Models in Stata with nwcommands

Data, benchmark runs and the scripts that produced them, for the comparison of the Stata commands nwergm, nwsaom, nwlsm, nwsbm, nwalaam, nwdynam and
nwrem with ergm, RSiena, latentnet, sbm, blockmodels, ALAAMEE (Python), goldfish, remverse and relevent, and for the study of where the computing time
goes. Versions and commits: `ENVIRONMENT.md`. Sources of every table and figure: `REPLICATION_MAP.md`.

## Four ways in

| What | Command | Time | Needs |
|---|---|---|---|
| Rebuild all tables, figures, the paper and its online appendix from the saved results | `./replicate.sh` | minutes | Python 3 with matplotlib, numpy and Pillow; LaTeX |
| Quick check: one small model in six families in both programs (a setup check, not a benchmark) | `PKGS=<folder> STATA=<stata-mp> scripts/checks/quickcheck.sh` | about 1 minute | Stata MP, R and its packages, seven of the Stata packages at their tags (`scripts/checks/quickcheck_NOTE.md`) |
| Short timing check: benchmark cell E7 (ergm, nwergm), five timed fits each, as in the benchmark | `PKGS=<folder> STATA=<stata-mp> scripts/checks/timingcheck.sh` | about 4 minutes | Stata MP, R with ergm |
| Rerun the benchmarks | see "Rerunning" | days | as above, plus ALAAMEE and the remverse packages |

In the reference run of the short timing check on the Mac, the ratio of the median times was 4.1, against 3.4 on the benchmark machine.

## Layout

| Path | Content |
|---|---|
| `paper/` | sources of the manuscript and of its online appendix, and the scripts that write `tables/` and `figures/` |
| `data/` | input networks and event logs of the main benchmarks |
| `one_protocol/linux/` | the benchmark run as made: protocol with its log of deviations, environment, scripts, one raw row per fit (`timings/one/`; rows set aside in `timings/one_discarded/`), second-stage results, coverage logs, ALAAMEE traces |
| `timings/paper/` | the timings that the tables of the first six families read |
| `more_families/` | relational event models and ALAAMs: data, raw timings, ALAAMEE traces, profiles; `remverse/`: the remverse run |
| `results/` | work counts, profiles, checks of agreement, example output, reference output of the quick and timing checks |
| `coverage/` | inventories of the ergm terms and RSiena effects implemented and not, with the scripts and result lines of the checks of effects and options (reported in the online appendix) |
| `scripts/` | benchmark driver and one-fit scripts (`benchmark/`), counts and profiles (`profiling/`), checks (`checks/`) |
| `env/` | templates for the environment settings |

## Rerunning

The scripts as run are in `one_protocol/linux/scripts/`, with their order in `one_protocol/linux/PROTOCOL.md`, `scripts/run_queue.py` and `logs/jobs.txt`,
and the environment in `env/env.sh`. They contain folder names of the benchmark machine, which have to be adapted. **The full rerun has not been repeated
from the layout of this archive.** Helper libraries: `BUILD_NOTES.md`. For counts of work valgrind and gdb are needed. A Stata licence is not included.

## Checks made apart from the benchmarks

Untimed, on a Mac (Apple silicon, macOS 26.5) with the releases of `ENVIRONMENT.md`; usage in the header of each script, in `scripts/checks/`.

| Check | Script | Result file |
|---|---|---|
| Standard errors, ERGM and SAOM | `agreement/se_compare.py` | `results/se_compare.csv` |
| ERGM: networks simulated at the estimates of both programs | `agreement/ergm_sim.R` | `results/ergm_sim.csv` |
| SAOM: both convergence diagnostics (all 270 fits refitted; estimates identical to the benchmark runs) | `agreement/saom_tratios.py` | `results/saom_tratios.csv` |
| DyNAM: one score criterion for both programs, 30 cells | `agreement/dynam_score.py` | `results/dynam_score.csv` |
| Latent space: tie probabilities, four chains | `agreement/lsm_post_nw.do`, `lsm_post_R.R`, `lsm_post.py` | `results/lsm_post_oneproto.csv`, `results/agreement_lsm_pairs.csv` |
| Block models: tie probabilities; blocks on 192 further networks (the nwsbm fits ran on the benchmark machine) | `agreement/sbm_pi_nw.do`, `sbm_pi_R.R`, `sbm_vs_R.py` | `results/sbm_pi_oneproto/`, `results/sbm_vs_R.csv` |
| Relational events: standard errors computed independently of all programs | `agreement/rem_se_check.py` | `results/rem_se_check.txt` |
| Examples of the table of commands | `table1_examples.do` | (screen output; all run, Mac, StataNow 19.5) |
| Lazega example and goodness of fit | `example_ergm.do` | `results/example_gof_lazega.txt`, `example_gof_lazega_distance.csv` |
| Quick check, reference output | `quickcheck.sh` | `results/quickcheck_output.txt` |
| Short timing check, reference output | `timingcheck.sh` | `results/timingcheck_output.txt` |

## What cannot be reproduced from this archive
- Raw callgrind outputs and raw sample profiles (parsed results are included); the MKL libraries.
- Times depend on the machine: the archive reproduces the protocol, not the seconds.

## Data
The ERGM networks `lazega_*` and `mesa*` and the SAOM networks in `data/saom/` come from data sets distributed with R packages (ergm, RSiena);
cite the original sources, and check their terms before redistributing. The other benchmark data are simulated (`scripts/benchmark/gen_*.R`,
`more_families/scripts/`).

## Licence and citation
Code: GPL-3. See `CITATION.cff`.

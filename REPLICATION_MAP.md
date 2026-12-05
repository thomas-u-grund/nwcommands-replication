# Replication map

All paths are relative to the archive. `./replicate.sh` builds every table and figure below, `paper/main.pdf` and `paper/appendix.pdf` (online appendix). Timings: releases of `ENVIRONMENT.md`,
protocol in `one_protocol/linux/PROTOCOL.md`.

## Paper
In the order of the paper. Scripts are in `paper/` unless a folder is given.

| Item | File | Built by | Data |
|---|---|---|---|
| Tables of commands, of coverage and of the evidence of agreement | in `main.tex` | written by hand | `coverage/`, the files below |
| Overview table | `tables/summary_short4.tex` | `make_revised.py`, `make_rev4.py` | `timings/paper/`, `more_families/`, `results/saom_agreement/` |
| Figure: agreement | `figures/fig_agreement.pdf` | `make_figures_rev4.py` | `timings/paper/`, `more_families/`, `results/agreement_lsm_pairs.csv`, `results/sbm_pi_oneproto/` |
| Figure: fit times | `figures/fig_times.pdf` | `make_figures_rev4.py` | `timings/paper/`, `more_families/`, `one_protocol/linux/timings/one/` |
| ERGM steps and time per step | `tables/mc_steps.tex` | `make_tables.py` | `results/cnt3_*.csv`, `results/step_time3.csv` |
| SAOM work and cost | `tables/saom_work.tex` | `make_work_tables.py` | `results/cnt_counts.csv`, `timings/paper/saom_main.csv` |
| DyNAM, selected cells | `tables/dynam_key_rev.tex` | `make_revised.py` | `timings/paper/dynam.csv` |
| Relational events, smallest and largest sizes | `tables/rem_key.tex` | `make_rev4.py` | `more_families/remverse/raw/`, `more_families/raw/rem_one.csv` |
| Relational events: ratios without the time of remify (text) | printed by the script | `make_rev4.py` | `more_families/remverse/raw/` (`t_remify` in column `info`) |
| Block models | `tables/sbm.tex` | `make_tables.py` | `timings/paper/sbm.csv` |

## Online appendix (`paper/appendix.tex`)
| Item | File | Built by | Data |
|---|---|---|---|
| Figure: Lazega goodness of fit | `figures/fig_gof_nwergm.pdf` (copy of `results/example_gof_lazega_plot.pdf`) | `scripts/checks/example_ergm.do` (needs Stata; output in `results/example_gof_lazega.txt`) | the Lazega example |
| Specification of the models | in `appendix.tex` | written by hand | `data/`, `more_families/data*`, `scripts/benchmark/` |
| ERGM and SAOM cells | `tables/ergm.tex`, `saom.tex` | `make_tables.py` | `timings/paper/` |
| ALAAM cells | `tables/alaam.tex` | `make_tables_more.py` | `more_families/results/alaam_fits_one.csv`, `alaamee_fisher_se_one.json` |
| DyNAM, all cells | `tables/dynam_all.tex` | `make_revised.py` | `timings/paper/dynam.csv` |
| Latent space cells | `tables/lsm.tex` | `make_tables.py` | `timings/paper/lsm.csv` |
| Relational events against remverse | `tables/remverse.tex` | `make_rev4.py` | `more_families/remverse/raw/rv_fixed.csv`, `rv2.csv` |
| Relational events against relevent | `tables/rem_full.tex` | `make_tables_more.py` | `more_families/raw/rem_one.csv` |
| Where the reference programs spend their time | `figures/fig_where4.pdf` | `make_figures_rev4.py` | shares entered in the script from `results/prof*`, `more_families/profiles/`, `more_families/remverse/results/`, `one_protocol/linux/results/` |
| Time of the Stata programs | `tables/stata_decomp.tex` | `make_tables.py` | `results/decomp_all.txt`, `more_families/profiles/resultsA`, `resultsB` |

## Coverage of the packages (Appendix B of the online appendix)
| Item | File | Built by | Data |
|---|---|---|---|
| Scope by package; checks of effects and options | in `paper/appendix.tex` | written by hand | `coverage/results_one_protocol/` |
| Lists of ergm terms and RSiena effects | `paper/tables/supp_ergm.tex`, `supp_saom.tex` | `make_supplement.py` | `coverage/inventories/` |

Other files in `paper/tables/` and `paper/figures/` are written by the same scripts and are not printed.

## Numbers in the text
- Checks of agreement: the table "Checks made apart from the benchmarks" in `README.md`.
- Counts of work, profiles, kernel experiments, decompositions: `one_protocol/linux/results/` and `results/` (scripts in `scripts/profiling/` and
  `one_protocol/linux/scripts/`).
- ERGM runs with equal settings: `one_protocol/linux/timings/one/ergm_eq.csv`. MKL runs: `sens_blas.csv` beside it. goldfish with reused statistics:
  `one_protocol/linux/results/gfcache_keys/`.
- Relational events: profiles and checks of remverse in `more_families/remverse/`.
- Coverage: `coverage/results_one_protocol/`, `one_protocol/linux/covbench/`.

Some numbers in the text were entered by hand from these files.

Labels of models in the paper and in the raw files: the relational event effect sets R1 to R5 are `S1_...` to `S5_...` in the raw files; the ALAAM models A1 to A7 are `K1`, `L1`, `G1`, `S50`, `S100`, `S200`, `S500`.

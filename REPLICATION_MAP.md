# Replication map (Linux side, release tags nwcommands 3.39.0, nwergm 1.16.1, nwsaom 1.9.2, nwdynam 1.11.2, nwlsm 1.0.6, nwsbm 1.1.0)

Written by the Linux session on the basis of the files of this repository and of the rerun of 2026-11-26/27. Paths are relative to the repository root. Statements marked NOT REPRODUCIBLE name what cannot be rebuilt from the repository alone.

General: Stata MP 19.5 (Stata 17 or later needed), R 4.6.0 with ergm 4.12.0, RSiena 1.6.14, goldfish 1.6.12, latentnet, sbm, blockmodels; timed jobs pinned to one physical core,
strictly one at a time on an idle machine. Machine: i7-12700K, Linux 6.5. Environment templates: env/templates/. Quick run: scripts/checks/quickcheck.sh (see QUICKRUN below).
Builds: BUILD_NOTES.md (shim and sampler for the profile and decomposition jobs).

## Chain from raw data to table
timings/runs/rerun_3390/{final,ergm_final,first,saom_s14}/*.csv (written by benchlib.run_plan via scripts/benchmark/plan_*.py; main studies driven by
scripts/rerun_3390/run_3390.sh) -> scripts/benchmark/merge_raw_paper.py -> timings/paper/*.csv -> paper/make_tables.py and paper/make_work_tables.py ->
paper/tables/*.tex; paper/make_figures.py -> paper/figures/*.pdf. How to run: ./replicate.sh (merge step separately: python3 scripts/benchmark/merge_raw_paper.py).

## Tables
| Table / place in the paper | raw data | script that produced the raw data | script that builds it | notes |
|---|---|---|---|---|
| summary.tex, ergm.tex, saom.tex, dynam.tex, dynam_key.tex, lsm.tex, sbm.tex (main five-family study) | timings/paper/{ergm,saom_main,saom_extra,dynam,lsm,sbm}.csv; raw runs timings/runs/rerun_3390/ | scripts/rerun_3390/run_3390.sh (plan_dynam_f2.py, plan_saom_f2.py, plan_lsm_f2.py, quiet variants *_f2q.py, plan_sbm_f3.py, plan_ergm_pin.py, plan_lsm_linux.py threads, s14_rsiena_s500.py), benchlib.py | paper/make_tables.py via merge_raw_paper.py | tables with an agreement column also read results/saom_agreement/*.csv (saved summary of an earlier run with identical estimates, see README.md) |
| lsm_threads.tex (nwlsm threads) | timings/runs/rerun_3390/first/lsm_threads.csv | scripts/benchmark/plan_lsm_f2.py | make_tables.py | |
| blas.tex | results/blas.csv | scripts/benchmark/blas.py (needs an MKL shim folder; see BUILD_NOTES.md) | make_tables.py | MKL library itself NOT in the repo |
| ergm_eq.tex | timings/runs/rerun_3390/first/ergm_eq.csv; results/nwergm_settings.csv (derived from the main ergm run) | scripts/benchmark/plan_ergm_eq.py | make_tables.py | |
| ergm_step.tex | results/ergm_step.csv | scripts/profiling/ergm_step.py | make_tables.py | |
| mc_steps.tex | results/cnt3_?.csv (counted without warm-up), results/mc_steps3_?.csv (with warm-up), results/step_time3.csv | scripts/profiling/run_cnt3.sh -> count_planned2.py (gdb breakpoints); count_steps2.py; run_steps3.sh; step_time3.py | make_tables.py | cnt3_G and cnt3_H were counted with nwergm 1.16.0 and not repeated |
| saom_cost.tex | results/saom_k3.csv, saom_k3_R.csv | scripts/profiling/k3run.sh, saom_k3.R/.do | make_tables.py | |
| saom_series.tex | results/saom_series.csv (nwsaom), results/saom_series_R.csv | scripts/profiling/series_run.sh, series_runR.sh | make_tables.py | |
| saom_work.tex, sbm_work.tex, dynam_work.tex, lsm_work.tex | results/cnt_counts.csv (callgrind counts), results/lsm_slope.csv, timings/paper | scripts/profiling/cnt_saom_one.sh, cnt_sbm_one.sh, cnt_pool.py, make_cnt_csv.py, cnt_parse.py; scripts/benchmark/run_lsm_slope.sh, lsm_slope_run.py | paper/make_work_tables.py | raw callgrind files (130 MB) are NOT in the repo; the parsed counts are |
| cg_saom.tex (callgrind of one phase-3 simulation) | results/cg_series_summary.txt | scripts/rerun_3390/cg_series.sh (replacement driver; the original driver is not in the repo), scripts/profiling/cgparse.py | written by hand from cgparse.py output | raw callgrind files NOT in the repo |
| stata_decomp.tex | results/decomp_all.txt | scripts/profiling/shim/run_decomp.py (+ shim.c, probe.c; build in BUILD_NOTES.md) | make_tables.py | |
| prof_shares.tex, fig_compiled_share | results/prof2/*.txt, results/prof_*.txt | scripts/profiling/prof_all.py (needs sampler.c built), profiles.sh | prof_shares.tex is not used by the paper; fig_compiled_share by make_figures.py | |
| machines.tex, patched_arm.tex, second-machine columns | timings/second_machine/rerun_3390/ (Windows) | scripts/windows/ (WINDOWS_README.md) | make_tables.py | patched_arm.tex is not used by the paper |
| sbm grid and ARI (Section on restarts) | results/sbm_grid.txt, sbm_ari.csv, sbm_ari_summary.txt, sbm_r10_summary.txt, sbm_ari_raw/ | scripts/benchmark/sbm_grid.sh, sbm_grid.do, scripts/checks/run_sbm_ari.sh, sbm_ari_grid.do, sbm_ari.py; restarts(10) arm: sbm_ari_grid_r10.do + sbm_r10_analyze.py (scripts/rerun_3390) | no table script: numbers quoted in the text from the summary files | median speed-up = reference time / setting time of the same network |
| gfcache (goldfish preprocessing reuse) | results/gfcache.csv, results/gfcache_reps/rep*.txt | scripts/checks/run_gfcache.sh, gf_cache.R | quoted in the text | |
| goldfish convergence information (D4) | results/d4_goldfish_*.txt | scripts/checks/d4_conv.R, d4_conv_nw.do | quoted in the text | |
| Section 2.3 coverage (84 SAOM effects, 22/19/10 option runs, WXZX) | coverage/results_3390/*, coverage/archived_inputs/saom_cov_R.csv, saom_cov_R3.csv | coverage/saom_cov.do, saom_cov3.do, saom_cov_R.R, saom_cov_R3.R, saom_cov_R4.R, dynam_cov.do, lsm_sbm_cov.do, sbm_cov_fixed.do | coverage/saom_cov_merge.py (one command: `cd coverage/results_3390 && python3 ../saom_cov_merge.py nwsaom_main_lines.txt saom_cov_R_rerun.csv nwsaom_followup_lines.txt saom_cov_R4_rerun_explicit_parm.csv nwsaom_followup2_primCompress_parm5_lines.txt saom_cov_R5_rerun_primCompress_parm5.csv` gives the final counts: 84 in both programs, 83 within 0.5 SE, exception isolatePop; the failing default-parameter and parameter-10 lines of primCompress stay in the input files as record) | the effect inventory (457 effect names, 418 variants) comes from coverage/archived_inputs/rsiena_effects*.csv and nwsaom_help_tokens.txt; the observed-statistic comparison ("with three exceptions") is NOT in these files |
| worked examples (example_ergm.do, example_saom.do) | (logs not included: Stata logs carry a licence header) | scripts/checks/example_*.do | | |

## Figures
fig_overview.pdf, fig_where.pdf (from decomp_all.txt), fig_compiled_share.pdf: paper/make_figures.py from timings/paper, results/cnt3_*.csv, results/saom_series*.csv,
results/decomp_all.txt, results/prof2. fig_mechanisms.pdf is no longer part of the paper.

## Numbers in the text that come from files
- MC step counts, planned proposals: results/cnt3_*.csv; E1 seed-3 observation: results/cnt3_fits.csv, cnt3_kernel.csv.
- Callgrind validation of proposal counts: results/cnt3_callgrind.txt, cnt3_fits.csv.
- SAOM chains and diagnostics: results/saom_chain.txt, saom_diag_R1.txt, saom_diag_U2.txt.
- Concurrency control: scripts/checks/concurrency.py (timings/runs/rerun_3390/control/).
- Kernel slopes: results/tp_slope4.csv; kernel callgrind: results/cnt3_kernel.csv.
- Output-inside-timer facts (App. A.7): benchmarks dynam_nw.do / saom_one.do vs the *_quiet.do variants (rows in timings/runs/rerun_3390/final/*_quiet.csv).

## QUICKRUN
scripts/checks/quickcheck.sh: one small fit per family in both programs (about one minute). Needs PKGS (folder with checkouts of the six packages at the tags), STATA, R libraries;
see the header of the script. Output of a run from a fresh clone: results/quickcheck_output.txt.

## What cannot be reproduced from the repository
- Raw callgrind files (130 MB) and the raw sample profiles: only the parsed outputs are included.
- results/saom_agreement/ (see README.md).
- The MKL libraries and the compiled shim/sampler (build commands in BUILD_NOTES.md).
- Datasets of third parties: see README.md, section Data.
- Timings depend on the machine; the repository reproduces the protocol, not the absolute seconds.

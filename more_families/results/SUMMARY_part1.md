# Part 1: nwrem 1.7.3 against relevent 1.2.1 (finished 2 Dec 2026, 15:20)

Software: nwrem v1.7.3 (b78138e), nwcommands v3.43.1 (a82bf11), Stata 19.5 MP (1 thread), R 4.6.0 with reference BLAS (libblas.so.3.10.0), relevent 1.2.1.
Machine: Linux, i7-12700K; fits pinned to CPU 8. Protocol: fresh process per fit, untimed warm-up (e200, S1), programs alternating, up to 5 reps (3 reps if a first-round fit took >200 s, 1 rep if >400 s or a timeout), 600 s kill, skip rule for slower cells. 363 rows.
rem_nw.do: `version 17` changed to `version 19`; tested on the 10 cells e200/e1000 x S1-S5: results identical, so it affects nothing.
Peak memory: not recorded.

Files: raw/rem173.csv (every fit: secs, converged, ll, coefficients, SEs, version), results/rem173_summary.csv, results/rem173_table.md (per cell), results/rem173_vs_stored.txt.
Peak result: nwrem is 24x to 4000x faster than relevent (hessian TRUE) in the cells where relevent finished; relevent timed out (600 s) in S2/S3/S4/S5 at the largest sizes.
Agreement: largest difference of the mean estimates, in units of the relevent SE, is 0.0064 (S1 e5000) over all 25 cells where both finished.
Against stored nwrem rep-1 rows: identical to 1.3.0 (22/22) and 1.4.0 (30/30); differs from 1.2.0 and 1.0.10 (all cells) by relative differences up to 8.8e-3 in estimates (S5 e5000_n20), up to 1.3e-4 in SEs.

# One-protocol rerun on Linux

All benchmarks of the seven model families rerun under one protocol with nwcommands v3.43.2 and the family releases listed in ENVIRONMENT.txt. See PROTOCOL.md for the rules and the deviation log.

- `timings/one/`: raw rows, one per fit (failures and timeouts kept). `timings/one_discarded/`: rows that were set aside (contaminated runs, and the six SAOM models run before the data-builder fix `_editmissing`), see PROTOCOL.md.
- `results/`: second stage (step counts, callgrind counts, profiles, shim decomposition, sbm grid and ARI, D4, SAOM series, lsm_slope, agreement tables old vs new). Raw callgrind dumps are not included.
- `scripts/`: harness and plans as run, including `benchmark/bench_models.do` as run (with the `_editmissing` line) and `bench_models_nofix.do`. `run_queue.py`, `jobs.txt`, `jobs.done` and `logs/queue.log` record the job order.
- `covbench/`: coverage logs. `alaam_traces.tgz`: ALAAMEE theta/dzA traces.
- Notes: nwergm 1.17.1 requires `replace` for a repeated `generate()` or frame name in `simulate`; the sampler-throughput .do files were adapted. `lsm_slope` was run directly (the wait for an old pool flag in `run_lsm_slope.sh` was bypassed). Paths, host and user names and Stata licence lines were scrubbed from text files.

Added in a second commit (requests after the first push): `results/cnt3_G.csv` (B2) and `cnt3_H.csv` (B3) planned-proposal counts; `timings/one/ergm_eq.csv` (ERGM equal-settings arms, `scripts/benchmark/plan_ergm_eq_one.py`, 5 repeats); `results/gfcache_keys/rep1-5.txt` (5 new repeats of `scripts/checks/gf_cache.R`, all keys; the benchlib rows in `timings/one/sens_gfcache.csv` keep only the scratch time).

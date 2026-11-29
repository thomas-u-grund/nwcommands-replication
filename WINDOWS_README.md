# Windows replication files

The scripts that drove the Windows benchmark runs (the second machine). All files are in `scripts/windows/`; absolute paths were sanitised by replacing the Windows user name with the placeholder `<USER>` (edit before use). No licence, serial, e-mail or other personal data is included.

## Which script produced which result files
| Result files in this repo | Produced by | Notes |
|---|---|---|
| `timings/second_machine/rerun_3390/raw_windows_r46_v339/{dynam,saom_main,saom_extra,ergm,lsm,sbm}.csv` | `scripts/windows/plan_windows.py <study>` with `R46=1`, via the launchers `lane39_A.ps1` (dynam, logical CPU 4), `lane39_B.ps1` (sbm, lsm, ergm, saom_extra; CPU 8), `lane39_C.ps1` (saom_main; CPU 12) | 3.39.0 release set, tree `bench_v339`. The script writes to `<BENCH>/raw_windows_r46/`; the repo directory name `..._v339` is the later copy (inferred from the names) |
| `.../rerun_3390/raw_windows_r46_v339/sbm_optblas.csv` | `plan_windows.py sbm sbm_optblas.csv` with `OPTBLAS=1`, launched by `lane39_O.ps1` (CPU 8) | needs the hand-built OpenBLAS copy of R (see below) |
| `.../rerun_3390/tp_slope3_v339/tp_slope3_windows.{csv,txt}`, `..._stats.csv` | `scripts/windows/tp_run_win.py` (last step of `lane39_O.ps1`; `BENCH_CPUS=8 REPS=3`), which calls `ergm_tp_win.R`, `ergm_tp3_win.do`, `ergm_tp3_stats.do`, `hdr.do` | |

## Files in `scripts/windows/`
- **Drivers:** `benchlib_win.py` (Windows port of `benchlib.py`: CPU pinning by `SetProcessAffinityMask`, `taskkill` after 600 s, `msvcrt` lock, same CSV columns), `plan_windows.py`, `tp_run_win.py`, `ergm_tp_win.R`, `ergm_tp3_win.do`, `ergm_tp3_stats.do` (identical in both local trees: `benchlib_win.py`, `ergm_tp_win.R`, `ergm_tp3_*.do`), launchers `lane39_{A,B,C,O}.ps1`.
- **Helpers the Windows plans call, as run on Windows (10 files):** `dynam_gf.R`, `dynam_nw_quiet.do`, `ergm_nw.do`, `ergm_one.R`, `hdr.do`, `lsm_nw.do`, `saom_one.R`, `saom_one_quiet.do`, `saom_specs.R`, `sbm_nw.do`. They are byte-identical across both Windows trees. They differ from the same-named files in `scripts/benchmark/` in four ways: (1) flat `scripts/` layout instead of `scripts/benchmark/`; (2) no calls to the Linux timing shim (`scripts/shim/probe.plugin`); (3) ERGM input networks are read from `<BENCH>/nwergm/networks` instead of `data/ergm`; (4) Windows adaptations: `;` as the adopath separator in `hdr.do`, and a trailing-slash fix for the SAOM data directory in `saom_specs.R`.
- **Called but not copied (identical to the repo after normalising line endings and the path layout):** `dynam_nw.do`, `dynam_sets.R`, `loadcsvnet.do`, `lsm_one.R`, `saom_one.do`, `sbm_one.R`.

## How to run (Windows)
1. Layout: `<BENCH>/scripts/` = the repo's `scripts/benchmark/` files overlaid with everything in `scripts/windows/` (Windows files win, including `hdr.do`); also `<BENCH>/logs`, the input data directories the scripts read under `<BENCH>/data/` and `<BENCH>/nwergm/networks`, and the Stata package trees under `<ROOT>/nw/` at the tags listed in the environment notes (`timings/second_machine/rerun_3390/environment_windows_r46_v339.md`).
2. Edit the constants at the top of `plan_windows.py` and `tp_run_win.py` (`ROOT`, `STATA`, `R46`/`OPTBLAS` R paths, `RLIB`, replacing `<USER>`).
3. `python plan_windows.py <dynam|saom_main|saom_extra|ergm|lsm|sbm> [outfile.csv]` with environment variables `BENCH` (= `<BENCH>`), `R46=1`, `BENCH_LANE`, `BENCH_CPUS` (logical CPU to pin to), `MAXREPS=5`, optional `ONLY=cell,cell` for smoke tests. `OMP/MKL/OPENBLAS_NUM_THREADS=1` as in the launchers. For the kernel experiment: `python tp_run_win.py` with `BENCH_CPUS=8 REPS=3`.

## What cannot be reproduced from these files
- **The OpenBLAS arm was set up by hand, not scripted.** Per the environment notes: OpenBLAS 0.3.34 (`OpenBLAS-0.3.34-x64.zip`, checksum in the notes), a private copy of R 4.6.2 (`R-4.6.2-openblas`), `libopenblas.dll` placed there as `Rblas.dll`. `lane39_O.ps1` only launches the runs; `scripts/benchmark/blas.py` is a different tool (a Linux MKL-preload sensitivity test using `taskset` and `LD_PRELOAD`) and is not part of the Windows procedure.
- **Software that is not in this repo:** Stata (StataNow 19.5 MP, commercial licence), the Stata package trees at the stated tags and plugin builds, R 4.6.2 and the private R library (ergm 4.12.0, RSiena 1.6.14, goldfish 1.6.12), and a private Python install. Installation steps are not scripted.
- **Input data provenance:** the Windows ERGM helpers read `<BENCH>/nwergm/networks` and the SAOM helper (`saom_specs.R`) reads `<BENCH>/data/saom`; how those directories were populated on the Windows machine is not recorded in these scripts.
- **Timings are machine- and state-specific:** Intel i7-12700, Windows 11, a High performance power plan, fixed CPU pinning, no other load (details and the power-plan history are in the environment notes). Timings will not reproduce on other hardware; estimates and convergence should.
- **A discarded first attempt:** a file named `saom_extra_attempt1_RSiena_path_error.csv` exists in the local staging folder of the Windows machine, indicating an early `saom_extra` run that failed on an RSiena library path and was rerun; that failed file is not in this repo.
- **Windows batch-log printing artefact:** a comment in `plan_windows.py` gives it as the reason for the quiet Stata scripts (`*_quiet.do`); the quiet scripts are included, the artefact itself is not documented further here.

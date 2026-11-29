# Versions

## Stata packages (https://github.com/thomas-u-grund/<name>)
| Package | Tag | Commit |
|---|---|---|
| nwcommands (core) | v3.39.0 | 5d520d6 |
| nwergm | v1.16.1 | f5e4cef |
| nwsaom | v1.9.2 | e5e4da7 |
| nwdynam | v1.11.2 | d750a2a |
| nwlsm | v1.0.6 | 819726a |
| nwsbm | v1.1.0 | b154004 |

Exceptions are listed in README.md ("What cannot be reproduced").

## Linux machine (basis of the paper)
StataNow 19.5 MP; R 4.6.0; 12th Gen Intel Core i7-12700K, 125 GB memory, Linux 6.5.0-21-generic.
R packages: ergm 4.12.0, RSiena 1.6.14 (a development version, newer than the CRAN release, installed in its own library), goldfish 1.6.12, latentnet 2.12.0,
sbm 1.0.0, blockmodels 1.2.1, network 1.20.0, statnet.common 4.13.0.

## Windows machine (second machine)
See `timings/second_machine/rerun_3390/environment_windows_r46_v339.md` (StataNow 19.5 MP, R 4.6.2).

## Diagnostic runs in `scripts/checks/coverage_diag/`
macOS, StataNow 19.5 MP, RSiena 1.6.14.

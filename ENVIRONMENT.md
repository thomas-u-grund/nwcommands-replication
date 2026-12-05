# Versions

## Stata packages (https://github.com/thomas-u-grund/<name>)
| Package | Tag | Commit |
|---|---|---|
| nwcommands (core) | v3.43.2 | cf50020 |
| nwergm | v1.17.1 | decb68b |
| nwsaom | v1.10.2 | f33260a |
| nwdynam | v1.11.3 | 84b7e32 |
| nwlsm | v1.0.8 | 6e72668 |
| nwsbm | v1.1.2 | 7011f36 |
| nwrem | v1.7.3 | b78138e |
| nwalaam | v1.4.2 | c4faec3 |

## Benchmark machine (all timings)
Intel Core i7-12700K, 125 GB memory, Ubuntu 22.04, Linux 6.5.0-21-generic; StataNow 19.5 MP; R 4.6.0 (reference BLAS and LAPACK).
R packages: ergm 4.12.0, RSiena 1.6.14 (a development version, newer than the CRAN release), goldfish 1.6.12, latentnet 2.12.0, sbm 1.0.0, blockmodels 1.2.1,
relevent 1.2.1, remify 4.1.0, remstats 4.1.0, remstimate 3.1.0 (trust 0.1.9). ALAAMEE at commit 23b80aa, Python 3.11.4, numpy 1.24.3.
Processor: 8 performance and 4 efficiency cores, 25 MB of L3 cache (memory type and speed not recorded). Because of this hybrid design, every fit was pinned to one
logical processor of a performance core, with its hyper-thread sibling left idle; the number of threads of every numerical library and the number of Stata
processors were set to one, and up to three fits ran at once, each on its own physical core. The frequency scaling of the processor was not controlled.
Records: `one_protocol/linux/ENVIRONMENT.txt`, `PROTOCOL.md`; `more_families/remverse/NOTE.txt`.

## Mac (checks without timing)
Apple silicon, macOS 26.5; the package tags above; R 4.6.0 with the same versions of ergm, RSiena, goldfish, latentnet, sbm and blockmodels.
Independent standard errors of the relational event models: Python with numpy. StataNow 19.5 MP for the comparisons of estimates, the examples of the paper (table of commands and Lazega) and the quick check (which also uses remify 4.1.0, remstats 4.1.0 and remstimate 3.1.0 with trust 0.1.9); Stata 17 BE for earlier Lazega diagnostics,
the latent space and block model agreement runs and some follow-up checks of effects. `scripts/checks/coverage_diag/` holds diagnostic runs of four
SAOM effects made with earlier releases.

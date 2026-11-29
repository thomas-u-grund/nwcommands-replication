# Build commands for the helper libraries used by the profile and decomposition jobs (Linux, gcc 11.4)
- Stata-call shim (LD_PRELOAD, logs start/end of every plug-in call): `cd scripts/profiling/shim && gcc -shared -fPIC -O2 -o shim.so shim.c -ldl`
- Probe plug-in used by the decomposition (a trivial Stata plug-in that stamps the clock): `cd scripts/profiling/shim && gcc -shared -fPIC -O2 -DSYSTEM=OPUNIX -o probe.plugin probe.c stplugin.c`
- Sampling profiler (LD_PRELOAD): `cd scripts/profiling && gcc -shared -fPIC -O2 -o libsampler.so sampler.c -ldl`
- MKL for the BLAS arm (blas.py, prof_all.py): a folder (scr/mklshim in the original) with libmkl_rt.so.2 and its sequential/core/def libraries plus libblas.so.3 and liblapack.so.3; the jobs set
  LD_PRELOAD=<folder>/libmkl_rt.so.2, LD_LIBRARY_PATH=<folder>, MKL_THREADING_LAYER=SEQUENTIAL, MKL_NUM_THREADS=1. Check that MKL is really loaded:
  `LD_PRELOAD=<folder>/libmkl_rt.so.2 LD_LIBRARY_PATH=<folder> Rscript -e 'cat(unique(basename(sub(".* ","",grep("mkl",readLines("/proc/self/maps"),value=TRUE))),sep="\n"))'` must list libmkl_rt.so.2.
- Callgrind: valgrind 3.28.0 (built from source), `valgrind --tool=callgrind --trace-children=yes [--cache-sim=yes --branch-sim=yes]`; gdb 12 for the breakpoint counts (count_steps2.py, count_planned2.py).
- Stata plug-ins of the packages are those shipped in the release tags (lib/plugins/unix); nothing was rebuilt except the helpers above.

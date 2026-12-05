"""BLAS sensitivity of the R side: the same fit with R's reference BLAS/LAPACK (as installed) and with MKL preloaded (sequential, one thread).
3 repeats, interleaved, one pinned P-core, idle machine.  Usage: source env/env.sh; python3 scripts/benchmark/blas.py   -> results/blas.csv"""
import os, subprocess, csv, time, statistics as st
B = os.environ["BENCH"]; SH = B + "/scr/mklshim"
RL = os.environ["HOME"] + "/nwtest/Rlib_lsm:" + os.environ["R_LIBS_USER"]
S = B + "/scripts/benchmark"; out = "/tmp/blas_out.tsv"
cells = [("ergm B4", ["Rscript", S + "/ergm_one.R", "B4", "{s}", out]),
         ("ergm Lazega", ["Rscript", S + "/ergm_one.R", "Lazega", "{s}", out]),
         ("RSiena C1", ["Rscript", S + "/saom_one.R", "C1", "{s}", out, "1"]),
         ("goldfish default_c C1 e5000_n20", ["Rscript", S + "/dynam_gf.R", "e5000_n20", "C1", "default_c", out]),
         ("latentnet n100", ["Rscript", S + "/lsm_one.R", "lsm_n100", "{s}", out]),
         ("sbm n200", ["Rscript", S + "/sbm_one.R", "sbm_n200", "{s}", out, "sbm"]),
         ("blockmodels n200", ["Rscript", S + "/sbm_one.R", "sbm_n200", "{s}", out, "blockmodels"])]
rows = []
for name, argv in cells:
    for rep in (1, 2, 3):
        for arm in ("reference", "mkl"):
            env = dict(os.environ, BENCH=B, R_LIBS_USER=RL, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
            if arm == "mkl":
                env.update(LD_PRELOAD=SH + "/libmkl_rt.so.2", LD_LIBRARY_PATH=SH, MKL_THREADING_LAYER="SEQUENTIAL", MKL_NUM_THREADS="1")
            if os.path.exists(out): os.remove(out)
            a = [x.format(s=rep) for x in argv]
            subprocess.run(["taskset", "-c", "8", "perl", "-e", "alarm 900; exec @ARGV"] + a, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            d = dict(l.rstrip("\n").split("\t", 1) for l in open(out) if "\t" in l) if os.path.exists(out) else {}
            rows.append([name, arm, rep, d.get("secs", "")]); print(rows[-1], flush=True)
w = csv.writer(open(B + "/results/blas.csv", "w", newline="")); w.writerow(["cell", "arm", "rep", "secs"]); w.writerows(rows)

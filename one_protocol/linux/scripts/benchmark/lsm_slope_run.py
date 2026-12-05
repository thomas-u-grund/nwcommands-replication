"""Time of latentnet and nwlsm fits as a function of the MCMC length (intercept = fixed cost incl. starting values, slope = cost per 1000 iterations).
Usage: source env/env7.sh; python3 scripts/benchmark/lsm_slope_run.py CORE -> results/lsm_slope.csv"""
import os, subprocess, csv, sys, itertools, time
B = os.environ["BENCH"]; SCR = os.environ["SCR"]; NW3 = os.environ["NW3"]; STATA = os.environ["STATA"]; core = sys.argv[1]
NWC = NW3 + "/nwcommands"; NWS = SCR + "/nw7b/nwlsm"
ADO = ":".join([NWC, NWC + "/lib", NWC + "/lib/plugins/unix", NWS, NWS + "/lib", NWS + "/lib/plugins/unix"])
RLIB = os.environ["HOME"] + "/nwtest/Rlib_lsm:" + os.environ["R_LIBS_USER"]
settings = [(2000, 1000, 10), (2000, 500, 10), (2000, 200, 10), (200, 20, 1)]
W = B + "/logs/lsm_slope"; os.makedirs(W, exist_ok=True)
out = B + "/results/lsm_slope.csv"; w = csv.writer(open(out, "w", newline="")); w.writerow(["net", "impl", "seed", "burnin", "nsample", "interval", "iterations", "secs"])
def run(impl, net, seed, bu, ns, iv):
    f = W + "/o_%s_%s_%d_%d.txt" % (impl, net, seed, bu * 10000 + ns)
    if os.path.exists(f): os.remove(f)
    if impl == "latentnet":
        cmd = ["taskset", "-c", core, "Rscript", B + "/scripts/benchmark/lsm_slope.R", net, str(seed), f, str(bu), str(ns), str(iv)]
        env = dict(os.environ, BENCH=B, R_LIBS_USER=RLIB)
    else:
        cmd = ["taskset", "-c", core, STATA, "-b", "do", B + "/scripts/benchmark/lsm_slope.do"]
        env = dict(os.environ, NET=net, SEED=str(seed), THREADS="1", OUT=f, BENCH=B, BENCH_PLUS=SCR + "/plus_empty", BENCH_PROCS="1", NWC=NWC, BENCH_ADOPATH=ADO, BURN=str(bu), NS=str(ns), INT=str(iv))
    subprocess.run(cmd, env=env, cwd=W, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=1200)
    try: return float(open(f).read().split()[1])
    except Exception: return None
for net in ["lsm_n50", "lsm_n100", "lsm_n200"]:
    for seed in (1, 2, 3):
        for (bu, ns, iv) in settings:
            for impl in ("latentnet", "nwlsm"):
                t = run(impl, net, seed, bu, ns, iv)
                w.writerow([net, impl, seed, bu, ns, iv, bu + ns * iv, t]); print(net, impl, seed, bu, ns, iv, t, flush=True)

"""Per-step comparison of the MCMC kernels: ONE MCMLE iteration with fixed burn-in / interval / sample size in both programs (no log-likelihood), and MPLE alone.
Same number of Monte Carlo steps in both programs; 3 repeats, interleaved, one pinned P-core, idle machine.   Usage: source env/env.sh; python3 scripts/profiling/ergm_step.py -> results/ergm_step.csv"""
import os, subprocess, csv, statistics as st
B = os.environ["BENCH"]; S = B + "/scripts/benchmark"; out = "/tmp/estep_out.tsv"
NW3 = os.environ["NW3"]; NWC = NW3 + "/nwcommands"; TREE = NW3 + "/nwergm"
ADO = ":".join([NWC, NWC + "/lib", NWC + "/lib/plugins/unix", TREE, TREE + "/lib", TREE + "/lib/plugins/unix"])
cfg = {"B6": (65536, 2048, 469), "B4": (65536, 2048, 417), "Lazega": (32768, 1024, 739), "Mesa": (32768, 1024, 1178), "B5": (524288, 16384, 390)}
rows = []
def run_r(m, ctrl, args, seed):
    env = dict(os.environ, BENCH=B, ERGM_CTRL=ctrl, ERGM_ARGS=args, OMP_NUM_THREADS="1")
    if os.path.exists(out): os.remove(out)
    subprocess.run(["taskset", "-c", "10", "perl", "-e", "alarm 600; exec @ARGV", "Rscript", S + "/ergm_one.R", m, str(seed), out], env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return secs()
def run_nw(m, extra, seed):
    env = dict(os.environ, MODEL=m, SEED=str(seed), OUT=out, BENCH=B, BENCH_PLUS=B + "/scr/plus_empty", NWC=NWC, BENCH_ADOPATH=ADO, EXTRA=extra, BENCH_PROCS="1")
    if os.path.exists(out): os.remove(out)
    subprocess.run(["taskset", "-c", "10", "perl", "-e", "alarm 600; exec @ARGV", os.environ["STATA"], "-b", "do", S + "/ergm_nw.do"], env=env, cwd=B + "/logs", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return secs()
def secs():
    if not os.path.exists(out): return None
    d = dict(l.rstrip("\n").split("\t", 1) for l in open(out) if "\t" in l); return float(d["secs"])
for m, (bu, iv, ss) in cfg.items():
    for rep in (1, 2, 3):
        ctrl = "MCMLE.maxit = 1, MCMC.burnin = %d, MCMC.interval = %d, MCMC.samplesize = %d" % (bu, iv, ss)
        extra = "mcmleiterations(1) mcmcburnin(%d) mcmcinterval(%d) mcmcsamplesize(%d) nologlik" % (bu, iv, ss)
        for arm, fn in (("ergm_1iter", lambda: run_r(m, ctrl, "eval.loglik = FALSE", rep)), ("nwergm_1iter", lambda: run_nw(m, extra, rep)),
                        ("ergm_mple", lambda: run_r(m, "", "estimate = 'MPLE'", rep)), ("nwergm_mple", lambda: run_nw(m, "estimate(mple)", rep))):
            t = fn(); rows.append([m, arm, rep, t]); print(rows[-1], flush=True)
w = csv.writer(open(B + "/results/ergm_step.csv", "w", newline="")); w.writerow(["model", "arm", "rep", "secs"]); w.writerows(rows)

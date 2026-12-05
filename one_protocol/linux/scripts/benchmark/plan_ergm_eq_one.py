"""Equalised-settings arms for ERGM: does the speed difference come from the sampler or from the Monte Carlo settings?
For each model: ergm and nwergm with their defaults (re-measured), nwergm started at ergm's final burn-in / interval / sample size (read from the main run),
and ergm started at nwergm's burn-in 16384 / interval 1024 / sample size (median of nwergm's own runs).  5 repeats (one-protocol), idle machine, one pinned core.
Run: source env/env.sh; BENCH_CPUS=8 BENCH_PROCS=1 python3 scripts/benchmark/plan_ergm_eq.py"""
import os, sys, csv, statistics as st, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import benchlib, plan_ergm_linux as PE
BENCH = os.environ["BENCH"]
ergm = {}
for r in csv.DictReader(open(BENCH + "/timings/runs/one/ergm.csv")):
    if r["impl"] == "ergm" and r["status"] == "ok":
        m = re.search(r"samplesize (\d+) burnin (\d+) interval (\d+)", r["info"])
        if m: ergm.setdefault(r["cell"], []).append(tuple(int(x) for x in m.groups()))
nwss = {}
for r in csv.DictReader(open(BENCH + "/timings/runs/one/ergm.csv")):
    if r["impl"] == "nwergm" and r["status"] == "ok":
        m = re.search(r"samplesize (\d+)", r["info"])
        if m: nwss.setdefault(r["cell"], []).append(int(m.group(1)))
cells = []
for i, m in enumerate(["B4", "B5", "B6", "Lazega", "Mesa"]):
    es = [st.median(x[k] for x in ergm[m]) for k in range(3)]; ns = int(st.median(nwss[m]))
    nw_extra = "mcmcsamplesize(%d) mcmcburnin(%d) mcmcinterval(%d)" % (es[0], es[1], es[2])
    r_ctrl = "MCMC.samplesize = %d, MCMC.burnin = 16384, MCMC.interval = 1024" % ns
    print(m, "ergm final settings", es, "| nwergm sample size", ns, flush=True)
    cells.append(dict(cell=m + "_eq", group="eq_" + m, rank=i, impls=[
        PE.rr("ergm", m), PE.nw("nwergm", m), PE.nw("nwergm_at_ergm", m, nw_extra),
        dict(PE.rr("ergm_at_nw", m), env=dict(PE.rr("ergm_at_nw", m)["env"], ERGM_CTRL=r_ctrl))]))
if __name__ == "__main__":
    os.chdir(BENCH + "/logs")
    benchlib.run_plan("ergm_eq", cells, BENCH + "/timings/runs/one/ergm_eq.csv", PE.SCR + "/work_one_ergm_eq", maxreps=5)

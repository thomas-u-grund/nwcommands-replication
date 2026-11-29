"""nwlsm against latentnet (euclidean, d = 2) and nwsbm against sbm / blockmodels, on the simulated networks of gen_lsm_sbm.R.
Settings as in the Windows study.  Run: source env/env.sh; python3 scripts/benchmark/plan_lsm_linux.py [lsm|sbm|threads]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import benchlib
BENCH = os.environ["BENCH"]; SCR = os.environ["SCR"]; NW3B = SCR + "/nw8b"; NW3 = os.environ["NW3"]
STATA = os.environ.get("STATA", "/usr/local/bin/stata-mp"); RSCRIPT = "/usr/bin/Rscript"
NWC = NW3 + "/nwcommands"; PLUS = SCR + "/plus_empty"; S = BENCH + "/scripts/benchmark"
RLIB = os.environ["HOME"] + "/nwtest/Rlib_lsm:" + os.environ["R_LIBS_USER"]
def adopath(tree): return ":".join([NWC, NWC + "/lib", NWC + "/lib/plugins/unix", tree, tree + "/lib", tree + "/lib/plugins/unix"])
def nwlsm(name, net, thr=1):
    return dict(name=name, argv=[STATA, "-b", "do", S + "/lsm_nw.do"],
                env=dict(NET=net, SEED="{seed}", THREADS=str(thr), BENCH=BENCH, BENCH_PLUS=PLUS, NWC=NWC, BENCH_ADOPATH=adopath(NW3B + "/nwlsm"),
                         BENCH_PROCS=os.environ.get("BENCH_PROCS", "")))
def nwsbm(name, net):
    return dict(name=name, argv=[STATA, "-b", "do", S + "/sbm_nw.do"],
                env=dict(NET=net, SEED="{seed}", BENCH=BENCH, BENCH_PLUS=PLUS, NWC=NWC, BENCH_ADOPATH=adopath(NW3B + "/nwsbm"),
                         BENCH_PROCS=os.environ.get("BENCH_PROCS", "")))
def rlsm(name, net):
    return dict(name=name, argv=[RSCRIPT, S + "/lsm_one.R", net, "{seed}", "{out}"], env=dict(BENCH=BENCH, R_LIBS_USER=RLIB))
def rsbm(name, net, impl):
    return dict(name=name, argv=[RSCRIPT, S + "/sbm_one.R", net, "{seed}", "{out}", impl], env=dict(BENCH=BENCH, R_LIBS_USER=RLIB))
def lsm_cells():
    return [dict(cell="lsm_n%d" % n, group="lsm", rank=i, impls=[rlsm("latentnet", "lsm_n%d" % n), nwlsm("nwlsm", "lsm_n%d" % n)])
            for i, n in enumerate((50, 100, 200))]
def thread_cells():
    """nwlsm at n = 200 with threads(1/2/4/8) pinned to that many physical P-cores, and the default threads(0) on all 20 logical processors."""
    ims = [rlsm("latentnet", "lsm_n200")]
    for k, cpus in ((1, "8"), (2, "8,10"), (4, "8,10,12,14"), (8, "0,2,4,6,8,10,12,14")):
        d = nwlsm("nwlsm_t%d" % k, "lsm_n200", k); d["env"]["BENCH_CPUS_ARM"] = cpus; d["env"]["BENCH_PROCS"] = str(k); ims.append(d)
    d = nwlsm("nwlsm_tdefault", "lsm_n200", 0); d["env"]["BENCH_CPUS_ARM"] = "0-19"; d["env"]["BENCH_PROCS"] = ""; ims.append(d)
    return [dict(cell="lsm_n200_threads", group="lsmthr", rank=0, impls=ims)]
def sbm_cells():
    return [dict(cell="sbm_n%d" % n, group="sbm", rank=i,
                 impls=[rsbm("sbm", "sbm_n%d" % n, "sbm"), rsbm("blockmodels", "sbm_n%d" % n, "blockmodels"), nwsbm("nwsbm", "sbm_n%d" % n)])
            for i, n in enumerate((50, 100, 200, 300))]
if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    os.chdir(BENCH + "/logs")
    mr = int(os.environ.get("MAXREPS", "5"))
    if what in ("lsm", "all"): benchlib.run_plan("lsm", lsm_cells(), BENCH + "/timings/runs/final/v110_lsm.csv", SCR + "/work8_lsm", maxreps=mr)
    if what == "threads": benchlib.run_plan("lsmthr", thread_cells(), BENCH + "/timings/runs/final/v110_lsm_threads.csv", SCR + "/work_lsmthr", maxreps=mr)
    if what in ("sbm", "all"): benchlib.run_plan("sbm", sbm_cells(), BENCH + "/timings/runs/final/v110_sbm.csv", SCR + "/work8_sbm", maxreps=mr)

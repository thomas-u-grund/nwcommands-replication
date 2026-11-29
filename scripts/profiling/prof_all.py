"""Function-level profiles (sampling profiler, preloaded) of the R programs and the Stata programs on the benchmark workloads.  Not timing runs.
Usage: source env/env.sh; python3 prof_all.py   -> ../results/prof2/<name>.txt"""
import os, subprocess, glob, concurrent.futures as cf, itertools
B = os.environ["BENCH"]; P = B + "/scripts/profiling"; OUT = B + "/results/prof2"; os.makedirs(OUT, exist_ok=True)
NW3 = os.environ["NW3"]; STATA = os.environ["STATA"]; NWC = NW3 + "/nwcommands"; NW3B = os.environ["SCR"] + "/nw3b"
RLIB = os.environ["HOME"] + "/nwtest/Rlib_lsm:" + os.environ["R_LIBS_USER"]
SH = B + "/scr/mklshim"
def ado(tree): return ":".join([NWC, NWC + "/lib", NWC + "/lib/plugins/unix", tree, tree + "/lib", tree + "/lib/plugins/unix"])
def rjob(name, args, mkl=False):
    pre = P + "/libsampler.so" + (":" + SH + "/libmkl_rt.so.2" if mkl else "")
    env = dict(os.environ, BENCH=B, R_LIBS_USER=RLIB, LD_PRELOAD=pre, OMP_NUM_THREADS="1")
    if mkl: env.update(LD_LIBRARY_PATH=SH, MKL_THREADING_LAYER="SEQUENTIAL", MKL_NUM_THREADS="1")
    return dict(name=name, argv=["Rscript"] + args, env=env, kind="R")
def sjob(name, do, tree, extra):
    env = dict(os.environ, BENCH=B, BENCH_PLUS=os.environ["SCR"] + "/plus_empty", BENCH_PROCS="1", NWC=NWC, BENCH_ADOPATH=ado(tree), LD_PRELOAD=P + "/libsampler.so", **extra)
    return dict(name=name, argv=[STATA, "-b", "do", P + "/" + do], env=env, kind="S")
jobs = [rjob("R_ergm_B6", [P + "/prof_ergm.R", "B6", "1", "2"]), rjob("R_ergm_Lazega", [P + "/prof_ergm.R", "Lazega", "1", "2"]),
        rjob("R_goldfish_C1_e5000_n20", [P + "/prof_goldfish.R", "e5000_n20", "C1", "default_c", "3"]),
        rjob("R_latentnet_n100", [P + "/prof_latentnet.R", "lsm_n100", "2"]),
        rjob("R_sbm_n200", [P + "/prof_sbm.R", "sbm_n200", "30", "sbm"]), rjob("R_sbm_n200_MKL", [P + "/prof_sbm.R", "sbm_n200", "30", "sbm"], True),
        rjob("R_blockmodels_n200", [P + "/prof_sbm.R", "sbm_n200", "30", "blockmodels"]),
        sjob("S_nwergm_B6", "prof_nwergm.do", NW3 + "/nwergm", dict(MODEL="B6", REPS="8", SEED="1", OUT="/tmp/x", EXTRA="")),
        sjob("S_nwergm_Lazega", "prof_nwergm.do", NW3 + "/nwergm", dict(MODEL="Lazega", REPS="7", SEED="1", OUT="/tmp/x", EXTRA="")),
        sjob("S_nwdynam_C1_e5000_n20", "prof_nwdynam.do", NW3 + "/nwdynam", dict(SIZE="e5000_n20", SET="C1", OUT="/tmp/x", REPS="150")),
        sjob("S_nwdynam_C1_e20000_n100", "prof_nwdynam.do", NW3 + "/nwdynam", dict(SIZE="e20000_n100", SET="C1", OUT="/tmp/x", REPS="60")),
        sjob("S_nwlsm_n100", "prof_nwlsm.do", NW3B + "/nwlsm", dict(NET="lsm_n100", THREADS="1", OUT="/tmp/x", REPS="8", SEED="1")),
        sjob("S_nwsbm_n200", "prof_nwsbm.do", NW3B + "/nwsbm", dict(NET="sbm_n200", OUT="/tmp/x", REPS="60", SEED="1"))]
CORES = [4, 6, 12, 14, 0, 2]
def run(j, core):
    pre = "/tmp/prof2_" + j["name"]
    for f in glob.glob(pre + ".*.pcs"): os.remove(f)
    env = dict(j["env"], PROF_OUT=pre)
    wd = B + "/logs" if j["kind"] == "S" else B
    subprocess.run(["taskset", "-c", str(core), "timeout", "900"] + j["argv"], env=env, cwd=wd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    fs = sorted(glob.glob(pre + ".*.pcs"), key=os.path.getsize, reverse=True)
    if not fs: return j["name"] + ": no samples"
    want = "ergm.so,network.so,statnet.common.so,goldfish.so,latentnet.so,sbm.so,blockmodels.so,libblas,libmkl,libRblas,libR.so,ergm_mcmc,dynam_sim,lsm_sim,sbm_vem"
    r = subprocess.run(["python3", P + "/resolve.py", fs[0], "18"], env=dict(os.environ, WANT=want), capture_output=True, text=True).stdout
    open(OUT + "/" + j["name"] + ".txt", "w").write(r); return j["name"] + ": ok"
for w in range(0, len(jobs), len(CORES)):
    wave = jobs[w:w + len(CORES)]
    with cf.ThreadPoolExecutor(len(CORES)) as ex:
        for r in ex.map(lambda t: run(t[1], CORES[t[0]]), enumerate(wave)): print(r, flush=True)
print("done")

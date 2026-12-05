"""nwrem 1.7.3 (core 3.43.1) against relevent 1.2.1 (rem.dyad, hessian TRUE and FALSE).  Same design as plan_rem.py.
Run: source ~/nwtest/more/env.sh; python3 plan_rem173.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/benchmark")
import benchlib
BENCH = os.environ["BENCH"]; SCR = BENCH + "/scr"
STATA = "/usr/local/bin/stata-mp"; RSCRIPT = "/usr/bin/Rscript"
NWC = BENCH + "/trees/nwcommands"; TREE = BENCH + "/trees/nwrem"; PLUS = SCR + "/plus_empty"; S = BENCH + "/scripts"
os.makedirs(PLUS, exist_ok=True)
SIZES = ["e200", "e1000", "e5000_n20", "e5000", "e5000_n100", "e20000"]
SETS = ["S1_nodsnd_nidrec", "S2_degree4", "S3_degree4_inertia", "S4_recency", "S5_covariates"]
def nw(size, st):
    return dict(name="nwrem", argv=[STATA, "-b", "do", S + "/rem_nw.do"],
                env=dict(SIZE=size, SET=st, SEED="{seed}", BENCH=BENCH, BENCH_PLUS=PLUS, NWC=NWC, BENCH_PROCS="1",
                         BENCH_ADOPATH=":".join([NWC, NWC + "/lib", NWC + "/lib/plugins/unix", TREE, TREE + "/lib", TREE + "/lib/plugins/unix"])))
def rr(name, size, st, hess):
    return dict(name=name, argv=[RSCRIPT, S + "/rem_one.R", size, st, hess, "{out}"], env=dict(BENCH=BENCH, R_LIBS_USER=os.environ["R_LIBS_USER"]))
def cells():
    out = []
    for st in SETS:
        for i, sz in enumerate(SIZES):
            out.append(dict(cell=st + "_" + sz, group="rem_" + st, rank=i,
                            impls=[rr("relevent_hessT", sz, st, "TRUE"), rr("relevent_hessF", sz, st, "FALSE"), nw(sz, st)]))
    return out
if __name__ == "__main__":
    os.chdir(BENCH + "/logs")
    benchlib.run_plan("rem", cells(), BENCH + "/raw/rem173.csv", SCR + "/work_rem173", maxreps=5)

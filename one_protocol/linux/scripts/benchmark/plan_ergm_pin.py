"""nwergm (current main) against ergm 4.12.0 on the eight models of the nwergm article.  Arms: default settings; both without the
log-likelihood evaluation (nwergm nologlik, ergm eval.loglik = FALSE) to separate the estimation from the bridge-sampling step.
Run: source env/env.sh; python3 scripts/benchmark/plan_ergm_linux.py [MODELS]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import benchlib
BENCH = os.environ["BENCH"]; SCR = os.environ["SCR"]; NW3 = os.environ["NW3"]
STATA = os.environ.get("STATA", "/usr/local/bin/stata-mp"); RSCRIPT = "/usr/bin/Rscript"
NWC = NW3 + "/nwcommands"; PLUS = SCR + "/plus_empty"; S = BENCH + "/scripts/benchmark"; TREE = NW3 + "/nwergm"
MODELS = os.environ.get("ERGM_MODELS", "B1 B2 B3 B4 B5 B6 Lazega Mesa").replace(",", " ").split()
ADOPATH = ":".join([NWC, NWC + "/lib", NWC + "/lib/plugins/unix", TREE, TREE + "/lib", TREE + "/lib/plugins/unix"])
def nw(name, m, extra=""):
    return dict(name=name, argv=[STATA, "-b", "do", S + "/ergm_nw.do"],
                env=dict(MODEL=m, SEED="{seed}", BENCH=BENCH, BENCH_PLUS=PLUS, NWC=NWC, BENCH_ADOPATH=ADOPATH, EXTRA=extra,
                         BENCH_PROCS=os.environ.get("BENCH_PROCS", "")))
def rr(name, m, args=""):
    return dict(name=name, argv=[RSCRIPT, S + "/ergm_one.R", m, "{seed}", "{out}"],
                env=dict(BENCH=BENCH, R_LIBS_USER=os.environ["R_LIBS_USER"], ERGM_ARGS=args))
def cells():
    out = []
    for i, m in enumerate(MODELS):
        out.append(dict(cell=m, group="ergm_" + m, rank=i, impls=[rr("ergm", m), nw("nwergm", m)]))
    for i, m in enumerate(MODELS):
        out.append(dict(cell=m + "_noll", group="ergmnoll_" + m, rank=i,
                        impls=[rr("ergm_noll", m, "eval.loglik = FALSE"), nw("nwergm_noll", m, "nologlik")]))
    return out
if __name__ == "__main__":
    os.chdir(BENCH + "/logs")
    benchlib.run_plan("ergm", cells(), BENCH + "/timings/runs/ergm_final/ergm.csv", SCR + "/work9_ergm", maxreps=int(os.environ.get("MAXREPS", "7")))

"""nwsaom (current main) against RSiena, single-thread comparison on Linux.  Run: BENCH=... SCR=... python3 plan_saom_linux.py main|extra"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import benchlib, plan_saom as P
P.NWC = P.SCR + "/nw7/nwcommands"
P.NWS = P.SCR + "/nw7/nwsaom"
P.PLUS = P.SCR + "/plus_empty"
os.makedirs(P.PLUS, exist_ok=True)
def r_impl(name, model, nodes=1):
    return dict(name=name, argv=[P.RSCRIPT, P.S + "/saom_one.R", model, "{seed}", "{out}", str(nodes)],
                env=dict(BENCH=P.BENCH, R_LIBS_USER=os.environ["R_LIBS_USER"]))
P.r_impl = r_impl
_orig = P.stata_impl
def stata_impl(name, model, tree=None, cores=1):
    d = _orig(name, model, tree=tree or P.NWS, cores=cores)
    d["env"]["BENCH_PROCS"] = os.environ.get("BENCH_PROCS", "")
    d["env"]["BENCH_ADOPATH"] = ":".join([P.NWC, P.NWC + "/lib", P.NWC + "/lib/plugins/unix", P.NWS, P.NWS + "/lib", P.NWS + "/lib/plugins/unix"])
    return d
P.stata_impl = stata_impl
_cells = P.cells
def cells_q(models, extra_impls=None):
    out = _cells(models, extra_impls)
    for c in out:
        c["impls"] = [i for i in c["impls"] if i["name"] == "nwsaom"]
        for i in c["impls"]: i["argv"] = [a.replace("saom_one.do", "saom_one_quiet.do") for a in i["argv"]]
    return out
P.cells = cells_q
if __name__ == "__main__":
    what = sys.argv[1]
    os.chdir(P.BENCH + "/logs")
    W = P.SCR + "/work7_saomq"
    models = {"main": P.MAIN, "extra": P.EXTRA}[what]
    raw = P.BENCH + "/timings/runs/final/saom_%s_nwsaom_quiet.csv" % what
    benchlib.run_plan("saom", P.cells(models), raw, W, maxreps=int(os.environ.get("MAXREPS", "7")))

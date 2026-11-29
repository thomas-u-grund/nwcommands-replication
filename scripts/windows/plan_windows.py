"""Windows plans for the six studies (cell lists and settings copied from plan_dynam.py, plan_saom.py/plan_saom_linux.py,
plan_ergm_linux.py, plan_lsm_linux.py; only paths, executables, the adopath separator and plugin dir (windows) differ).
Usage:  python plan_windows.py dynam|saom_main|saom_extra|ergm|lsm|sbm      env: BENCH, BENCH_LANE, BENCH_CPUS, MAXREPS, BENCH_PROCS=1
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import benchlib_win as benchlib

BENCH = os.environ["BENCH"].replace("\\", "/")
ROOT = "C:/Users/<USER>/bench_v339"
NW = ROOT + "/nw"
STATA = "C:/Program Files/StataNow19/StataMP-64.exe"
R46 = os.environ.get("R46") == "1" or os.environ.get("OPTBLAS") == "1"     # second Windows arm: R 4.6.2 + current packages in a private library
OPTBLAS = os.environ.get("OPTBLAS") == "1"     # sbm cells with OpenBLAS 0.3.34 (private copy of R 4.6.2, Rblas.dll replaced), one thread
RSCRIPT = "C:/Users/<USER>/R/R-4.6.2-openblas/bin/Rscript.exe" if OPTBLAS else "C:/Users/<USER>/R/R-4.6.2/bin/Rscript.exe" if R46 else "C:/Program Files/R/R-4.3.0/bin/Rscript.exe"
RLIB = "C:/Users/<USER>/Rlib46" if R46 else os.environ.get("R_LIBS_USER", "C:/Users/<USER>/AppData/Local/R/win-library/4.3")
LANE = os.environ.get("BENCH_LANE", "A")
NWC = NW + "/nwcommands"
PLUS = ROOT + "/scr/plus_empty_" + LANE
os.makedirs(PLUS, exist_ok=True)
S = BENCH + "/scripts"
RAW = BENCH + ("/raw_windows_r46" if R46 else "/raw_windows")
WORK = ROOT + "/scr/work_" + LANE
BP = os.environ.get("BENCH_PROCS", "1")

def adopath(tree):
    # same order as the Linux plans: core, core/lib, core/lib/plugins, tree, tree/lib, tree/lib/plugins (later entries come first)
    return ";".join([NWC, NWC + "/lib", NWC + "/lib/plugins/windows", tree, tree + "/lib", tree + "/lib/plugins/windows"])

def stata(script, tree, **env):
    e = dict(BENCH=BENCH, BENCH_PLUS=PLUS, NWC=NWC, BENCH_ADOPATH=adopath(tree), BENCH_PROCS=BP)
    e.update(env)
    return [STATA, "/e", "do", S + "/" + script], e

def rscript(script, *args, **env):
    e = dict(BENCH=BENCH, R_LIBS_USER=RLIB)
    e.update(env)
    return [RSCRIPT, S + "/" + script] + list(args), e

def impl(name, ae):
    return dict(name=name, argv=ae[0], env=ae[1])

# ---------------- dynam ----------------
SIZES = ["e200_n20", "e1000_n30", "e5000_n20", "e5000_n50", "e5000_n100", "e20000_n100"]
DSETS = "C1,C2,C3,R1i,R2i".split(",")
QSCRIPT = os.environ.get("QUIET") == "1" or R46     # quiet Stata scripts (Windows batch-log printing artefact)
QUIET = os.environ.get("QUIET") == "1"      # QUIET=1: nw* impl only, quiet scripts (first-arm correction run)
def dynam_cells():
    tree = NW + "/nwdynam"; out = []
    for st in DSETS:
        for i, sz in enumerate(SIZES):
            gf = lambda n, eng: impl(n, rscript("dynam_gf.R", sz, st, eng, "{out}"))
            im = [gf("gf_default", "default"), gf("gf_default_c", "default_c"), gf("gf_gather", "gather_compute"),
                  impl("nwdynam", stata("dynam_nw_quiet.do" if QSCRIPT else "dynam_nw.do", tree, SIZE=sz, SET=st))]
            if QUIET: im = [im[-1]]
            out.append(dict(cell=st + "_" + sz, group="dyn_" + st, rank=i, impls=im))
    return out

# ---------------- saom ----------------
MAIN = "N1 N2 N4 N5 N6 N7 U1 U2 C1 C2 C3 R1 R2 R3 S100 S200 S500 T200 R4 R5".split()
EXTRA = "X1 X2 X3 X4 X5 X6 X7 X8".split()
def saom_cells(models):
    tree = NW + "/nwsaom"; out = []
    for i, m in enumerate(models):
        out.append(dict(cell=m, group="saom_" + m, rank=i, impls=[
            impl("RSiena", rscript("saom_one.R", m, "{seed}", "{out}", "1")),
            impl("nwsaom", stata("saom_one_quiet.do" if QSCRIPT else "saom_one.do", tree, MODEL=m, SEED="{seed}", CORES="1"))]))
        if QUIET: out[-1]["impls"] = [out[-1]["impls"][-1]]
    return out

# ---------------- ergm ----------------
EMODELS = "B1 B2 B3 B4 B5 B6 Lazega Mesa".split()
def ergm_cells():
    tree = NW + "/nwergm"; out = []
    nw = lambda n, m, extra="": impl(n, stata("ergm_nw.do", tree, MODEL=m, SEED="{seed}", EXTRA=extra))
    rr = lambda n, m, args="": impl(n, rscript("ergm_one.R", m, "{seed}", "{out}", ERGM_ARGS=args))
    for i, m in enumerate(EMODELS):
        out.append(dict(cell=m, group="ergm_" + m, rank=i, impls=[rr("ergm", m), nw("nwergm", m)]))
    for i, m in enumerate(EMODELS):
        out.append(dict(cell=m + "_noll", group="ergmnoll_" + m, rank=i,
                        impls=[rr("ergm_noll", m, "eval.loglik = FALSE"), nw("nwergm_noll", m, "nologlik")]))
    return out

# ---------------- lsm / sbm ----------------
def lsm_cells():
    tree = NW + "/nwlsm"
    return [dict(cell="lsm_n%d" % n, group="lsm", rank=i, impls=[
        impl("latentnet", rscript("lsm_one.R", "lsm_n%d" % n, "{seed}", "{out}")),
        impl("nwlsm", stata("lsm_nw.do", tree, NET="lsm_n%d" % n, SEED="{seed}", THREADS="1"))])
        for i, n in enumerate((50, 100, 200))]
def sbm_cells():
    tree = NW + "/nwsbm"
    return [dict(cell="sbm_n%d" % n, group="sbm", rank=i, impls=[
        impl("sbm", rscript("sbm_one.R", "sbm_n%d" % n, "{seed}", "{out}", "sbm")),
        impl("blockmodels", rscript("sbm_one.R", "sbm_n%d" % n, "{seed}", "{out}", "blockmodels")),
        impl("nwsbm", stata("sbm_nw.do", tree, NET="sbm_n%d" % n, SEED="{seed}"))])
        for i, n in enumerate((50, 100, 200, 300))]

if __name__ == "__main__":
    what = sys.argv[1]
    os.makedirs(BENCH + "/logs", exist_ok=True); os.makedirs(RAW, exist_ok=True)
    os.chdir(BENCH + "/logs")
    mr = int(os.environ.get("MAXREPS", "5"))
    raw = RAW + "/" + (sys.argv[2] if len(sys.argv) > 2 else what + ".csv")
    cells = {"dynam": dynam_cells, "saom_main": lambda: saom_cells(MAIN), "saom_extra": lambda: saom_cells(EXTRA),
             "ergm": ergm_cells, "lsm": lsm_cells, "sbm": sbm_cells}[what]()
    if os.environ.get("ONLY"):        # smoke tests: restrict to named cells
        keep = os.environ["ONLY"].split(",")
        cells = [c for c in cells if c["cell"] in keep]
    pkg = {"saom_main": "saom", "saom_extra": "saom"}.get(what, what)
    benchlib.run_plan(pkg, cells, raw, WORK + "_" + what, maxreps=mr)

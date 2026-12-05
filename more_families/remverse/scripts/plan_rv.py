"""remverse (remify + remstats + remstimate) on the one-protocol REM cells.  Usage: source env.sh; BENCH_LANE=A BENCH_CPUS=4 python3 plan_rv.py CELL[,CELL...]
Cells = SET_SIZE, e.g. S1_e20000.  Raw rows: ~/nwtest/remverse/raw/rv.csv (one row per fit, failures kept); R libraries: remverse library first."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import benchlib
H = os.path.expanduser("~/nwtest/remverse"); BENCH = os.path.expanduser("~/nwtest/one")
SETS = {"S1": "S1_nodsnd_nidrec", "S2": "S2_degree4", "S4": "S4_recency", "S3": "S3_degree4_inertia", "S5": "S5_covariates"}
SIZES = {"e200": "e200", "e1000": "e1000", "e5000_n20": "e5000_n20", "e5000": "e5000", "e5000_n100": "e5000_n100", "e20000": "e20000"}
want = sys.argv[1].split(",")
cells = []
for w in want:
    s, z = w.split("_", 1)
    cells.append(dict(cell=SETS[s] + "_" + z, group="rv_" + s, rank=list(SIZES).index(z), impls=[dict(name="remverse",
        argv=["/usr/bin/Rscript", H + "/scripts/rv_one.R", z, SETS[s], "{out}"],
        env=dict(BENCH=BENCH, R_LIBS_USER=H + "/Rlib:" + os.environ.get("R_LIBS_USER_BASE", ""), OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1"))]))
os.makedirs(H + "/logs", exist_ok=True); os.chdir(H + "/logs")
benchlib.run_plan("rv", cells, H + "/raw/" + os.environ.get("RV_RAW", "rv.csv"), H + "/work", maxreps=int(os.environ.get("MAXREPS", "5")))

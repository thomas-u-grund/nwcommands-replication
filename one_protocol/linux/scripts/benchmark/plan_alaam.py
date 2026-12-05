"""One protocol, ALAAM: ALAAMEE (SA; EE with 10 runs in one fit; its R-script SEs as a separate row) and nwalaam (SA; EE 10 runs; EE 30 runs, extra).
Usage: source env/env.sh; BENCH_LANE=A BENCH_CPUS=4 python3 plan_alaam.py MODEL[,MODEL...] [sa|ee10|ee30 ...]   -> timings/runs/one/alaam__<models>.csv
Cells: <model>_sa, <model>_ee10, <model>_ee30.  Seeds = repeat number (ALAAMEE EE run r of repeat s uses python seed 1000*s+r)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import benchlib
BENCH = os.environ["BENCH"]; SCR = os.environ["SCR"]; STATA = os.environ.get("STATA", "/usr/local/bin/stata-mp"); A = BENCH + "/scripts/alaam"
models = sys.argv[1].split(","); meths = sys.argv[2].split(",") if len(sys.argv) > 2 else ["sa", "ee10", "ee30"]
def py(name, script, *args):
    return dict(name=name, argv=["python3", "-I" if False else "-u", A + "/" + script] + list(args) + ["{out}"], env=dict(BENCH=BENCH, PYTHONHASHSEED="0", PYTHONDONTWRITEBYTECODE="1"))
def alaamee_fit(name, model, method):
    return dict(name=name, argv=["python3", A + "/alaamee_one.py", model, method, "{seed}", "{out}"], env=dict(BENCH=BENCH, PYTHONHASHSEED="0", PYTHONDONTWRITEBYTECODE="1"))
def alaamee_se(model):
    return dict(name="alaamee_ee10_se", argv=["python3", A + "/alaamee_se.py", model, "{seed}", "{out}"], env=dict(BENCH=BENCH, PYTHONDONTWRITEBYTECODE="1"))
def nw(name, model, method, runs=""):
    return dict(name=name, argv=[STATA, "-b", "do", A + "/alaam_nw_one.do"], env=dict(BENCH=BENCH, MODEL=model, METHOD=method, SEED="{seed}", TREES=SCR + "/trees", RUNS=runs))
cells = []
for i, m in enumerate(models):
    if "sa" in meths: cells.append(dict(cell=m + "_sa", group="alaam", rank=i, impls=[alaamee_fit("alaamee_sa", m, "sa"), nw("nwalaam_sa", m, "sa")]))
    if "ee10" in meths: cells.append(dict(cell=m + "_ee10", group="alaam", rank=i, impls=[alaamee_fit("alaamee_ee10", m, "ee10"), alaamee_se(m), nw("nwalaam_ee10", m, "ee", "10")]))
    if "ee30" in meths: cells.append(dict(cell=m + "_ee30", group="alaam", rank=i, impls=[nw("nwalaam_ee30", m, "ee", "30")]))
os.chdir(BENCH + "/logs")
tag = "_".join(models) + ("" if len(meths) == 3 else "_" + "_".join(meths))
benchlib.run_plan("alaam", cells, os.environ.get("ONE_OUT", BENCH + "/timings/runs/one") + "/alaam__%s.csv" % tag, os.environ.get("ONE_WORK", SCR + "/work_one") + "_alaam", maxreps=int(os.environ.get("MAXREPS", "5")))

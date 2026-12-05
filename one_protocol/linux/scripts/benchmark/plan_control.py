"""Concurrency control: a spread of cells re-run ONE AT A TIME on an otherwise idle machine, same pinning (one P-core, one thread), 3 repeats.
Compared with the same cells of the main run (three lanes at once).  Run: source env/env.sh; BENCH_CPUS=2 BENCH_PROCS=1 python3 scripts/benchmark/plan_control.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import benchlib
BENCH = os.environ["BENCH"]; SCR = os.environ["SCR"]
os.chdir(BENCH + "/logs")
import plan_saom_linux as PS, plan_dynam as PD, plan_ergm_linux as PE, plan_lsm_linux as PL
pick = lambda cells, names: [c for c in cells if c["cell"] in names]
cells = (pick(PS.P.cells(PS.P.MAIN), ["R1", "C1", "S200"]) + pick(PD.cells(), ["C1_e5000_n20", "C3_e5000_n50", "R1i_e5000_n20"]) +
         pick(PE.cells(), ["B4", "Lazega", "B6"]) + pick(PL.lsm_cells(), ["lsm_n100"]) + pick(PL.sbm_cells(), ["sbm_n200"]))
for i, c in enumerate(cells): c["group"] = "ctl_%d" % i
print([c["cell"] for c in cells], flush=True)
benchlib.run_plan("control", cells, BENCH + "/timings/runs/first/control.csv", SCR + "/work_control", maxreps=3)

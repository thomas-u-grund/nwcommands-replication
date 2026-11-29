"""Replacement: the nwsaom part of the concurrency control (C1, R1, S200), re-run alone because plan_saom_linux.py pointed to a missing tree (nw3) in the first control run.
Same protocol as plan_control.py (one at a time, idle machine, one P-core, 3 repeats). Output timings/runs/first/control_saom.csv"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import benchlib
BENCH = os.environ["BENCH"]; SCR = os.environ["SCR"]
os.chdir(BENCH + "/logs")
import plan_saom_linux as PS
pick = lambda cells, names: [c for c in cells if c["cell"] in names]
cells = pick(PS.P.cells(PS.P.MAIN), ["R1", "C1", "S200"])
for i, c in enumerate(cells): c["group"] = "ctl_%d" % i
print([c["cell"] for c in cells], flush=True)
benchlib.run_plan("control_saom", cells, BENCH + "/timings/runs/first/control_saom.csv", SCR + "/work_control", maxreps=3)

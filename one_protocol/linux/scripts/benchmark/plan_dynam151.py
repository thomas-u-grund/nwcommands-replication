import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plan_dynam as P, benchlib
keep = {"C1","C2","C3","R1i","R2i"}
want = set()
for st in keep:
    for sz in ("e5000_n50", "e5000_n100"): want.add(st + "_" + sz)
want |= {"C3_e20000_n100", "R1i_e20000_n100"}
cells = [c for c in P.cells() if c["cell"] in want]
print(len(cells), "cells", flush=True)
os.chdir(P.BENCH + "/logs")
benchlib.run_plan("dynam", cells, P.BENCH + "/timings/runs/first/dynam_v151.csv", P.SCR + "/work_dynam151")

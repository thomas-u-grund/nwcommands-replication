import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plan_dynam as P, benchlib
want = set()
for st in ("C1","C2","C3","R1i","R2i"):
    for sz in ("e5000_n50","e5000_n100"): want.add(st+"_"+sz)
want |= {"C3_e20000_n100","R1i_e20000_n100","C1_e200_n20","C1_e1000_n30","C1_e5000_n20","C1_e20000_n100"}
cells = []
for c in P.cells():
    if c["cell"] in want:
        c = dict(c); c["impls"] = [i for i in c["impls"] if i["name"] == "nwdynam"]; cells.append(c)
print(len(cells), "cells", [len(c["impls"]) for c in cells][:3], flush=True)
os.chdir(P.BENCH + "/logs")
benchlib.run_plan("dynam", cells, P.BENCH + "/timings/runs/first/dynam_v180.csv", P.SCR + "/work_dynam180")

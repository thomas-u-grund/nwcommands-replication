"""One protocol, all families.  Usage: source env/env.sh; BENCH_LANE=A BENCH_CPUS=4 python3 plan_one.py FAMILY [CELLFILTER]
FAMILY: ergm | saom_main | saom_extra | dynam | lsm | lsm_threads | sbm | rem
Rules: fresh process per fit after an untimed warm-up in the same process (inside the do/R scripts), timer around the estimation call only, printing suppressed,
one thread pinned to one P-core (BENCH_CPUS), `set processors 1` (BENCH_PROCS=1), 5 repeats (seed = rep), 3600 s limit (benchlib.KILL), no skipping.
Raw rows: timings/runs/one/<family>.csv"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import benchlib
BENCH = os.environ["BENCH"]; SCR = os.environ["SCR"]
fam = sys.argv[1]; flt = sys.argv[2].split(",") if len(sys.argv) > 2 else None
os.chdir(BENCH + "/logs"); TAG = ("__" + "_".join(flt).replace("*", "").replace(",", "_")) if flt else ""
OUT = os.environ.get("ONE_OUT", BENCH + "/timings/runs/one") + "/%s%s.csv" % (fam, TAG); W = os.environ.get("ONE_WORK", SCR + "/work_one") + "_" + fam
mr = int(os.environ.get("MAXREPS", "5"))
def pick(cells):
    return [c for c in cells if not flt or any(c["cell"] == f or (f.endswith("*") and c["cell"].startswith(f[:-1])) for f in flt)]
if fam == "ergm":
    import plan_ergm_pin as P
    cells = P.cells()
elif fam in ("saom_main", "saom_extra"):
    import plan_saom_f2 as PS
    P = PS.P
    _cells = P.cells
    def cells_q(models, extra_impls=None):
        out = _cells(models, extra_impls)
        for c in out:
            for i in c["impls"]:
                i["argv"] = [a.replace("saom_one.do", "saom_one_quiet.do") for a in i["argv"]]
        return out
    cells = cells_q({"saom_main": P.MAIN, "saom_extra": P.EXTRA}[fam])
elif fam == "dynam":
    import plan_dynam_f2 as PD, plan_dynam_f2q as PQ
    cells = PD.cells()
    for c in cells:
        c["impls"] = [i for i in c["impls"] if i["name"] != "nwdynam"] + [i for i in PQ.cells()[0]["impls"][:0]]
    qmap = {c["cell"]: c for c in PQ.cells()}
    for c in cells: c["impls"] = c["impls"] + qmap[c["cell"]]["impls"]
elif fam in ("lsm", "lsm_threads", "sbm"):
    import plan_lsm_f2 as PL, plan_sbm_f3 as PB
    cells = {"lsm": PL.lsm_cells, "lsm_threads": PL.thread_cells, "sbm": PB.sbm_cells}[fam]()
elif fam == "rem":
    import plan_rem as PR
    cells = PR.cells()
else:
    raise SystemExit("unknown family " + fam)
benchlib.run_plan(fam, pick(cells), OUT, W, maxreps=mr)

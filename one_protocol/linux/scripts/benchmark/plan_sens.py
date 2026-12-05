"""One protocol, sensitivity runs. Usage: source env/env.sh; BENCH_LANE=A BENCH_CPUS=4 python3 plan_sens.py gfcache|blas|control
gfcache: goldfish 1.6.12 default_c, C1_e20000_n100, preprocessing reuse (scripts/checks/gf_cache.R), 5 repeats.
blas: the seven R fits with reference BLAS and with MKL preloaded (sequential, 1 thread), 5 repeats (as blas.py but through the benchlib driver).
control: concurrency control: spread of cells re-run ONE AT A TIME on the idle machine (as plan_control.py), 5 repeats."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import benchlib
BENCH = os.environ["BENCH"]; SCR = os.environ["SCR"]; fam = sys.argv[1]; RSCRIPT = "/usr/bin/Rscript"; S = BENCH + "/scripts/benchmark"
RL = os.environ["HOME"] + "/nwtest/Rlib_lsm:" + os.environ["R_LIBS_USER"]
os.chdir(BENCH + "/logs"); OUT = BENCH + "/timings/runs/one/sens_%s.csv" % fam; W = SCR + "/work_one_sens_" + fam
if fam == "gfcache":
    cells = [dict(cell="C1_e20000_n100", group="gfcache", rank=0, impls=[dict(name="gf_cache_default_c", argv=[RSCRIPT, BENCH + "/scripts/checks/gf_cache.R", "e20000_n100", "{out}", "default_c"],
             env=dict(BENCH=BENCH, R_LIBS_USER=os.environ["R_LIBS_USER"]))])]
elif fam == "blas":
    SH = SCR + "/mklshim"
    specs = [("ergm_B4", [RSCRIPT, S + "/ergm_one.R", "B4", "{seed}", "{out}"]), ("ergm_Lazega", [RSCRIPT, S + "/ergm_one.R", "Lazega", "{seed}", "{out}"]),
             ("RSiena_C1", [RSCRIPT, S + "/saom_one.R", "C1", "{seed}", "{out}", "1"]), ("goldfish_default_c_C1_e5000_n20", [RSCRIPT, S + "/dynam_gf.R", "e5000_n20", "C1", "default_c", "{out}"]),
             ("latentnet_n100", [RSCRIPT, S + "/lsm_one.R", "lsm_n100", "{seed}", "{out}"]), ("sbm_n200", [RSCRIPT, S + "/sbm_one.R", "sbm_n200", "{seed}", "{out}", "sbm"]),
             ("blockmodels_n200", [RSCRIPT, S + "/sbm_one.R", "sbm_n200", "{seed}", "{out}", "blockmodels"])]
    cells = []
    for i, (n, argv) in enumerate(specs):
        base = dict(BENCH=BENCH, R_LIBS_USER=RL)
        cells.append(dict(cell=n, group="blas", rank=i, impls=[dict(name="reference", argv=argv, env=base),
                          dict(name="mkl", argv=argv, env=dict(base, LD_PRELOAD=SH + "/libmkl_rt.so.2", LD_LIBRARY_PATH=SH, MKL_THREADING_LAYER="SEQUENTIAL", MKL_NUM_THREADS="1"))]))
elif fam == "control":
    import plan_saom_f2 as PS, plan_dynam_f2q as PD, plan_ergm_pin as PE, plan_lsm_f2 as PL, plan_sbm_f3 as PB
    pick = lambda cs, names: [c for c in cs if c["cell"] in names]
    cells = (pick(PS.P.cells(PS.P.MAIN), ["R1", "C1", "S200"]) + pick(PD.cells(), ["C1_e5000_n20", "C3_e5000_n50", "R1i_e5000_n20"]) +
             pick(PE.cells(), ["B4", "Lazega", "B6"]) + pick(PL.lsm_cells(), ["lsm_n100"]) + pick(PB.sbm_cells(), ["sbm_n200"]))
    for c in cells:
        for i in c["impls"]: i["argv"] = [a.replace("saom_one.do", "saom_one_quiet.do") for a in i["argv"]]
    for i, c in enumerate(cells): c["group"] = "ctl_%d" % i
else: raise SystemExit("unknown")
benchlib.run_plan(fam, cells, OUT, W, maxreps=int(os.environ.get("MAXREPS", "5")))

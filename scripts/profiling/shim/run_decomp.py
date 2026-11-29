import os, subprocess, sys, statistics as st
B = os.environ.get("BENCH") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); S = os.environ.get("SCR", B + "/scr"); SH = B + "/scripts/profiling/shim"; NWC = S + "/nw7/nwcommands"
TREES = {"nwergm": S + "/nw6/nwergm", "nwsaom": S + "/nw7/nwsaom", "nwdynam": S + "/nw7/nwdynam", "nwlsm": S + "/nw7b/nwlsm",
         "nwsbm102": S + "/nw7b/nwsbm", "nwsbm110": S + "/nw8b/nwsbm"}
def adopath(t): return ":".join([NWC, NWC + "/lib", NWC + "/lib/plugins/unix", t, t + "/lib", t + "/lib/plugins/unix"])
CELLS = [("ERGM B6", "nwergm", "ergm_nw.do", dict(MODEL="B6", EXTRA="")), ("ERGM Lazega", "nwergm", "ergm_nw.do", dict(MODEL="Lazega", EXTRA="")),
         ("SAOM R1", "nwsaom", "saom_one_quiet.do", dict(MODEL="R1", CORES="1")), ("SAOM N2", "nwsaom", "saom_one_quiet.do", dict(MODEL="N2", CORES="1")),
         ("DyNAM C1_e20000_n100", "nwdynam", "dynam_nw_quiet.do", dict(SIZE="e20000_n100", SET="C1")), ("DyNAM C1_e5000_n50", "nwdynam", "dynam_nw_quiet.do", dict(SIZE="e5000_n50", SET="C1")),
         ("LSM n100", "nwlsm", "lsm_nw.do", dict(NET="lsm_n100", THREADS="1")), ("LSM n200", "nwlsm", "lsm_nw.do", dict(NET="lsm_n200", THREADS="1")),
         ("SBM n200 v1.0.2", "nwsbm102", "sbm_nw.do", dict(NET="sbm_n200")), ("SBM n200 v1.1.0", "nwsbm110", "sbm_nw.do", dict(NET="sbm_n200"))]
only = sys.argv[1:] 
def one(cell, tree, do, extra, seed):
    log = "/tmp/shim_%s_%d.log" % (cell.replace(" ", "_"), seed)
    if os.path.exists(log): os.remove(log)
    env = dict(os.environ, BENCH=B, BENCH_PLUS=S + "/plus_empty", NWC=NWC, BENCH_PROCS="1", BENCH_ADOPATH=adopath(TREES[tree]), SEED=str(seed), SHIM_LOG=log,
               OUT="/tmp/prof_out.tsv", LD_PRELOAD=SH + "/shim.so", **extra)
    subprocess.run(["taskset", "-c", os.environ.get("DECOMP_CPU", "8"), "/usr/local/bin/stata-mp", "-b", "do", SH + "/do/" + do], cwd="/tmp", env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=900)
    L = [l.split() for l in open(log)] if os.path.exists(log) else []
    b = [int(x[2]) for x in L if x[0] == "M" and x[1] == "begin"]; e = [int(x[2]) for x in L if x[0] == "M" and x[1] == "end"]
    if not b or not e: return None
    b, e = b[0], e[0]; calls = [(int(x[2]), int(x[3])) for x in L if x[0] == "C" and int(x[2]) >= b and int(x[3]) <= e]
    if not calls: return None
    tot = (e - b) / 1e9; kern = sum(c - a for a, c in calls) / 1e9; first = (calls[0][0] - b) / 1e9; after = (e - calls[-1][1]) / 1e9
    between = tot - kern - first - after
    return tot, first, kern, between, after, len(calls)
print("%-24s %7s | %7s %7s %7s %7s | calls" % ("cell", "total s", "prep %", "kern %", "betw %", "after %"))
for cell, tree, do, extra in CELLS:
    if only and not any(o in cell for o in only): continue
    R = [r for r in (one(cell, tree, do, extra, s) for s in (1, 2, 3)) if r]
    if not R: print("%-24s FAILED" % cell); continue
    m = [st.median(c) for c in zip(*R)]
    print("%-24s %7.3f | %6.1f%% %6.1f%% %6.1f%% %6.1f%% | %d" % (cell, m[0], 100 * m[1] / m[0], 100 * m[2] / m[0], 100 * m[3] / m[0], 100 * m[4] / m[0], m[5]), flush=True)

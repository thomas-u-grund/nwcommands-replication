"""LD_PRELOAD shim split for nwrem (same shim/method as scripts/profiling/shim in the replication repo; shim_arg.c additionally logs argv[0] of each plugin call).
Usage: BENCH=... python3 run_shim_rem.py CELL[,CELL...]  (cell = SET:SIZE, e.g. S1_nodsnd_nidrec:e5000_n20)  env DECOMP_CPU (default 8), SEEDS (default 1,2,3)
Writes resultsA/B_shim_rem.csv (appends)."""
import os, subprocess, sys, statistics as st, csv
B = os.environ["BENCH"]; SCR = B + "/scr"; NWC = B + "/trees/nwcommands"; TREE = B + "/trees/nwrem"; PLUS = SCR + "/plus_empty"
CPU = os.environ.get("DECOMP_CPU", "8"); SEEDS = [int(x) for x in os.environ.get("SEEDS", "1,2,3").split(",")]
ado = ":".join([NWC, NWC + "/lib", NWC + "/lib/plugins/unix", TREE, TREE + "/lib", TREE + "/lib/plugins/unix"])
def one(sset, size, seed):
    log = f"{SCR}/shim_{sset}_{size}_{seed}.log"
    if os.path.exists(log): os.remove(log)
    env = dict(os.environ, BENCH=B, BENCH_PLUS=PLUS, NWC=NWC, BENCH_PROCS="1", BENCH_ADOPATH=ado, SIZE=size, SET=sset, SEED=str(seed), SHIM_LOG=log, OUT=f"{SCR}/shim_out.tsv", LD_PRELOAD=B + "/shim/shim_arg.so")
    subprocess.run(["taskset", "-c", CPU, "/usr/local/bin/stata-mp", "-b", "do", B + "/scripts/partA/rem_nw_shim.do"], cwd=SCR, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=900)
    L = [l.split() for l in open(log)]
    b = [int(x[2]) for x in L if x[0] == "M" and x[1] == "begin"][0]; e = [int(x[2]) for x in L if x[0] == "M" and x[1] == "end"][0]
    calls = [(int(x[2]), int(x[3]), x[4]) for x in L if x[0] == "C" and int(x[2]) >= b and int(x[3]) <= e]
    tot = (e - b) / 1e9; kern = sum(c - a for a, c, _ in calls) / 1e9; first = (calls[0][0] - b) / 1e9; after = (e - calls[-1][1]) / 1e9
    ev = [c for c in calls if c[2] == "20"]
    return dict(total=tot, before_first=first, inside=kern, between=tot - kern - first - after, after_last=after, calls=len(calls), eval_calls=len(ev), eval_mean_ms=sum(c - a for a, c, _ in ev) / max(1, len(ev)) / 1e6, codes="/".join(f"{k}:{sum(1 for c in calls if c[2]==k)}" for k in sorted({c[2] for c in calls})))
out = f"{B}/resultsA/B_shim_rem.csv"; new = not os.path.exists(out)
f = open(out, "a", newline=""); w = None
for cell in sys.argv[1].split(","):
    sset, size = cell.split(":")
    R = [one(sset, size, s) for s in SEEDS]
    m = {k: (st.median(r[k] for r in R) if k != 'codes' else R[0][k]) for k in R[0]}
    m.update(cell=f"{sset}_{size}", seeds=len(R), totals=" ".join(f"{r['total']:.4f}" for r in R), cpu=CPU)
    for k in ("before_first", "inside", "between", "after_last"): m[k + "_pct"] = 100 * m[k] / m["total"]
    if w is None:
        w = csv.DictWriter(f, list(m)); 
        if new: w.writeheader()
    w.writerow(m); f.flush(); print({k: (round(v, 4) if isinstance(v, float) else v) for k, v in m.items()}, flush=True)

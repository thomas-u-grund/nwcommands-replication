"""LD_PRELOAD shim split for nwalaam (shim_arg.so: wraps every plugin stata_call, logs start/end and argv[0]; probe.plugin marks begin/end of the nwalaam command).
Usage: BENCH=... python3 run_shim_alaam.py MODELS(K1,L1,..) METHODS(sa,ee10)  env DECOMP_CPU (default 8), SEEDS (default 1,2,3)
Per fit also records e(repetitions), e(saiter), e(proposals), e(runs_used), e(iterations).  Appends to resultsB/B_shim_alaam.csv (one row per fit) """
import os, subprocess, sys, csv
B = os.environ["BENCH"]; SCR = B + "/scr"; TREES = B + "/trees"; CPU = os.environ.get("DECOMP_CPU", "8"); SEEDS = [int(x) for x in os.environ.get("SEEDS", "1,2,3").split(",")]
os.makedirs(SCR + "/nwa_shim", exist_ok=True); os.makedirs(B + "/resultsB", exist_ok=True)
def one(model, me, seed):
    tag = f"{model}_{me}_{seed}"; log = f"{SCR}/nwa_shim/{tag}.shimlog"; out = f"{SCR}/nwa_shim/{tag}.tsv"
    for p in (log, out):
        if os.path.exists(p): os.remove(p)
    env = dict(os.environ, MODEL=model, METHOD=("sa" if me == "sa" else "ee"), SEED=str(seed), TREES=TREES, RUNS=("" if me == "sa" else me[2:]), OUT=out, SHIM_LOG=log, LD_PRELOAD=B + "/shim/shim_arg.so")
    subprocess.run(["taskset", "-c", CPU, "/usr/local/bin/stata-mp", "-b", "do", B + "/scripts/partA/alaam_nw_shim.do"], cwd=SCR + "/nwa_shim", env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=3000)
    L = [l.split() for l in open(log)]
    b = [int(x[2]) for x in L if x[0] == "M" and x[1] == "begin"][0]; e = [int(x[2]) for x in L if x[0] == "M" and x[1] == "end"][0]
    calls = [(int(x[2]), int(x[3]), x[4]) for x in L if x[0] == "C" and int(x[2]) >= b and int(x[3]) <= e]
    tot = (e - b) / 1e9; kern = sum(c - a for a, c, _ in calls) / 1e9; first = (calls[0][0] - b) / 1e9; after = (e - calls[-1][1]) / 1e9
    d = dict(l.rstrip("\n").split("\t", 1) for l in open(out) if "\t" in l)
    codes = "/".join(f"{k}:{sum(1 for c in calls if c[2]==k)}" for k in sorted({c[2] for c in calls}))
    return dict(model=model, method=me, seed=seed, cpu=CPU, total=f"{tot:.4f}", before_first=f"{first:.4f}", inside=f"{kern:.4f}", between=f"{tot-kern-first-after:.4f}", after_last=f"{after:.4f}",
                before_pct=f"{100*first/tot:.1f}", inside_pct=f"{100*kern/tot:.1f}", between_pct=f"{100*(tot-kern-first-after)/tot:.1f}", after_pct=f"{100*after/tot:.1f}", plugin_calls=len(calls), codes=codes,
                timer_secs=d.get("secs", "").strip(), proposals=d.get("proposals", ""), repetitions=d.get("repetitions", ""), saiter=d.get("saiter", ""), runs_used=d.get("runs_used", ""), iterations=d.get("iterations", ""), acceptance=d.get("acceptance", ""), converged=d.get("converged", ""))
outf = B + "/resultsB/B_shim_alaam.csv"; new = not os.path.exists(outf); f = open(outf, "a", newline=""); w = None
for m in sys.argv[1].split(","):
    for me in sys.argv[2].split(","):
        for s in SEEDS:
            r = one(m, me, s)
            if w is None: w = csv.DictWriter(f, list(r));  (w.writeheader() if new else None)
            w.writerow(r); f.flush(); print(r, flush=True)

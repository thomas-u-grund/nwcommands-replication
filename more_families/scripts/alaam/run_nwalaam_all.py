"""nwalaam fits: sequential, one fresh Stata process per fit, pinned to one P-core. Methods: sa (default), ee10 (runs(10)), ee30 (runs(30), default)."""
import os, sys, csv, time, subprocess
H = os.path.expanduser("~/nwtest/more"); sys.path.insert(0, H + "/scripts/benchmark")
sys.path.insert(0, H + "/scripts"); 
sys.path.insert(0, "/home/USER/nwtest/vcheck/bench/scripts/benchmark")
import benchlib
MODELS = sys.argv[1].split(","); SEEDS = [int(x) for x in sys.argv[2].split(",")]; OUT = H + "/raw/nwalaam.csv"
TREES = H + "/trees"; os.environ["BENCH_CPUS"] = sys.argv[3] if len(sys.argv) > 3 else "8"
F = ["model", "method", "seed", "status", "wall", "secs", "rc", "converged", "names", "ests", "ses", "tratios", "runs_used", "version", "start"]
done = set()
if os.path.exists(OUT):
    for r in csv.DictReader(open(OUT)): done.add((r["model"], r["method"], int(r["seed"])))
new = not os.path.exists(OUT); f = open(OUT, "a", newline=""); w = csv.DictWriter(f, F, extrasaction="ignore")
if new: w.writeheader()
os.makedirs(H + "/scr/nwa", exist_ok=True)
for s in SEEDS:
    for m in MODELS:
        for me in ("sa", "ee10", "ee30"):
            if (m, me, s) in done: continue
            out = f"{H}/scr/nwa/{m}_{me}_{s}.tsv"
            env = dict(MODEL=m, METHOD=("sa" if me == "sa" else "ee"), SEED=str(s), TREES=TREES, RUNS=("" if me == "sa" else me[2:]))
            status, wall = benchlib.run_one(["/usr/local/bin/stata-mp", "-b", "do", H + "/scripts/alaam/alaam_nw.do"], env, out, H + "/logs/nwa", f"{m}_{me}_{s}")
            d = benchlib.parse_out(out)
            w.writerow(dict(model=m, method=me, seed=s, status=status, wall=f"{wall:.1f}", start=time.strftime("%F %T"), **{k: d.get(k, "") for k in ("secs", "rc", "converged", "names", "ests", "ses", "tratios", "runs_used", "version")}))
            f.flush(); print(m, me, s, status, d.get("secs"), d.get("converged"), flush=True)

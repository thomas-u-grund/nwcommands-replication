"""Re-run of all nwrem fits of raw/rem173.csv with the replication repo's hdr.do (BENCH_PROCS=1 -> `set processors 1`). Same cells, same number of repetitions per cell as stored, seed = rep, same pinned core.
Run: source env.sh; BENCH_CPUS=<core> python3 run_rem_procs1.py   -> raw/rem173_procs1.csv"""
import os, sys, csv, time
H = os.environ["BENCH"]; sys.path.insert(0, H + "/scripts/benchmark"); import benchlib
S = H + "/scripts"; NWC = H + "/trees/nwcommands"; TREE = H + "/trees/nwrem"; PLUS = H + "/scr/plus_empty"; OUT = H + "/raw/rem173_procs1.csv"
old = list(csv.DictReader(open(H + "/raw/rem173.csv"))); reps = {}
for r in old:
    if r["impl"] == "nwrem": reps.setdefault(r["cell"], set()).add(int(r["rep"]))
done = set()
if os.path.exists(OUT): done = {(r["cell"], int(r["rep"])) for r in csv.DictReader(open(OUT))}
new = not os.path.exists(OUT); f = open(OUT, "a", newline=""); w = csv.DictWriter(f, ["cell", "rep", "status", "wall", "secs", "converged", "ll", "names", "ests", "ses", "info", "start"]); 
if new: w.writeheader()
os.makedirs(H + "/scr/work_rem173p1", exist_ok=True)
for cell in sorted(reps, key=lambda c: [x["cell"] for x in old].index(c)):
    st, size = cell.split("_e", 1)[0], "e" + cell.split("_e", 1)[1]
    for rep in sorted(reps[cell]):
        if (cell, rep) in done: continue
        out = f"{H}/scr/work_rem173p1/{cell}_{rep}.tsv"
        env = dict(SIZE=size, SET=st, SEED=str(rep), BENCH=H, BENCH_PLUS=PLUS, NWC=NWC, BENCH_PROCS="1", OUT=out,
                   BENCH_ADOPATH=":".join([NWC, NWC + "/lib", NWC + "/lib/plugins/unix", TREE, TREE + "/lib", TREE + "/lib/plugins/unix"]))
        status, wall = benchlib.run_one(["/usr/local/bin/stata-mp", "-b", "do", S + "/partC/rem_nw_p1.do"], env, out, H + "/logs/rem173p1", f"{cell}_{rep}")
        d = benchlib.parse_out(out) if status == "ok" else {}
        w.writerow(dict(cell=cell, rep=rep, status=status, wall=f"{wall:.2f}", start=time.strftime("%F %T"), **{k: d.get(k, "") for k in ("secs", "converged", "ll", "names", "ests", "ses")}, info=d.get("version", ""))); f.flush()
        print(cell, rep, status, d.get("secs"), flush=True)

"""RSiena S500 (paper S14) repeats 2-5 with the 300 s skip rule lifted for this cell; same protocol as timings/paper/saom_main.csv: scripts/benchmark/saom_one.R S500 <seed=rep> <out> 1, one pinned core (BENCH_CPUS), one process at a time.
Writes timings/runs/saom_s14/saom_main_s500.csv (columns as benchlib.FIELDS). Usage: source env/env9.sh; BENCH_CPUS=6 python3 scripts/benchmark/s14_rsiena_s500.py"""
import os, sys, csv, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import benchlib as L
B = os.environ["BENCH"]; os.chdir(B + "/logs"); wd = B + "/scr/work9_s14"; os.makedirs(wd, exist_ok=True)
raw = B + "/timings/runs/saom_s14/saom_main_s500.csv"; new = not os.path.exists(raw)
fh = open(raw, "a", newline=""); w = csv.DictWriter(fh, L.FIELDS)
if new: w.writeheader()
done = {r["rep"] for r in csv.DictReader(open(raw))} if not new else set()
for rep in (2, 3, 4, 5):
    if str(rep) in done: continue
    out = "%s/out_S500_RSiena_%d.tsv" % (wd, rep)
    argv = ["Rscript", B + "/scripts/benchmark/saom_one.R", "S500", str(rep), out, "1"]
    env = dict(BENCH=B, R_LIBS_USER=os.environ["R_LIBS_USER"])
    for _ in range(30):
        no = L.n_other()
        if no == 0: break
        time.sleep(2)
    l1 = L.load1()
    status, wall = L.run_one(argv, env, out, wd + "/failed", "S500_RSiena_%d" % rep)
    d = L.parse_out(out) if status == "ok" else {}
    if status == "ok" and os.path.exists(out): os.remove(out)
    w.writerow(dict(pkg="saom", cell="S500", group="saom_S500", rank=16, impl="RSiena", rep=rep, status=status, load1=l1, n_other=no, wall="%.2f" % wall,
                    secs=d.get("secs", ""), converged=d.get("converged", ""), iters=d.get("iters", ""), ll=d.get("ll", ""), names=d.get("names", ""),
                    ests=d.get("ests", ""), ses=d.get("ses", ""), info=d.get("version", d.get("info", "")), start=time.strftime("%Y-%m-%d %H:%M:%S"))); fh.flush()
    print("S500 RSiena rep", rep, status, d.get("secs"), flush=True)

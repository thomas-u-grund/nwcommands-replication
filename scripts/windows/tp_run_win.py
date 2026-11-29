"""Windows port of tp_run3.sh: one job at a time, pinned to one logical CPU (inherited by children). Writes results/tp_slope3_windows.csv (+ sidecar txt, stats csv)."""
import os, re, subprocess, sys, time, collections
sys.path.insert(0, r"C:\Users\<USER>\bench_v339\B\scripts")
import benchlib_win as bl
bl.pin_self(os.environ.get("BENCH_CPUS", "8"))
H = r"C:\Users\<USER>\bench_v339\tp3"; NW = "C:/Users/<USER>/bench_v339/nw/"
RS = r"C:\Users\<USER>\R\R-4.6.2\bin\Rscript.exe"; STATA = r"C:\Program Files\StataNow19\StataMP-64.exe"
only = os.environ.get("ONLY"); reps = int(os.environ.get("REPS", "3"))
adopath = ";".join([NW + "nwcommands", NW + "nwcommands/lib", NW + "nwcommands/lib/plugins/windows", NW + "nwergm", NW + "nwergm/lib", NW + "nwergm/lib/plugins/windows"])
models = [("edges", "-3", "edges", "edges"), ("gwesp", "-3,0.5", "edges+gwesp(0.5,fixed=TRUE)", "edges gwesp(.5)"), ("triangle", "-3,0.1", "edges+triangle", "edges triangle")]
if only: models = [m for m in models if m[0] in only.split(",")]
suf = os.environ.get("SUF", "")
csv = H + "/results/tp_slope3_windows%s.csv" % suf; stc = H + "/results/tp_slope3_windows_stats%s.csv" % suf
with open(H + "/results/tp_slope3_windows%s.txt" % suf, "w") as f:
    f.write("command: python scripts/tp_run_win.py (Rscript scripts/ergm_tp_win.R 100 THETA FORMULA; StataMP-64 /e do scripts/ergm_tp3_win.do; one logical CPU (%s) via SetProcessAffinityMask; %d repeats; intervals 2000 and 102000, burn-in 200000, nsim 20, 100 actors, undirected, seed 1)\n" % (os.environ.get("BENCH_CPUS", "8"), reps))
    f.write("versions: nwcommands 3.39.0 (5d520d65), nwergm 1.16.1 (f5e4cef9), ergm 4.12.0, R 4.6.2 (reference BLAS), StataNow 19.5 MP; Windows 11, i7-12700, High performance power plan\n")
    f.write("columns: mode = net (generate() networks), stats (output(stats), as the R side); t2000, t102000 = mean of the two timed calls at that interval (nwergm) or the single call (ergm); us_per_step = 1e6 (t102000 - t2000) / (20 x 100000)\n")
    f.write("stats file: mean simulated statistics per network (20 networks) at each interval; net-mode statistics computed in Mata from the stored networks (gwesp decay 0.5, fixed)\n")
    f.write("start " + time.strftime("%Y-%m-%dT%H:%M:%S") + "\n")
out = open(csv, "w"); out.write("prog,model,rep,mode,t2000,t102000,us_per_step\n")
sto = open(stc, "w"); sto.write("prog,model,rep,mode,interval,stats\n")
env = dict(os.environ, BENCH=H, BENCH_PLUS=H + "/plus", NWC=NW + "nwcommands", BENCH_ADOPATH=adopath, BENCH_PROCS="1", R_LIBS_USER="C:/Users/<USER>/Rlib46")
for label, th, rform, nform in models:
    for rep in range(1, reps + 1):
        r = subprocess.run([RS, H + "/scripts/ergm_tp_win.R", "100", th, rform], capture_output=True, text=True, env=env, cwd=H + "/logs").stdout
        m = re.search(r"^ergm .*times ([0-9.]+) / ([0-9.]+) s", r, re.M); t1, t2 = float(m.group(1)), float(m.group(2))
        out.write("ergm,%s,%d,stats,%.3f,%.3f,%.4f\n" % (label, rep, t1, t2, 1e6 * (t2 - t1) / 2e6)); out.flush()
        for l in r.splitlines():
            if l.startswith("MS ergm"): _, _, I, rest = l.split(" ", 3); sto.write("ergm,%s,%d,stats,%s,%s\n" % (label, rep, I, rest))
        e = dict(env, N="100", THETA=th.replace(",", " "), TERMS=nform)
        lg = H + "/logs/ergm_tp3_win.log"
        if os.path.exists(lg): os.remove(lg)
        subprocess.run([STATA, "/e", "do", H + "/scripts/ergm_tp3_win.do"], env=e, cwd=H + "/logs")
        d = collections.defaultdict(list)
        for l in open(lg):
            m = re.match(r"TP3 (\w+) (\d+)\s+([0-9.]+)", l)
            if m: d[(m.group(1), int(m.group(2)))].append(float(m.group(3)))
        for mode in ("net", "stats"):
            a = sum(d[(mode, 2000)]) / len(d[(mode, 2000)]); b = sum(d[(mode, 102000)]) / len(d[(mode, 102000)])
            out.write("nwergm,%s,%d,%s,%.4f,%.4f,%.4f\n" % (label, rep, mode, a, b, 1e6 * (b - a) / 2e6))
        for mode in ("net", "stats"):
            for I in ("2000", "102000"):
                lg2 = H + "/logs/ergm_tp3_stats.log"
                if os.path.exists(lg2): os.remove(lg2)
                subprocess.run([STATA, "/e", "do", H + "/scripts/ergm_tp3_stats.do"], env=dict(e, MODE=mode, INTERVAL=I), cwd=H + "/logs")
                for l in open(lg2):
                    m = re.match(r"MS (\w+) (\d+) (.*)", l)
                    if m: sto.write("nwergm,%s,%d,%s,%s,%s\n" % (label, rep, m.group(1), m.group(2), m.group(3).strip()))
        out.flush(); sto.flush()
out.close(); sto.close()
with open(H + "/results/tp_slope3_windows%s.txt" % suf, "a") as f: f.write("end " + time.strftime("%Y-%m-%dT%H:%M:%S") + "\n")


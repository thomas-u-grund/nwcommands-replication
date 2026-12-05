"""Summary of timingcheck.sh: times of this run next to the archived times of the benchmark machine for the same cell."""
import csv, os, sys, statistics as st
out, arch = sys.argv[1], sys.argv[2]
def read(p):
    if not os.path.exists(p): return None
    return {l.split("\t", 1)[0]: l.rstrip("\n").split("\t")[1:] for l in open(p) if "\t" in l}
A = [r for r in csv.DictReader(open(arch)) if "Lazega" in r.values() and r["status"] == "ok"]
res = {}
for prog in ("ergm", "nwergm"):
    F = [read(os.path.join(out, "%s_%d" % (prog, s))) for s in range(1, 6)]
    F = [f for f in F if f]
    if len(F) < 5: print("FAIL: only %d of 5 %s fits returned" % (len(F), prog)); sys.exit(1)
    t = [float(f["secs"][0]) for f in F]; a = [float(r["secs"]) for r in A if prog in (r.get("impl"), r.get("program"))]
    res[prog] = (st.median(t), st.median(a))
    print("%-7s this computer: median %6.2f s (fits: %s)   benchmark machine: median %6.2f s (%d fits)   converged here: %d/5"
          % (prog, st.median(t), " ".join("%.2f" % x for x in t), st.median(a), len(a), sum(f["converged"][0] == "1" for f in F)))
    print("        version: %s" % F[0]["version"][0])
print("ratio ergm / nwergm: this computer %.1f, benchmark machine %.1f" % (res["ergm"][0] / res["nwergm"][0], res["ergm"][1] / res["nwergm"][1]))
print("DONE (times and ratio are expected to differ between computers)")

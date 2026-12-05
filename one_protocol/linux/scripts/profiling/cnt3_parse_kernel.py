"""Per-step event counts of the simulate kernel from results/cg4_1160: (long - short) / 2,000,000 steps (20 sims x 100,000 steps). Writes results/cnt3_kernel.csv"""
import glob, os, sys, csv, re, collections
sys.argv = ["x"]
B = os.environ.get("BENCH", os.path.expanduser("~/nwtest/bench_linux"))
def parse(path):
    ev = None; tot = collections.Counter(); skip = False
    for line in open(path, errors="replace"):
        if line.startswith("events:"): ev = line.split()[1:]; continue
        if line.startswith("calls="): skip = True
        elif line and (line[0].isdigit() or line[0] in "+-*"):
            if skip: skip = False; continue
            p = line.split()
            if ev and len(p) >= 2:
                for e, v in zip(ev, p[1:1 + len(ev)]): tot[e] += int(v)
    return ev, tot
def big(prefix):
    fs = [f for f in glob.glob(B + "/results/cg4_1160/%s.*.out" % prefix)]
    return max(fs, key=os.path.getsize)
w = csv.writer(open(B + "/results/cnt3_kernel.csv", "w", newline="")); w.writerow(["program", "spec", "event", "per_step"])
for prog in ("er", "nw"):
    for spec in ("edges", "gwesp", "triangle"):
        ev, a = parse(big("%s_%s_2000" % (prog, spec))); _, b = parse(big("%s_%s_102000" % (prog, spec)))
        for e in ev: w.writerow(["ergm" if prog == "er" else "nwergm", spec, e, "%.3f" % ((b[e] - a[e]) / 2e6)])

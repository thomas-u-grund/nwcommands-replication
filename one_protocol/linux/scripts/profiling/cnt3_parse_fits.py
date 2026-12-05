"""Total events of the complete-fit callgrind runs (results/cg6_1160, largest .out per run). Writes results/cnt3_fits.csv"""
import glob, os, csv, re, collections
B = os.environ.get("BENCH", os.path.expanduser("~/nwtest/bench_linux"))
w = csv.writer(open(B + "/results/cnt3_fits.csv", "w", newline="")); w.writerow(["program", "model", "seed", "event", "total"])
for prog in ("er", "nw"):
    for m in ("B1", "B3"):
        for s in (1, 2, 3):
            fs = glob.glob(B + "/results/cg6_1160/%s_%s_%d.*.out" % (prog, m, s))
            if not fs: continue
            f = max(fs, key=os.path.getsize); ev = None; tot = collections.Counter(); skip = False
            for line in open(f, errors="replace"):
                if line.startswith("events:"): ev = line.split()[1:]
                elif line.startswith("calls="): skip = True
                elif line and (line[0].isdigit() or line[0] in "+-*"):
                    if skip: skip = False; continue
                    p = line.split()
                    if ev and len(p) >= 2:
                        for e, v in zip(ev, p[1:1 + len(ev)]): tot[e] += int(v)
            for e in ev: w.writerow(["ergm" if prog == "er" else "nwergm", m, s, e, tot[e]])

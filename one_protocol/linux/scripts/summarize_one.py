"""Summary of finished families: status counts, median seconds per cell/program, ratio to the old release runs (timings/paper of the 3.39.0 rerun).  Usage: python3 summarize_one.py FAMILYPREFIX..."""
import csv, glob, sys, os, statistics as st, collections
B = os.path.expanduser("~/nwtest/one"); OLD = os.path.expanduser("~/nwlinux_edge/RR2/repo/timings/paper")
oldmap = {"ergm": "ergm", "lsm": "lsm", "sbm": "sbm", "dynam": "dynam", "saom_main": "saom_main", "saom_extra": "saom_extra"}
old = collections.defaultdict(list)
for f in glob.glob(OLD + "/*.csv"):
    for r in csv.DictReader(open(f)):
        if r["status"] == "ok" and r["secs"]: old[(r["cell"], r["impl"])].append(float(r["secs"]))
for pre in sys.argv[1:]:
    rows = [r for f in sorted(glob.glob(f"{B}/timings/runs/one/{pre}*.csv")) for r in csv.DictReader(open(f))]
    cnt = collections.Counter(r["status"] for r in rows); print(f"== {pre}: {len(rows)} rows", dict(cnt))
    g = collections.defaultdict(list)
    for r in rows:
        if r["status"] == "ok" and r["secs"]: g[(r["cell"], r["impl"])].append(float(r["secs"]))
    cells = sorted({k[0] for k in g}, key=lambda c: [x["cell"] for x in rows].index(c))
    for c in cells:
        parts = []
        for (cc, im), v in g.items():
            if cc != c: continue
            o = old.get((cc, im)); parts.append(f"{im} {st.median(v):.3g}s(n{len(v)})" + (f" old-ratio {st.median(v)/st.median(o):.2f}" if o else ""))
        print("  ", c.ljust(24), " | ".join(parts))
    bad = [(r["cell"], r["impl"], r["rep"], r["status"]) for r in rows if r["status"] != "ok"]
    if bad: print("  not ok:", bad[:12])

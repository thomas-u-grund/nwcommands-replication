"""Concurrency check of the paper: cells fitted again one fit at a time on the idle machine (one_protocol/linux/timings/one/sens_control.csv),
against the fits of the same cell, program and seed in the benchmark run, where up to three fits ran at once.  A ratio is the median time of the
benchmark fits divided by the median time of the fits run alone.  Run: python3 -I scripts/checks/concurrency.py"""
import csv, glob, os, statistics as st, collections
D = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "one_protocol/linux/timings/one")
def load(f): return [r for r in csv.DictReader(open(f)) if r["status"] == "ok" and r["secs"] not in ("", "NA")]
ctl = {(r["cell"], r["impl"], r["rep"]): float(r["secs"]) for r in load(D + "/sens_control.csv")}
main = {}
for f in glob.glob(D + "/*.csv"):
    if not os.path.basename(f).startswith(("sens_", "ergm_eq")): main.update({(r["cell"], r["impl"], r["rep"]): float(r["secs"]) for r in load(f)})
g = collections.defaultdict(list)
for k in ctl:
    if k in main: g[k[:2]].append(k)
    else: print("unmatched", k)
rat = {k: st.median(main[x] for x in v) / st.median(ctl[x] for x in v) for k, v in g.items()}
print("combinations", len(rat), "cells", len({k[0] for k in rat}))
for lab, stata in (("reference programs", False), ("Stata programs", True)):
    w = [x for k, x in rat.items() if k[1].startswith("nw") == stata]; print("%s: %d, slower with three at once by median %.1f%% (range %.1f%% to %.1f%%)" % (lab, len(w), 100 * (st.median(w) - 1), 100 * (min(w) - 1), 100 * (max(w) - 1)))
cells = collections.defaultdict(dict)
for (c, i), x in rat.items(): cells[c]["s" if i.startswith("nw") else i] = x
sh = [(abs(v[i] / v["s"] - 1), c, i) for c, v in cells.items() if "s" in v for i in v if i != "s"]
print("shift of the time ratio (reference / Stata): largest %.1f%%" % (100 * max(sh)[0]), max(sh)[1:])

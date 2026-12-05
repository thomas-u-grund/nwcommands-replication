"""Shares of self time (cProfile tottime) of ALAAMEE fits by category + calls per iteration.  Usage: BENCH=... python3 sum_cprof.py -> resultsB/B_alaamee_cprofile.csv
Categories (by file of the function): change = changeStatisticsALAAM*.py (the change-statistic functions themselves); graph = Graph.py/Digraph.py/SparseMatrix.py (neighbour lookups);
sampler = basicALAAMsampler.py (the Python loop of the sampler); estimator = other ALAAMEE files; random = Python random module/_random; numpy = functions in numpy and C methods of ndarray/ufunc/numpy;
io = file writes, print, open; builtin_other = remaining built-in calls (len, range, sum, int ...)."""
import os, sys, pstats, glob, csv, re
B = os.environ["BENCH"]; rows = []
def cat(fn, line, name):
    f = fn.replace("\\", "/")
    if "changeStatistics" in f: return "change"
    if f.endswith(("Graph.py", "Digraph.py", "SparseMatrix.py")): return "graph"
    if f.endswith("basicALAAMsampler.py"): return "sampler"
    if "/ALAAMEE/python/" in f: return "estimator"
    if f.endswith("random.py") or "_random" in name or "random" in name and "method" in name: return "random"
    if "numpy" in f or "numpy" in name or "'numpy" in name or "ndarray" in name or "ufunc" in name or "numpy.ufunc" in name: return "numpy"
    if any(k in name for k in ("write", "print", "open", "flush", "close", "'read'")): return "io"
    return "builtin_other"
for p in sorted(glob.glob(B + "/resultsB/cprof/*.prof")):
    tag = os.path.basename(p)[:-5]; model, meth = tag.split("_")
    s = pstats.Stats(p); tot = s.total_tt; sh = {}; calls = {}
    for (fn, line, name), (cc, nc, tt, ct, callers) in s.stats.items():
        c = cat(fn, line, name); sh[c] = sh.get(c, 0) + tt
        if c == "change": calls[name] = calls.get(name, 0) + nc
    iters = 50000 if meth == "ee" else None
    row = dict(model=model, method=meth, profiled_secs=f"{tot:.1f}")
    for c in ("change", "graph", "sampler", "estimator", "random", "numpy", "io", "builtin_other"): row["pct_" + c] = f"{100*sh.get(c,0)/tot:.1f}"
    allcalls = sum(calls.values()); row["changestat_calls"] = allcalls
    row["changestat_calls_by_function"] = "; ".join(f"{k}:{v}" for k, v in sorted(calls.items(), key=lambda kv: -kv[1])[:6])
    sam = [v for (k, v) in s.stats.items() if k[2] == "basicALAAMsampler"]
    row["sampler_calls"] = sam[0][1] if sam else ""
    row["changestat_calls_per_iteration"] = f"{allcalls/iters:.0f}" if iters else ""
    row["top5_self"] = "; ".join(f"{k[2]}({os.path.basename(k[0])}):{v[2]:.1f}s" for k, v in sorted(s.stats.items(), key=lambda kv: -kv[1][2])[:5])
    rows.append(row); print(row)
if rows:
    w = csv.DictWriter(open(B + "/resultsB/B_alaamee_cprofile.csv", "w", newline=""), list(rows[0])); w.writeheader(); w.writerows(rows)

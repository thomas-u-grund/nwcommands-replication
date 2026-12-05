"""Shares of samples (py-spy, 100 Hz, leaf frame = where the interpreter was) of ALAAMEE fits.  Usage: BENCH=... python3 sum_pyspy.py -> resultsB/B_alaamee_pyspy.csv
Category of a sample by its leaf frame: change = changeStatisticsALAAM*.py; graph = Graph/Digraph/SparseMatrix.py; random = random.py or a sampler line calling random.*;
numpy = a sampler line that calls np.* (time in numpy C code is attributed to the calling Python line); sampler = other lines of basicALAAMsampler.py (loop, indexing, arithmetic);
estimator = other ALAAMEE files; io = file write lines; other = everything else (python stdlib, startup)."""
import os, re, glob, csv
B = os.environ["BENCH"]; SRC = B + "/alaam/ALAAMEE/python/"; rows = []; cache = {}
def line_of(path, n):
    if path not in cache:
        try: cache[path] = open(path).read().splitlines()
        except Exception: cache[path] = []
    L = cache[path]; return L[n-1] if 0 < n <= len(L) else ""
for p in sorted(glob.glob(B + "/resultsB/pyspy/*.raw")):
    tag = os.path.basename(p)[:-4]; model, meth = tag.split("_"); sh = {}; tot = 0; funcs = {}
    for ln in open(p):
        stack, _, cnt = ln.rstrip().rpartition(" "); cnt = int(cnt); leaf = stack.split(";")[-1]
        m = re.match(r"(.*) \((.*):(\d+)\)$", leaf)
        if not m: c = "other"; name = leaf
        else:
            name, f, n = m[1], m[2], int(m[3]); b = os.path.basename(f); txt = line_of(SRC + b, n) if os.path.exists(SRC + b) else ""
            if b.startswith("changeStatistics"): c = "change"
            elif b in ("Graph.py", "Digraph.py", "SparseMatrix.py"): c = "graph"
            elif b == "random.py": c = "random"
            elif b == "basicALAAMsampler.py": c = "random" if "random." in txt else ("numpy" if "np." in txt else "sampler")
            elif os.path.exists(SRC + b): c = "io" if ".write" in txt else "estimator"
            elif b in ("fromnumeric.py", "<__array_function__ internals>", "_methods.py", "numeric.py", "function_base.py") or "array_function" in name or "_wrapreduction" in name: c = "numpy"
            else: c = "other"
        sh[c] = sh.get(c, 0) + cnt; tot += cnt; funcs[(name, os.path.basename(m[2]) if m else "")] = funcs.get((name, os.path.basename(m[2]) if m else ""), 0) + cnt
    r = dict(model=model, method=meth, samples=tot, seconds_sampled=f"{tot/100:.1f}")
    for c in ("change", "graph", "sampler", "random", "numpy", "estimator", "io", "other"): r["pct_" + c] = f"{100*sh.get(c,0)/tot:.1f}"
    r["top_leaf_functions"] = "; ".join(f"{k[0]}({k[1]}):{100*v/tot:.0f}%" for k, v in sorted(funcs.items(), key=lambda kv: -kv[1])[:6])
    rows.append(r); print(r)
if rows:
    w = csv.DictWriter(open(B + "/resultsB/B_alaamee_pyspy.csv", "w", newline=""), list(rows[0])); w.writeheader(); w.writerows(rows)

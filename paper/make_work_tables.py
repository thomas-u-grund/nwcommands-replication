"""Work-and-cost tables for Section 5 (counted work per complete fit and the time per unit of work), from
../results/cnt (callgrind call counts), ../results/lsm_slope.csv and ../timings/paper.  Run: python3 make_work_tables.py"""
import os, re, csv, glob, statistics as st, collections, sys
HERE = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(HERE); OUT = os.path.join(HERE, "tables"); RAW = os.path.join(B, "timings/paper")
sys.path.insert(0, os.path.join(B, "scripts", "profiling")); import cnt_parse as C
def rows(n): return list(csv.DictReader(open(os.path.join(RAW, n + ".csv"))))
def secs(rs, cell, impl, seeds=None):
    return [float(r["secs"]) for r in rs if r["cell"] == cell and r["impl"] == impl and r["status"] == "ok" and r["secs"] not in ("", "NA") and (seeds is None or int(r["rep"]) in seeds)]
def med(v): return st.median(v) if v else None
def f3(x, d=3): return "--" if x is None else (("%.*g" % (d, x)))
def comma(n): return "{:,}".format(int(round(n))).replace(",", "{,}")
CNT = collections.defaultdict(lambda: collections.defaultdict(list))
_cf = os.path.join(B, "results", "cnt_counts.csv")
if os.path.exists(_cf):
    for _r in csv.DictReader(open(_cf)): CNT[(_r["program"], _r["model"])][_r["quantity"]].append(float(_r["count"]))
def cmed(prog, model, q, n=3):
    v = [x for x in CNT[(prog, model)][q] if x > 0]; return med(v) if len(v) >= n else None
def counts(prefix, pats, seeds=(1, 2, 3)):
    out = []
    for s in seeds:
        p = os.path.join(B, "results", "cnt", "%s_%d" % (prefix, s))
        if os.path.exists(p + ".done") and glob.glob(p + ".*.out"): out.append(C.count(p, pats))
    return out
def medcount(cs, pat): v = [c[pat] for c in cs if c[pat] > 0]; return med(v)
def tabular(spec, head, body, name):
    with open(os.path.join(OUT, name + ".tex"), "w") as fh:
        fh.write("\\begin{tabular}{" + spec + "}\n\\hline\n" + head + "\\hline\n")
        for r in body: fh.write(" & ".join(r) + " \\\\\n")
        fh.write("\\hline\n\\end{tabular}\n")
# ---------------- SAOM: simulations and ministeps per complete fit
if CNT:
    sa = rows("saom_main"); body = []
    for old, new, nper in (("N1", "S1", 1), ("N2", "S2", 1), ("S200", "S13", 2), ("R1", "S16", 2)):
        ms_r = cmed("rsiena", old, "ministeps"); ms_n = cmed("nwsaom", old, "ministeps")
        sm_r = cmed("rsiena", old, "simulated_periods"); sm_n = cmed("nwsaom", old, "simulated_periods")
        if None in (ms_r, ms_n, sm_r, sm_n): print("skip", old); continue
        sm_r /= nper; sm_n /= nper
        t_r = med(secs(sa, old, "RSiena", {1, 2, 3})); t_n = med(secs(sa, old, "nwsaom", {1, 2, 3}))
        body.append([new, f3(sm_r / 1e3, 3), f3(sm_n / 1e3, 3), f3(ms_r / 1e6, 3), f3(ms_n / 1e6, 3), "%.2f" % (ms_n / ms_r), "%.3g" % t_r, "%.3g" % t_n,
                     "%.2f" % (t_r / ms_r * 1e6), "%.2f" % (t_n / ms_n * 1e6), "%.1f" % ((t_r / ms_r) / (t_n / ms_n))])
    head = (" & \\multicolumn{2}{c}{simulations (thousands)} & \\multicolumn{3}{c}{ministeps (millions)} & \\multicolumn{2}{c}{fit time (s)} & \\multicolumn{3}{c}{time per ministep ($\\mu$s)} \\\\\n"
            "\\cline{2-3}\\cline{4-6}\\cline{7-8}\\cline{9-11}\nmodel & RSiena & nwsaom & RSiena & nwsaom & ratio & RSiena & nwsaom & RSiena & nwsaom & ratio \\\\\n")
    if body: tabular("L{1.0cm}" + "R{1.1cm}" * 10, head, body, "saom_work")
# ---------------- block models: VEM runs and iterations per complete fit
if CNT:
    sb = rows("sbm"); body = []
    for k, n in enumerate((50, 100, 200, 300), 1):
        net = "sbm_n%d" % n; vals = {}
        for impl in ("sbm", "nwsbm"):
            ru = cmed(impl, net, "vem_runs"); it = cmed(impl, net, "vem_iterations"); tt = med(secs(sb, net, impl, {1, 2, 3}))
            vals[impl] = None if None in (ru, it, tt) else (ru, it, tt)
        if any(v is None for v in vals.values()): continue
        row = ["B%d" % k]
        for impl in ("sbm", "nwsbm"): row.append(comma(vals[impl][0]))
        for impl in ("sbm", "nwsbm"): row.append(comma(vals[impl][1]))
        for impl in ("sbm", "nwsbm"): row.append("%.2f" % (vals[impl][2] / vals[impl][1] * 1e3))
        row.append("%.1f" % ((vals["sbm"][2] / vals["sbm"][1]) / (vals["nwsbm"][2] / vals["nwsbm"][1])))
        body.append(row)
    head = (" & \\multicolumn{2}{c}{VEM runs} & \\multicolumn{2}{c}{VEM iterations} & \\multicolumn{3}{c}{time per iteration (ms)} \\\\\n"
            "\\cline{2-3}\\cline{4-5}\\cline{6-8}\nmodel & R & nwsbm & R & nwsbm & R & nwsbm & ratio \\\\\n")
    if body: tabular("L{1.0cm}" + "R{1.3cm}" * 7, head, body, "sbm_work")
# ---------------- DyNAMs: events and time per event (D1 cells)
dy = rows("dynam"); body = []
for ev, ac in ((200, 20), (1000, 30), (5000, 20), (5000, 50), (5000, 100), (20000, 100)):
    cell = "C1_e%d_n%d" % (ev, ac)
    tot = med(secs(dy, cell, "gf_default_c")); nw = med(secs(dy, cell, "nwdynam"))
    pp = [float(re.search(r"preprocess_only_secs ([0-9.]+)", r["info"]).group(1)) for r in dy if r["cell"] == cell and r["impl"] == "gf_default_c" and "preprocess_only_secs" in r["info"]]
    it = [r["iters"] for r in dy if r["cell"] == cell and r["impl"] == "gf_default_c" and r["iters"] not in ("NA", "")]
    ppm = med(pp)
    body.append(["D1, %s events, %d actors" % (comma(ev), ac), it[0] if it else "--", "%.0f" % (tot / ev * 1e6), "%.0f" % min(100, ppm / tot * 100), "%.0f" % (nw / ev * 1e6), "%.0f" % (tot / nw)])
head = "model & goldfish iterations & goldfish ($\\mu$s per event) & preprocessing (\\% of time) & nwdynam ($\\mu$s per event) & ratio \\\\\n"
tabular("L{4.2cm}R{1.5cm}R{2.0cm}R{2.0cm}R{1.8cm}R{1.2cm}", head, body, "dynam_work")
# ---------------- latent space: fixed cost and cost per 1000 MCMC iterations
sl = os.path.join(B, "results", "lsm_slope.csv")
if os.path.exists(sl):
    d = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in csv.DictReader(open(sl)):
        if r["secs"] not in ("", "None"): d[(r["net"], r["impl"])][int(r["iterations"])].append(float(r["secs"]))
    def fit(net, impl):
        pts = sorted((k, med(v)) for k, v in d[(net, impl)].items())
        if len(pts) < 2: return None
        x = [p[0] / 1000 for p in pts]; y = [p[1] for p in pts]; mx = sum(x) / len(x); my = sum(y) / len(y)
        b = sum((a - mx) * (c - my) for a, c in zip(x, y)) / sum((a - mx) ** 2 for a in x); return my - b * mx, b
    body = []
    for k, net in enumerate(("lsm_n50", "lsm_n100", "lsm_n200"), 1):
        a, b = fit(net, "latentnet"), fit(net, "nwlsm")
        if a and b: body.append(["L%d" % k, "%.2f" % a[0], "%.3f" % a[1], "%.2f" % b[0], "%.3f" % b[1], "%.1f" % (a[0] / b[0]), "%.1f" % (a[1] / b[1])])
    head = (" & \\multicolumn{2}{c}{\\pkg{latentnet}} & \\multicolumn{2}{c}{\\pkg{nwlsm}} & \\multicolumn{2}{c}{ratio} \\\\\n\\cline{2-3}\\cline{4-5}\\cline{6-7}\n"
            "model & fixed (s) & per 1000 it. (s) & fixed (s) & per 1000 it. (s) & fixed & per 1000 it. \\\\\n")
    if body: tabular("L{1.0cm}" + "R{1.5cm}" * 6, head, body, "lsm_work")
print("work tables:", sorted(f for f in os.listdir(OUT) if f.endswith("_work.tex")))

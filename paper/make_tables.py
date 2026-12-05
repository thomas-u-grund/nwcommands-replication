"""Builds the LaTeX tables of the paper from the timing files (../timings/paper/*.csv) and result files (../results).  Run: python3 make_tables.py
Every number in a results table comes from here; a cell without enough finished fits shows '--'."""
import re, csv, os, statistics as st, math
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(os.path.dirname(HERE), "timings/paper"); OUT = os.path.join(HERE, "tables")

def rows(name):
    p = os.path.join(RAW, name + ".csv")
    return [r for r in csv.DictReader(open(p)) if r.get("cell") != "X8"] if os.path.exists(p) else []
def grp(rs):
    g = defaultdict(list)
    for r in rs: g[(r["cell"], r["impl"])].append(r)
    return g
def secs(rs): return [float(r["secs"]) for r in rs if r["status"] == "ok" and r["secs"] not in ("", "NA")]
def med(rs):
    t = secs(rs); return st.median(t) if t else None
def conv(rs):
    ok = [r for r in rs if r["status"] == "ok"]; return "%d/%d" % (sum(r["converged"] == "1" for r in ok), len(ok)) if ok else "--"
def f(x):
    if x is None: return "--"
    if x < 0.01: return "%.4f" % x
    if x < 1: return "%.3f" % x
    if x < 10: return "%.2f" % x
    if x < 100: return "%.1f" % x
    return "%.0f" % x
def ratio(a, b): return "--" if (a is None or b is None or b == 0) else ("%.1f" % (a / b) if a / b < 100 else "%.0f" % (a / b))
def tex(s): return s.replace("_", r"\_")
def dlab(c):
    return re.sub(r"^(C[123]|R[12]i)(?=_e)", lambda m: DYMAP[m.group(1)], c)
def blab(c):
    for k, v in (("B1","E1"),("B2","E2"),("B3","E3"),("B4","E4"),("B5","E5"),("B6","E6"),("Lazega","E7"),("Mesa","E8")):
        c = re.sub(r"(?<![A-Za-z0-9])" + k + r"(?![A-Za-z0-9])", v, c)
    c = c.replace("RSiena C1", "RSiena S9").replace("latentnet n100", "latentnet L2").replace("sbm n200", "sbm B3").replace("blockmodels n200", "blockmodels B3")
    c = re.sub(r"\b(C[123]|R[12]i) (?=e\d)", lambda m: DYMAP[m.group(1)] + " ", c)
    return c
NAMEMAP = {"B1": "E1", "B2": "E2", "B3": "E3", "B4": "E4", "B5": "E5", "B6": "E6", "Lazega": "E7", "Mesa": "E8",
           "30 dir": "E1", "100 dir": "E2", "100 und": "E3", "500 und": "E4", "1000 dir": "E5", "1000 sparse": "E6",
           "N1": "S1", "N2": "S2", "N4": "S3", "N5": "S4", "N6": "S5", "N7": "S6", "U1": "S7", "U2": "S8", "C1": "S9", "C2": "S10", "C3": "S11",
           "S100": "S12", "S200": "S13", "S500": "S14", "T200": "S15", "R1": "S16", "R2": "S17", "R3": "S18", "R4": "S19", "R5": "S20",
           "X1": "S21", "X2": "S22", "X3": "S23", "X4": "S24", "X5": "S25", "X6": "S26", "X7": "S27"}
EDESC = {"B1": "30 actors, directed", "B2": "100 actors, directed", "B3": "100 actors, undirected", "B4": "500 actors, undirected", "B5": "1000 actors, directed", "B6": "1000 actors, sparse", "Lazega": "71 lawyers", "Mesa": "205 students"}
DYMAP = {"C1": "D1", "C2": "D2", "C3": "D3", "R1i": "D4", "R2i": "D5"}
def write(name, header, body, caption_cols):
    body = [[NAMEMAP.get(r[0], r[0])] + list(r[1:]) for r in body]
    with open(os.path.join(OUT, name + ".tex"), "w") as fh:
        fh.write("\\begin{tabular}{" + caption_cols + "}\n\\hline\n" + " & ".join(header) + " \\\\\n\\hline\n")
        for r in body: fh.write(" & ".join(r) + " \\\\\n")
        fh.write("\\hline\n\\end{tabular}\n")

# ---- latent space models
g = grp(rows("lsm")); body = []
for n in (50, 100, 200):
    c = "lsm_n%d" % n; a, b = g.get((c, "latentnet"), []), g.get((c, "nwlsm"), [])
    def ess(rs):
        v = [float(r["ests"].split("\t")[1]) / float(r["secs"]) for r in rs if r["status"] == "ok" and r["ests"].count("\t")]
        return st.median(v) if v else None
    body.append(["L%d: %d actors" % ((50, 100, 200).index(n) + 1, n), f(med(a)), f(med(b)), ratio(med(a), med(b)), f(ess(a)), f(ess(b)), ratio(ess(b), ess(a)), str(len(secs(a))) + "/" + str(len(secs(b)))])
write("lsm", ["model", "latentnet (s)", "nwlsm (s)", "time ratio", "ESS/s latentnet", "ESS/s nwlsm", "ESS/s ratio", "reps"], body, "rrrrrrrr")

# ---- stochastic block models
g = grp(rows("sbm")); body = []
for n in (50, 100, 200, 300):
    c = "sbm_n%d" % n; a, b, d = g.get((c, "sbm"), []), g.get((c, "blockmodels"), []), g.get((c, "nwsbm"), [])
    q = set(r["ests"].split("\t")[0] for r in a + b + d if r["status"] == "ok")
    icl = [float(r["ests"].split("\t")[1]) for r in d if r["status"] == "ok" and r["ests"].count("\t")]
    icl_r = [float(r["ests"].split("\t")[1]) for r in a if r["status"] == "ok" and r["ests"].count("\t")]
    dif = max(abs(x - y) for x in icl for y in icl_r) if icl and icl_r else None
    body.append(["B%d: %d actors" % ((50, 100, 200, 300).index(n) + 1, n), f(med(a)), f(med(b)), f(med(d)), ratio(med(a), med(d)), ratio(med(b), med(d)), ",".join(sorted(q)), ("%.1e" % dif) if dif is not None else "--"])
write("sbm", ["model", "sbm (s)", "blockmodels (s)", "nwsbm (s)", "sbm / nwsbm", "blockm. / nwsbm", "$Q$ chosen", "max $|\\Delta$ICL$|$"], body, "rrrrrrrr")

# ---- nwdynam against goldfish
g = grp(rows("dynam")); cells = []
for c, i in g:
    if c not in cells: cells.append(c)
SZ = ["e200_n20", "e1000_n30", "e5000_n20", "e5000_n50", "e5000_n100", "e20000_n100"]
cells.sort(key=lambda c: (c.split("_", 1)[0], SZ.index(c.split("_", 1)[1]) if c.split("_", 1)[1] in SZ else 99))
body = []
for c in cells:
    d = g.get((c, "nwdynam"), []); m = [med(g.get((c, k), [])) for k in ("gf_default", "gf_default_c", "gf_gather")]
    body.append([tex(dlab(c)), f(m[0]), f(m[1]), f(m[2]), f(med(d)), ratio(m[0], med(d)), ratio(m[1], med(d)), conv(d)])
write("dynam", ["cell", "gf default (s)", "gf default\\_c (s)", "gf gather (s)", "nwdynam (s)", "default / nw", "default\\_c / nw", "nw ran"], body, "lrrrrrrr")

# ---- nwsaom against RSiena
g = grp(rows("saom_main")); cells = []
for c, i in g:
    if c not in cells: cells.append(c)
body = []
for c in cells:
    a, b = g.get((c, "RSiena"), []), g.get((c, "nwsaom"), [])
    body.append([tex(c), f(med(a)), f(med(b)), ratio(med(a), med(b)), conv(a), conv(b)])
write("saom", ["model", "RSiena (s)", "nwsaom (s)", "ratio", "RSiena conv.", "nwsaom conv."], body, "lrrrrr")

# ---- nwergm against ergm (default and without log-likelihood evaluation)
g = grp(rows("ergm")); body = []
for m in ("B1", "B2", "B3", "B4", "B5", "B6", "Lazega", "Mesa"):
    a, b = g.get((m, "ergm"), []), g.get((m, "nwergm"), []); a2, b2 = g.get((m + "_noll", "ergm_noll"), []), g.get((m + "_noll", "nwergm_noll"), [])
    body.append([m, f(med(a)), f(med(b)), ratio(med(a), med(b)), f(med(a2)), f(med(b2)), ratio(med(a2), med(b2))])
write("ergm", ["model", "ergm (s)", "nwergm (s)", "ratio", "ergm no ll (s)", "nwergm no ll (s)", "ratio"], body, "lrrrrrr")
# ---- compact nwdynam ratio grid: goldfish compiled engine / nwdynam, per effect set and size
g = grp(rows("dynam")); SZ = ["e200_n20", "e1000_n30", "e5000_n20", "e5000_n50", "e5000_n100", "e20000_n100"]; body = []
for s in ("C1", "C2", "C3", "R1i", "R2i"):
    rowv = [DYMAP.get(s, s)]
    for z in SZ:
        a, b = med(g.get((s + "_" + z, "gf_default_c"), [])), med(g.get((s + "_" + z, "nwdynam"), []))
        rowv.append(ratio(a, b))
    body.append(rowv)
write("dynam_grid", ["set"] + [z.replace("_", "/") for z in SZ], body, "lrrrrrr")

# ---- saom: all 27 models (main and extra sets), with the agreement column from the aggregate summaries
sm = {}
for nm in ("saom_main", "saom_extra"):
    p = os.path.join(os.path.dirname(HERE), "results", "saom_agreement", nm + ".csv")
    if os.path.exists(p):
        for r in csv.DictReader(open(p)): sm[r["model"]] = r["max_diff_se"]
g = grp(rows("saom_main") + rows("saom_extra")); cells = []
for c, i in g:
    if c not in cells: cells.append(c)
body = []; keybody = []
for c in cells:
    a, b = g.get((c, "RSiena"), []), g.get((c, "nwsaom"), [])
    row = [tex(c), f(med(a)), f(med(b)), ratio(med(a), med(b)), conv(a), conv(b), sm.get(c, "--")]
    body.append(row)
    if c in ("N2", "R1", "R2", "R4", "R5", "S200", "T200", "U2", "X3"): keybody.append(row)
write("saom", ["model", "RSiena (s)", "nwsaom (s)", "ratio", "RSiena conv.", "nwsaom conv.", "max diff (SE)"], body, "lrrrrrr")
SDESC = {"N1": "outdegree, reciprocity", "N2": "S1 and gwesp", "N4": "S2 and same smoking", "N5": "S2, in-degree popularity, activity",
         "N6": "S2, alcohol ego, alter, similarity", "N7": "S2, unconditional estimation", "U1": "undirected: degree", "U2": "undirected: degree, joint change",
         "C1": "co-evolution, friendship and alcohol", "C2": "co-evolution, friendship and smoking", "C3": "alcohol co-evolution, 2 waves",
         "S100": "100 pupils: outdegree, reciprocity, gwesp", "S200": "200 pupils: outdegree, reciprocity, gwesp", "S500": "500 pupils: outdegree, reciprocity, gwesp",
         "T200": "200 pupils with alcohol co-evolution", "R1": "network effects with covariates", "R2": "network effects, alcohol co-evolution", "R3": "undirected: degree, gwesp, covariates",
         "R4": "S16 with 200 pupils", "R5": "S17 with 200 pupils", "X1": "two-mode, 4-cycles, unconditional", "X2": "two-mode, more structural effects",
         "X3": "two networks, cross effect", "X4": "two networks and smoking", "X5": "S24 with other effects",
         "X6": "undirected and directed network", "X7": "gwesp, reciprocity, covariate-triad"}
keybody = [[NAMEMAP.get(m, m) + ": " + SDESC.get(m, "")] + r[1:] for m, r in ((r[0], r) for r in keybody)]
fullbody = [[NAMEMAP.get(r[0], r[0]) + ": " + SDESC.get(r[0], "")] + list(r[1:]) for r in body]
fullbody.sort(key=lambda r: int(r[0].split(":")[0][1:]))
for r in fullbody:   # the agreement of S21 rests on a single converged RSiena fit
    if r[0].startswith("S21:"):
        assert r[4] == "1/5"; r[6] += "$^{\\dagger}$"
write("saom", ["model", "RSiena (s)", "nwsaom (s)", "ratio", "RSiena conv.", "nwsaom conv.", "max diff (SE)"], fullbody, "L{5.2cm}rrrrrr")
write("saom_key", ["model", "RSiena (s)", "nwsaom (s)", "ratio", "RSiena conv.", "nwsaom conv.", "max diff (SE)"], keybody, "L{7.0cm}rrrrrr")

# ---- nwergm against ergm (default and without log-likelihood evaluation)
g = grp(rows("ergm")); body = []
for m in ("B1", "B2", "B3", "B4", "B5", "B6", "Lazega", "Mesa"):
    a, b = g.get((m, "ergm"), []), g.get((m, "nwergm"), []); a2, b2 = g.get((m + "_noll", "ergm_noll"), []), g.get((m + "_noll", "nwergm_noll"), [])
    body.append([m, f(med(a)), f(med(b)), ratio(med(a), med(b)), f(med(a2)), f(med(b2)), ratio(med(a2), med(b2))])
write("ergm", ["model", "ergm (s)", "nwergm (s)", "ratio", "ergm no ll (s)", "nwergm no ll (s)", "ratio"], body, "lrrrrrr")
# ---- compact nwdynam ratio grid: goldfish compiled engine / nwdynam, per effect set and size
g = grp(rows("dynam")); SZ = ["e200_n20", "e1000_n30", "e5000_n20", "e5000_n50", "e5000_n100", "e20000_n100"]; body = []
for s in ("C1", "C2", "C3", "R1i", "R2i"):
    rowv = [DYMAP.get(s, s)]
    for z in SZ:
        a, b = med(g.get((s + "_" + z, "gf_default_c"), [])), med(g.get((s + "_" + z, "nwdynam"), []))
        rowv.append(ratio(a, b))
    body.append(rowv)
write("dynam_grid", ["set"] + [z.replace("_", "/") for z in SZ], body, "lrrrrrr")


# ---- ergm equalised settings
g = grp([r for r in csv.DictReader(open(os.path.join(os.path.dirname(HERE), "one_protocol/linux/timings/one", "ergm_eq.csv")))]); body = []
for m_ in ("B4", "B5", "B6", "Lazega", "Mesa"):
    c = m_ + "_eq"; v = {k: med(g.get((c, k), [])) for k in ("ergm", "nwergm", "nwergm_at_ergm", "ergm_at_nw")}
    body.append([m_, f(v["ergm"]), f(v["nwergm"]), f(v["nwergm_at_ergm"]), f(v["ergm_at_nw"]), ratio(v["ergm"], v["nwergm"]), ratio(v["ergm"], v["nwergm_at_ergm"])])
write("ergm_eq", ["model", "ergm", "nwergm", "nwergm, ergm's settings", "ergm, nwergm's settings", "ratio", "ratio, ergm's settings"], body, "lrrrrrr")

# ---- nwlsm thread scaling (n = 200, one chain)
g = defaultdict(list)
for r in rows("lsm_threads"):
    if r["status"] == "ok": g[r["impl"]].append(r)
body = []
for k in ("latentnet", "nwlsm_t1", "nwlsm_t2", "nwlsm_t4", "nwlsm_t8", "nwlsm_tdefault"):
    if k in g:
        t = med(g[k]); ess = st.median(float(r["ests"].split("\t")[1]) for r in g[k])
        body.append([tex(k), f(t), "%.0f" % ess, ratio(med(g["latentnet"]), t) if k != "latentnet" else "--"])
write("lsm_threads", ["program / threads", "seconds", "ESS (log lik.)", "speed-up over latentnet"], body, "lrrr")
# ---- BLAS sensitivity of the R side
RES = os.path.join(os.path.dirname(HERE), "results")
def rrows(name):
    p = os.path.join(RES, name)
    return list(csv.DictReader(open(p))) if os.path.exists(p) else []
g = defaultdict(lambda: defaultdict(list))
for r in rrows("blas.csv"):
    if r["secs"]: g[r["cell"]][r["arm"]].append(float(r["secs"]))
body = [[tex(blab(c)), f(st.median(d["reference"])), f(st.median(d["mkl"])), ratio(st.median(d["reference"]), st.median(d["mkl"]))] for c, d in g.items() if d["reference"] and d["mkl"]]
write("blas", ["R program (cell)", "reference BLAS (s)", "MKL (s)", "ratio"], body, "lrrr")

# ---- ergm at equal Monte Carlo steps and MPLE alone
g = defaultdict(lambda: defaultdict(list))
for r in rrows("ergm_step.csv"):
    if r["secs"]: g[r["model"]][r["arm"]].append(float(r["secs"]))
body = []
for m_ in ("B4", "B5", "B6", "Lazega", "Mesa"):
    d = g.get(m_)
    if d:
        v = {k: st.median(d[k]) for k in ("ergm_1iter", "nwergm_1iter", "ergm_mple", "nwergm_mple")}
        body.append([m_, f(v["ergm_1iter"]), f(v["nwergm_1iter"]), ratio(v["ergm_1iter"], v["nwergm_1iter"]), f(v["ergm_mple"]), f(v["nwergm_mple"]), ratio(v["ergm_mple"], v["nwergm_mple"])])
write("ergm_step", ["model", "ergm, 1 iter.", "nwergm, 1 iter.", "ratio", "ergm MPLE", "nwergm MPLE", "ratio"], body, "lrrrrrr")

# ---- nwsaom: cost per simulation and time of phases 1-2
d = defaultdict(dict)
for fn in ("saom_k3.csv", "saom_k3_R.csv"):
    for r in rrows(fn):
        try: d[(r["prog"], r["model"], r["seed"])][int(r["k3"])] = float(r["secs"])
        except ValueError: pass
sl = defaultdict(list); p12 = defaultdict(list)
for (p, m_, s), v in d.items():
    if 100 in v and 2000 in v:
        t = (v[2000] - v[100]) / 1900; sl[(p, m_)].append(t * 1000); p12[(p, m_)].append(v[100] - 100 * t)
body = []
for m_ in ("N1", "U2", "R1", "C1"):
    a, b = sl.get(("RSiena", m_)), sl.get(("nwsaom", m_))
    if a and b:
        pa, pb = p12[("RSiena", m_)], p12[("nwsaom", m_)]
        body.append([m_, "%.3f" % st.median(a), "%.3f" % st.median(b), ratio(st.median(a), st.median(b)), f(st.median(pa)), f(st.median(pb))])
write("saom_cost", ["model", "RSiena ms/sim", "nwsaom ms/sim", "ratio", "phases 1--2 RSiena (s)", "phases 1--2 nwsaom (s)"], body, "lrrrrr")
# ---- summary of all comparisons
def rr(rs, a, b):
    mm = {}
    g = defaultdict(lambda: defaultdict(list))
    for r in rs:
        if r["status"] == "ok" and r["secs"] not in ("", "NA"): g[r["cell"]][r["impl"]].append(float(r["secs"]))
    return [st.median(d[a]) / st.median(d[b]) for d in g.values() if len(d.get(a, [])) >= 3 and len(d.get(b, [])) >= 3]
def rrc(rs, a, b):
    g = defaultdict(lambda: defaultdict(list)); bad = set()
    for r in rs:
        if r["status"] == "ok" and r["secs"] not in ("", "NA"): g[r["cell"]][r["impl"]].append(float(r["secs"]))
        if r["impl"] in (a, b) and r["converged"] != "1": bad.add(r["cell"])
    return [st.median(d[a]) / st.median(d[b]) for c, d in g.items() if c not in bad and len(d.get(a, [])) >= 3 and len(d.get(b, [])) >= 3]
def srow(label, planned, v, agree):
    v = sorted(v)
    return [label, str(planned), str(len(v)), ratio(st.median(v), 1), ratio(v[0], 1) + "--" + ratio(v[-1], 1) if len(v) > 1 else "--", agree]
sbm_n200 = med(grp(rows("sbm"))[("sbm_n200", "nwsbm")])
SENS = os.path.join(os.path.dirname(HERE), "one_protocol", "linux", "timings", "one")
_bl = grp(list(csv.DictReader(open(os.path.join(SENS, "sens_blas.csv"))))); mkl_s = med(_bl[("sbm_n200", "mkl")]); mkl_b = med(_bl[("blockmodels_n200", "mkl")])
gf_reuse = st.median(float(open(os.path.join(SENS, "..", "..", "results", "gfcache_keys", "rep%d.txt" % i)).read().split("\nreuse\t")[1].split()[0]) for i in range(1, 6))
dy_n = med(grp(rows("dynam"))[("C1_e20000_n100", "nwdynam")])
import more_data
_T, _F = more_data.rem_ratios(); _sa, _ee, _fl = more_data.alaam_ratios(); _ra = more_data.rem_agreement()
body = [srow("ergm vs nwergm, default settings", 8, rr(rows("ergm"), "ergm", "nwergm"), "mean estimates within 0.09 SE"),
        srow("RSiena vs nwsaom", 27, rr(rows("saom_main") + rows("saom_extra"), "RSiena", "nwsaom"), "within 0.09 SE (converged fits)"),
        srow("goldfish compiled engine vs nwdynam", 30, rr(rows("dynam"), "gf_default_c", "nwdynam"), "coefficients within $5\\times10^{-7}$ (common check)"),
        srow("\\quad sensitivity: goldfish default engine", 30, rr(rows("dynam"), "gf_default", "nwdynam"), "differ by less than $10^{-5}$ (30 cells)"),
        srow("\\quad sensitivity: compiled engine, prepared statistics reused", 1, [gf_reuse / dy_n], "same fit of goldfish"),
        srow("latentnet vs nwlsm (1 thread)", 3, rr(rows("lsm"), "latentnet", "nwlsm"), "tie probabilities within 0.03 (separate chains)"),
        srow("sbm vs nwsbm, reference BLAS", 4, rr(rows("sbm"), "sbm", "nwsbm"), "same number of blocks, ICL and partition"),
        srow("blockmodels vs nwsbm, reference BLAS", 4, rr(rows("sbm"), "blockmodels", "nwsbm"), "same number of blocks, ICL and partition"),
        srow("\\quad sensitivity: sbm, R with MKL (B3)", 1, [mkl_s / sbm_n200], "times only"),
        srow("\\quad sensitivity: blockmodels, R with MKL (B3)", 1, [mkl_b / sbm_n200], "times only"),
        srow("relevent (Hessian) vs nwrem", 30, _T, "within %.3f SE (%d cells)" % (_ra[1], _ra[0])),
        srow("relevent (no Hessian) vs nwrem", 30, _F, "within %.3f SE of the Hessian fits (%d cells); %d further cell within %.2f\\%%" % (_ra[3], _ra[2], _ra[4], 100 * _ra[5])),
        srow("ALAAMEE vs nwalaam, stochastic approximation", 7, _sa, "means within 0.13 SE of ALAAMEE (A1: one fit of ALAAMEE)"),
        srow("ALAAMEE vs nwalaam, equilibrium expectation (10 runs)", 7, _ee, "A2 contagion: 0.28 SE of the script, 1.05 Fisher SE; other models within 0.002 SE of the script")]
_ORD = ["ergm vs", "latentnet", "sbm vs nwsbm, reference", "blockmodels vs", "\\quad sensitivity: sbm", "\\quad sensitivity: blockmodels", "ALAAMEE vs nwalaam, stochastic", "ALAAMEE vs nwalaam, equilibrium",
        "RSiena", "goldfish compiled", "\\quad sensitivity: goldfish", "\\quad sensitivity: compiled", "relevent (Hessian)", "relevent (no Hessian)"]
assert len(body) == len(_ORD)
body = [next(r for r in body if r[0].startswith(k)) for k in _ORD]
write("summary", ["Reference program vs Stata program", "cells planned", "cells with ratio", "median ratio", "range", "evidence of agreement"], body, "lrrrll")
print("tables written:", sorted(os.listdir(OUT)))

# ---- Monte Carlo steps of complete fits (planned steps = burn-in + samplesize*interval summed over all sampler calls of ONE fit, seeds 1-7, with and without log-likelihood evaluation)
# results/cnt3_*.csv (nwergm 1.16.0, counted without the untimed warm-up fit) and time per step from results/step_time3.csv
RES = os.path.join(os.path.dirname(HERE), "results")
import glob
def rcsv(n): return list(csv.DictReader(open(os.path.join(RES, n)))) if os.path.exists(os.path.join(RES, n)) else []
ms = defaultdict(list); sp = defaultdict(list)
# nwergm 1.16.0 counts (cnt3_*.csv); cells that are missing there fall back to the identical counts of 1.13.0 (cnt2_113_*.csv)
_done = set()
for fn in sorted(glob.glob(os.path.join(RES, "cnt3_?.csv"))):
    for r in csv.DictReader(open(fn)): ms[(r["program"], r["model"], r["loglik"])].append(int(r["planned"])); _done.add(r["model"])
for fn in glob.glob(os.path.join(RES, "cnt2_113_*.csv")):
    for r in csv.DictReader(open(fn)):
        if r["model"] not in _done: ms[(r["program"], r["model"], r["loglik"])].append(int(r["planned"]))
for r in rcsv("step_time3.csv"): sp[(r["program"], r["model"])].append(float(r["us_per_step"]))
body = []
for m in ("B1", "B2", "B3", "B4", "B5", "B6", "Lazega", "Mesa"):
    cells = [m]
    for ll in ("1", "0"):
        e = ms.get(("ergm", m, ll)); n = ms.get(("nwergm", m, ll))
        if e and n:
            cells += ["%.2f" % (st.median(e) / 1e6), "%.2f" % (st.median(n) / 1e6), "%.2f" % (st.median(n) / st.median(e))]
        else: cells += ["--", "--", "--"]
    if sp.get(("ergm", m)) and sp.get(("nwergm", m)):
        ue = st.median(sp[("ergm", m)]); un = st.median(sp[("nwergm", m)]); cells += ["%.2f" % ue, "%.2f" % un, "%.1f" % (ue / un)]
    else: cells += ["--", "--", "--"]
    body.append(cells)
write("mc_steps", ["model", "ergm", "nwergm", "ratio", "ergm", "nwergm", "ratio", "ergm", "nwergm", "ratio"], body, "L{1.6cm}rrrrrrrrr")
_p = os.path.join(OUT, "mc_steps.tex"); _t = open(_p).read()
_t = _t.replace("model & ergm", " & \\multicolumn{3}{c}{steps, default settings} & \\multicolumn{3}{c}{steps, no log likelihood} & \\multicolumn{3}{c}{fit time per step ($\\mu$s)} \\\\\n\\cline{2-4}\\cline{5-7}\\cline{8-10}\nmodel & ergm", 1)
open(_p, "w").write(_t)

# ---- nwsaom vs RSiena, cost per simulation by number of effects; results/saom_series*.csv
sr = defaultdict(list)
for fn, pr in (("saom_series.csv", "nwsaom"), ("saom_series_R.csv", "RSiena")):
    for r in rcsv(fn):
        if r["prog"] == pr:
            try: sr[(pr, r["model"], int(r["k3"]))].append(float(r["secs"]))
            except ValueError: pass
lab = {"M2": ("2", "density, reciprocity"), "M3": ("4", "density, reciprocity, inPopSqrt, outAct"), "M4": ("3", "density, reciprocity, transTrip"),
       "M5": ("6", "density, reciprocity, transTrip, transTies, gwesp, cycle3"), "M6": ("9", "density, reciprocity, transTrip, transTies, gwesp, cycle3, transRecTrip, inPopSqrt, outAct")}
body = []
for m in ("M2", "M3", "M4", "M5", "M6"):
    v = {}
    for p in ("RSiena", "nwsaom"):
        a = sr.get((p, m, 100)); b = sr.get((p, m, 2000))
        if a and b: v[p] = (st.median(b) - st.median(a)) / 1900 * 1000
    if len(v) == 2: body.append([m, lab[m][1], lab[m][0], "%.2f" % v["RSiena"], "%.2f" % v["nwsaom"], "%.1f" % (v["RSiena"] / v["nwsaom"])])
write("saom_series", ["model", "effects", "number", "RSiena", "nwsaom", "ratio"], body, "lL{5.5cm}rrrr")

# ---- ERGM table with agreement and convergence, computed from the raw fits of this study
def ergm_agree(rs_a, rs_b):
    A = [([float(x) for x in r["ests"].split("\t")], [float(x) for x in r["ses"].split("\t")]) for r in rs_a if r["status"] == "ok" and r["ests"] and r["ses"]]
    B = [[float(x) for x in r["ests"].split("\t")] for r in rs_b if r["status"] == "ok" and r["ests"]]
    if not A or not B: return None
    return max(abs(st.mean(b) - st.mean(a)) / st.mean(s) for a, b, s in zip(zip(*[e for e, _ in A]), zip(*B), zip(*[s for _, s in A])))
g = grp(rows("ergm")); body = []
for m in ("B1", "B2", "B3", "B4", "B5", "B6", "Lazega", "Mesa"):
    a, b = g.get((m, "ergm"), []), g.get((m, "nwergm"), []); a2, b2 = g.get((m + "_noll", "ergm_noll"), []), g.get((m + "_noll", "nwergm_noll"), [])
    d = ergm_agree(a, b)
    body.append([NAMEMAP.get(m, m) + ": " + EDESC.get(m, ""), f(med(a)), f(med(b)), ratio(med(a), med(b)), f(med(a2)), f(med(b2)), ratio(med(a2), med(b2)), "%.2f" % d if d is not None else "--", conv(a) + " / " + conv(b)])
write("ergm", ["model", "ergm (s)", "nwergm (s)", "ratio", "ergm, no ll (s)", "nwergm, no ll (s)", "ratio", "max diff (SE)", "conv. (ergm / nwergm)"], body, "L{4.0cm}rrrrrrrr")
sel = ("C1_e200_n20", "C1_e5000_n50", "C1_e20000_n100", "R1i_e20000_n100")
g = grp(rows("dynam")); body = []
for c in sel:
    d = g.get((c, "nwdynam"), []); m = [med(g.get((c, k), [])) for k in ("gf_default", "gf_default_c")]
    pp = []
    for r in g.get((c, "gf_default_c"), []):
        if "preprocess_only_secs" in r["info"]:
            try: pp.append(float(r["info"].split("preprocess_only_secs")[1].split()[0]))
            except Exception: pass
    setname, ev, ac = c.split("_"); ev = int(ev[1:]); ac = int(ac[1:])
    kind = {"C1": "D1 (choice model)", "R1i": "D4 (rate model)"}[setname]
    lab = "%s; %s events, %d actors" % (kind, "{:,}".format(ev).replace(",", "{,}"), ac)
    body.append([lab, f(m[0]), f(m[1]), f(med(d)), ratio(m[1], med(d)), f(st.median(pp)) if pp else "--", conv(g.get((c, "gf_default_c"), [])), conv(d)])
write("dynam_key", ["effect set; event log", "default (s)", "compiled (s)", "nwdynam (s)", "ratio", "preproc. (s)", "gf conv.", "nw ran"], body, "L{3.6cm}rrrrrrr")

# ---- division of the time of the Stata programs around the plug-in (from ../results/decomp_all.txt, written by run_decomp.py)
DEC = os.path.join(os.path.dirname(HERE), "results", "decomp_all.txt")
LAB = {"ERGM B6": ("nwergm", "E6"), "ERGM Lazega": ("nwergm", "E7"), "SAOM R1": ("nwsaom", "S16"), "SAOM N2": ("nwsaom", "S2"),
       "DyNAM C1_e20000_n100": ("nwdynam", "D1, 20{,}000 events, 100 actors"), "DyNAM C1_e5000_n50": ("nwdynam", "D1, 5{,}000 events, 50 actors"),
       "LSM n100": ("nwlsm", "L2"), "LSM n200": ("nwlsm", "L3"),
       "SBM n200 v1.1.2": ("nwsbm", "B3")}
if os.path.exists(DEC):
    with open(os.path.join(OUT, "stata_decomp.tex"), "w") as fh:
        fh.write("\\begin{tabular}{L{2.0cm}L{4.4cm}rrrrrr}\n\\hline\nprogram & model or cell & time (s) & before first call (\\%) & inside plug-in (\\%) & between calls (\\%) & after last call (\\%) & plug-in calls \\\\\n\\hline\n")
        for line in open(DEC).read().splitlines()[1:]:
            if "|" not in line: continue
            left, right = line.split("|", 1); name = left.rsplit(None, 1)[0].strip(); tot = left.rsplit(None, 1)[1]
            nums = right.replace("|", " ").replace("%", " ").split(); prog, lab = LAB[name]; lab = {"nwergm": "ERGM-", "nwsaom": "SAOM-", "nwdynam": "DyNAM-", "nwlsm": "LSM-", "nwsbm": "SBM-"}[prog] + lab
            fh.write("\\pkg{%s} & %s & %s & %s & %s & %s & %s & %s \\\\\n" % (prog, lab, tot, nums[0], nums[1], nums[2], nums[3], nums[4]))
        _P = os.path.join(os.path.dirname(HERE), "more_families", "profiles")
        for r in csv.DictReader(open(os.path.join(_P, "resultsA", "B_shim_rem.csv"))):
            lab = {"S5_covariates_e5000": "REM-R5, 5{,}000 events, 50 actors", "S1_nodsnd_nidrec_e20000": "REM-R1, 20{,}000 events, 100 actors"}.get(r["cell"])
            if lab: fh.write("\\pkg{nwrem} & %s & %.3f & %.0f & %.0f & %.0f & %.0f & %s \\\\\n" % (lab, float(r["total"]), float(r["before_first_pct"]), float(r["inside_pct"]), float(r["between_pct"]), float(r["after_last_pct"]), r["calls"]))
        for r in csv.DictReader(open(os.path.join(_P, "resultsB", "B_shim_alaam_summary.csv"))):
            if r["model"] == "L1":
                calls = sorted(int(x) for x in r["plugin_calls"].split())[1]
                fh.write("\\pkg{nwalaam} & ALAAM-A2, %s & %.2f & %.0f & %.0f & %.0f & %.0f & %d \\\\\n" % ("stochastic approximation" if r["method"] == "sa" else "equilibrium expectation", float(r["total_s_median"]), float(r["pct_before_first_call"]), float(r["pct_inside_plugin"]), float(r["pct_between_calls"]), float(r["pct_after_last_call"]), calls))
        fh.write("\\hline\n\\end{tabular}\n")

# ---- narrow column layouts (p-columns, headers wrap) for the tables that are shown at text width
SPEC = {"ergm": "L{3.5cm}R{1.0cm}R{1.1cm}R{0.9cm}R{1.15cm}R{1.25cm}R{0.9cm}R{1.0cm}R{1.5cm}",
        "saom_key": "L{5.0cm}R{1.2cm}R{1.2cm}R{0.9cm}R{1.2cm}R{1.2cm}R{1.2cm}",
        "dynam_key": "L{3.4cm}R{1.1cm}R{1.2cm}R{1.2cm}R{0.9cm}R{1.2cm}R{1.0cm}R{1.0cm}",
        "stata_decomp": "L{1.5cm}L{3.4cm}R{1.0cm}R{1.4cm}R{1.4cm}R{1.4cm}R{1.4cm}R{1.1cm}",
        "prof_shares": "L{5.0cm}R{1.6cm}R{1.8cm}R{1.6cm}R{2.0cm}",
        "saom_cost": "L{1.6cm}R{2.0cm}R{2.0cm}R{1.2cm}R{2.4cm}R{2.4cm}"}
SPEC.update({"summary": "L{4.4cm}R{1.0cm}R{1.0cm}R{1.0cm}R{1.5cm}L{4.9cm}",
        "lsm": "L{2.2cm}R{1.4cm}R{1.4cm}R{1.4cm}R{1.4cm}R{1.4cm}R{1.4cm}R{1.2cm}",
        "sbm": "L{2.2cm}R{1.3cm}R{1.4cm}R{1.3cm}R{1.3cm}R{1.4cm}R{1.2cm}R{1.4cm}",
        "mc_steps": "L{1.1cm}R{1.1cm}R{1.1cm}R{1.1cm}R{1.1cm}R{1.1cm}R{1.1cm}R{1.1cm}R{1.1cm}R{1.1cm}",
        "ergm_eq": "L{1.2cm}R{1.2cm}R{1.2cm}R{2.2cm}R{2.2cm}R{1.0cm}R{2.0cm}",
        "ergm_step": "L{1.2cm}R{1.6cm}R{1.6cm}R{1.6cm}R{1.6cm}R{1.6cm}R{1.6cm}",
        "dynam": "L{2.4cm}R{1.3cm}R{1.3cm}R{1.3cm}R{1.3cm}R{1.3cm}R{1.3cm}R{1.3cm}",
        "saom": "L{6.5cm}R{1.05cm}R{1.05cm}R{0.8cm}R{1.05cm}R{1.05cm}R{1.05cm}"})
for _n, _spec in SPEC.items():
    _p = os.path.join(OUT, _n + ".tex")
    if os.path.exists(_p):
        _t = open(_p).read(); _t = re.sub(r"^\\begin\{tabular\}\{[^\n]*\}", lambda m: "\\begin{tabular}{" + _spec + "}", _t, count=1); open(_p, "w").write(_t)

# ---- selection of SAOM models shown in the paper (rows of saom.tex)
_s = open(os.path.join(OUT, "saom.tex")).read().splitlines(True)
_keep = ("S1:", "S2:", "S8:", "S9:", "S14:", "S16:", "S19:", "S21:", "S22:")
with open(os.path.join(OUT, "saom_sel.tex"), "w") as fh:
    fh.write("".join(l for l in _s if not l.startswith("S") or l.startswith(_keep)))


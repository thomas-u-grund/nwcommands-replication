"""Tables of the two further families (nwrem against relevent, nwalaam against ALAAMEE), from the raw files in ../more_families.
Run: python3 make_tables_more.py   (writes tables/rem.tex, tables/rem_full.tex, tables/alaam.tex and prints the numbers quoted in the text)"""
import csv, json, os, statistics as st, collections
HERE = os.path.dirname(os.path.abspath(__file__)); MF = os.path.join(os.path.dirname(HERE), "more_families"); OUT = os.path.join(HERE, "tables")
def rd(p): return list(csv.DictReader(open(p)))
def vec(s): return [float(x) for x in s.split("\t")]
def fnum(x, d=3):
    s = ("%." + str(d) + "g") % x
    return s
def fsec(x):
    if x is None: return "--"
    return ("%.3f" % x) if x < 1 else (("%.2f" % x) if x < 10 else (("%.1f" % x) if x < 100 else "%.0f" % x))
def fratio(x):
    if x is None: return "--"
    return ("%.1f" % x) if x < 100 else "{:,.0f}".format(x).replace(",", "\\,")

# ------------------------------------------------------------------ nwrem against relevent
rows = rd(os.path.join(MF, "raw", "rem_one.csv"))
cells = collections.OrderedDict()
for r in rows: cells.setdefault(r["cell"], collections.defaultdict(list))[r["impl"]].append(r)
SETS = collections.OrderedDict([("S1", "R1: 2 degree effects"), ("S2", "R2: 4 degree effects"), ("S3", "R3: R2 + 2 inertia effects"),
                                ("S4", "R4: 2 degree + 2 recency effects"), ("S5", "R5: 2 degree + 3 covariate effects")])
SIZES = {"e200": "200 / 20", "e1000": "1,000 / 30", "e5000_n20": "5,000 / 20", "e5000": "5,000 / 50", "e5000_n100": "5,000 / 100", "e20000": "20,000 / 100"}
def cname(x):
    """coefficient names: relevent CovSnd.1 = nwrem covsnd_covsnd"""
    x = x.lower()
    return {"covsnd.1": "covsnd_covsnd", "covrec.1": "covrec_covrec", "covint.1": "covint_covint"}.get(x, x)
def ok(d, i): return [r for r in d.get(i, []) if r["status"] == "ok" and r["secs"] not in ("", "NA")]
def med(d, i):
    o = ok(d, i); return st.median(float(r["secs"]) for r in o) if o else None
REM = {}
for c, d in cells.items():
    sname, size = c.split("_", 1)[0], c.split("_", 1)[1].split("_", 1)[1] if False else None
    sname = c[:2]; size = c[c.index("_e") + 1:]
    T, F, N = ok(d, "relevent_hessT"), ok(d, "relevent_hessF"), ok(d, "nwrem")
    mT, mF, mN = med(d, "relevent_hessT"), med(d, "relevent_hessF"), med(d, "nwrem")
    z = None
    if T and N:
        nT = [cname(x) for x in T[0]["names"].split("\t")]; nN = [x.lower() for x in N[0]["names"].split("\t")]
        eT = [st.mean(vec(r["ests"])[i] for r in T) for i in range(len(nT))]; sT = [st.mean(vec(r["ses"])[i] for r in T) for i in range(len(nT))]
        eN = {n: st.mean(vec(r["ests"])[i] for r in N) for i, n in enumerate(nN)}
        zs = [abs(eT[i] - eN[n]) / sT[i] for i, n in enumerate(nT) if n in eN and sT[i] > 0]
        assert all(n in eN for n in nT), c
        z = max(zs)
    status = {i: collections.Counter(r["status"] for r in d.get(i, [])) for i in d}
    REM[(sname, size)] = dict(mT=mT, mF=mF, mN=mN, nT=len(T), nF=len(F), nN=len(N), z=z, status=status, nw_all=len(d.get("nwrem", [])))
def remrow(s, size, first):
    v = REM[(s, size)]
    if v["mT"] is None:
        why = []
        stT = v["status"].get("relevent_hessT", {}); stF = v["status"].get("relevent_hessF", {})
        note = "timeout" if (stT.get("timeout") or stF.get("timeout")) else "skipped"
        if v["mF"] is not None: relT = "timeout"
        else: relT = note
        T_s, F_s = (relT, fsec(v["mF"]) if v["mF"] is not None else note)
        ratio = fratio(v["mF"] / v["mN"]) + "$^{*}$" if v["mF"] is not None else "--"
        zz = "--"
    else:
        T_s, F_s = fsec(v["mT"]), fsec(v["mF"]); ratio = fratio(v["mT"] / v["mN"]); zz = fnum(v["z"], 2) if v["z"] >= 0.01 else "<0.01"
    nrep = "%d" % v["nN"]
    lab = (SETS[s] if first else "")
    return "%s & %s & %s & %s & %s & %s & %s & %s \\\\" % (lab, SIZES[size], T_s, F_s, fsec(v["mN"]), ratio, zz, nrep)
HEAD = "\\begin{tabular}{L{4.0cm}R{1.9cm}R{1.35cm}R{1.35cm}R{1.2cm}R{1.2cm}R{1.2cm}R{0.8cm}}\n\\hline\neffect set & events / actors & relevent, Hessian (s) & relevent, no Hessian (s) & nwrem (s) & ratio & max diff (SE) & fits \\\\\n\\hline\n"
def build(sizes):
    out = [HEAD]
    for s in SETS:
        for k, size in enumerate(sizes):
            out.append(remrow(s, size, k == 0) + "\n")
        out.append("\\hline\n")
    out.append("\\end{tabular}\n"); return "".join(out)
open(os.path.join(OUT, "rem.tex"), "w").write(build(["e200", "e5000", "e20000"]))
open(os.path.join(OUT, "rem_full.tex"), "w").write(build(list(SIZES)))
both = [(k, v) for k, v in REM.items() if v["mT"] is not None]
print("REM cells %d; relevent (Hessian) finished in %d; both programs finished (Hessian) %d; max diff %.4f" % (len(REM), len(both), len(both), max(v["z"] for k, v in both)))
rT = [v["mT"] / v["mN"] for k, v in both]; rF = [v["mF"] / v["mN"] for k, v in REM.items() if v["mF"] is not None]
print("ratio Hessian: min %.1f max %.0f median %.0f; no Hessian: n %d min %.1f max %.0f" % (min(rT), max(rT), st.median(rT), len(rF), min(rF), max(rF)))
print("nwrem fits", sum(v["nN"] for v in REM.values()), "relevent ok", sum(v["nT"] + v["nF"] for v in REM.values()))
print("relevent status counts", {i: collections.Counter(r["status"] for r in rows if r["impl"] == i) for i in ("relevent_hessT", "relevent_hessF", "nwrem")})
print("nwrem time range", min(v["mN"] for v in REM.values()), max(v["mN"] for v in REM.values()))
print("S1 e20000", REM[("S1", "e20000")]); print("S3 e20000 nwrem", REM[("S3", "e20000")]["mN"], REM[("S3", "e20000")]["nN"])

# ------------------------------------------------------------------ nwalaam against ALAAMEE
fits = rd(os.path.join(MF, "results", "alaam_fits_one.csv"))
fish = json.load(open(os.path.join(MF, "results", "alaamee_fisher_se_one.json")))
MODELS = ["K1", "L1", "G1", "S50", "S100", "S200", "S500"]
LAB = {"K1": "A1: karate club, 34 actors", "L1": "A2: Lazega, 71 lawyers, directed", "G1": "A3: Glasgow, 50 pupils, directed",
       "S50": "A4: simulated, 50 actors", "S100": "A5: simulated, 100 actors", "S200": "A6: simulated, 200 actors", "S500": "A7: simulated, 500 actors"}
by = collections.defaultdict(list)
for r in fits:
    r["est"] = [float(x) for x in r["estimates"].split()]; r["se"] = [float(x) for x in r["std_errors"].split()]; r["secs"] = float(r["secs"])
    by[(r["model"], r["program"])].append(r)
def good(L): return [r for r in L if r["est"][0] == r["est"][0]]
def mean_est(L, j): return st.mean(r["est"][j] for r in good(L))
def mean_se(L, j): return st.mean(r["se"][j] for r in good(L))
AL = {}
for m in MODELS:
    n = len(by[(m, "nwalaam-SA")][0]["est"])
    saA, saN = by[(m, "ALAAMEE-SA")], by[(m, "nwalaam-SA")]
    eeA, eeN10, eeN30 = by[(m, "ALAAMEE-EE10")], by[(m, "nwalaam-EE10")], by[(m, "nwalaam-EE30")]
    zsa = max(abs(mean_est(saN, j) - mean_est(saA, j)) / mean_se(saA, j) for j in range(n))
    F = [st.mean(fish["%s_%d" % (m, s)]["se"][j] for s in range(1, 6)) for j in range(n)]
    zee = max(abs(mean_est(eeN10, j) - mean_est(eeA, j)) / mean_se(eeA, j) for j in range(n))   # in units of the standard error that ALAAMEE reports
    zeeF = max(abs(mean_est(eeN10, j) - mean_est(eeA, j)) / F[j] for j in range(n))             # in units of the Fisher standard error from its own dzA output
    sesa = [mean_se(saN, j) / mean_se(saA, j) for j in range(n)]
    seee = [mean_se(eeN10, j) / F[j] for j in range(n)]
    AL[m] = dict(saA=st.median(r["secs"] for r in saA), saN=st.median(r["secs"] for r in saN), nA=len(good(saA)), nN=len(saN),
                 convA=sum(int(r["converged"]) for r in saA), convN=sum(int(r["converged"]) for r in saN),
                 eeA=st.median(r["secs"] for r in eeA), eeN10=st.median(r["secs"] for r in eeN10), eeN30=st.median(r["secs"] for r in eeN30),
                 zsa=zsa, zee=zee, zeeF=zeeF, sesa=(min(sesa), max(sesa)), seee=(min(seee), max(seee)))
def alrow(m):
    v = AL[m]
    return "%s & %s & %s & %s & %s & %s & %s & %s & %s & %s \\\\" % (LAB[m], fsec(v["saA"]), fsec(v["saN"]), fratio(v["saA"] / v["saN"]), "%.2f" % v["zsa"],
        "{:,.0f}".format(v["eeA"]).replace(",", "\\,"), fsec(v["eeN10"]), fratio(v["eeA"] / v["eeN10"]), "%.2f" % v["zee"], fsec(v["eeN30"]))
head = ("\\begin{tabular}{L{2.7cm}R{1.75cm}R{1.45cm}R{0.95cm}R{0.8cm}R{1.75cm}R{1.45cm}R{0.95cm}R{0.8cm}R{1.4cm}}\n\\hline\n"
        " & \\multicolumn{4}{c}{stochastic approximation} & \\multicolumn{5}{c}{equilibrium expectation} \\\\\n"
        "model & ALAAMEE & nwalaam & ratio & diff & ALAAMEE & nwalaam & ratio & diff & nwalaam, 30 runs \\\\\n\\hline\n")
open(os.path.join(OUT, "alaam.tex"), "w").write(head + "\n".join(alrow(m) for m in MODELS) + "\n\\hline\n\\end{tabular}\n")
print("ALAAM")
for m in MODELS: print(m, {k: (round(x, 3) if isinstance(x, float) else x) for k, x in AL[m].items()})
rs = [AL[m]["saA"] / AL[m]["saN"] for m in MODELS]; re_ = [AL[m]["eeA"] / AL[m]["eeN10"] for m in MODELS]; re30 = [AL[m]["eeA"] / AL[m]["eeN30"] for m in MODELS]
print("SA ratio min %.1f max %.0f median %.1f; EE10 min %.0f max %.0f; EE30 min %.0f max %.0f" % (min(rs), max(rs), st.median(rs), min(re_), max(re_), min(re30), max(re30)))
print("max z SA %.3f EE %.3f" % (max(AL[m]["zsa"] for m in MODELS), max(AL[m]["zee"] for m in MODELS)))

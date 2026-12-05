"""Per-cell ratios of the two further comparisons (nwrem/relevent, nwalaam/ALAAMEE), for the summary table and Figure 1.  Raw files: ../more_families"""
import csv, os, statistics as st, collections
MF = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "more_families")
def _rd(p): return list(csv.DictReader(open(p)))
def rem_ratios():
    """ratio of the median time of relevent (Hessian / no Hessian) to that of nwrem, over the cells in which relevent finished"""
    g = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in _rd(os.path.join(MF, "raw", "rem_one.csv")):
        if r["status"] == "ok" and r["secs"] not in ("", "NA"): g[r["cell"]][r["impl"]].append(float(r["secs"]))
    T = [st.median(d["relevent_hessT"]) / st.median(d["nwrem"]) for d in g.values() if d.get("relevent_hessT") and d.get("nwrem")]
    F = [st.median(d["relevent_hessF"]) / st.median(d["nwrem"]) for d in g.values() if d.get("relevent_hessF") and d.get("nwrem")]
    return T, F
def rem_agreement():
    """largest difference of the mean estimates of relevent and nwrem: with the Hessian (in SE of relevent), without it (in SE of the Hessian fits), and the relative difference in the cells that finished only without it"""
    g = collections.defaultdict(lambda: collections.defaultdict(list))
    for r in _rd(os.path.join(MF, "raw", "rem_one.csv")):
        if r["status"] == "ok": g[r["cell"]][r["impl"]].append(r)
    def key(x):
        x = x.lower(); return {"covsnd.1": "covsnd_covsnd", "covrec.1": "covrec_covrec", "covint.1": "covint_covint"}.get(x, x)
    def mean(L, col):
        n = [key(x) for x in L[0]["names"].split("\t")]
        return {k: st.mean(float(r[col].split("\t")[i]) for r in L) for i, k in enumerate(n)}
    hT, hF, only = [], [], []
    for d in g.values():
        n = mean(d["nwrem"], "ests")
        if d.get("relevent_hessT"):
            e = mean(d["relevent_hessT"], "ests"); se = mean(d["relevent_hessT"], "ses")
            hT.append(max(abs(e[k] - n[k]) / se[k] for k in e))
            if d.get("relevent_hessF"):
                f = mean(d["relevent_hessF"], "ests"); hF.append(max(abs(f[k] - n[k]) / se[k] for k in f))
        elif d.get("relevent_hessF"):
            f = mean(d["relevent_hessF"], "ests"); only.append(max(abs(f[k] / n[k] - 1) for k in f))
    return len(hT), max(hT), len(hF), max(hF), len(only), max(only)
def alaam_ratios():
    """per model: median time of ALAAMEE / median time of nwalaam, for SA and EE (10 runs); K1's SA is flagged (4 of 5 fits of ALAAMEE failed)"""
    g = collections.defaultdict(list)
    for r in _rd(os.path.join(MF, "results", "alaam_fits_one.csv")): g[(r["model"], r["program"])].append(r)
    M = ["K1", "L1", "G1", "S50", "S100", "S200", "S500"]
    med = lambda m, p: st.median(float(r["secs"]) for r in g[(m, p)])
    sa = [med(m, "ALAAMEE-SA") / med(m, "nwalaam-SA") for m in M]
    ee = [med(m, "ALAAMEE-EE10") / med(m, "nwalaam-EE10") for m in M]
    flag = [sum(int(r["converged"]) for r in g[(m, "ALAAMEE-SA")]) < 5 for m in M]
    return sa, ee, flag
if __name__ == "__main__":
    T, F = rem_ratios(); sa, ee, fl = alaam_ratios()
    print(len(T), st.median(T), min(T), max(T)); print(len(F), st.median(F), min(F), max(F)); print(sa, ee, fl)

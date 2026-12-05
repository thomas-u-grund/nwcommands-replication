"""Independent brute-force ordinal partial log-likelihood for REM (plain numpy, no incremental updates).
For event m (history = events 1..m-1, recomputed from scratch each time with bincount over the prefix),
loglik = sum_m [ theta.x(s_m,r_m) - log sum_{j!=k} exp(theta.x(j,k)) ].
Usage: brute.py  (env BENCH) -> evaluates cells at nwrem and relevent estimates from raw/rem173.csv, writes resultsA/A1_brute.csv"""
import os, sys, csv, numpy as np, pandas as pd, time
B = os.environ.get("BENCH", os.path.expanduser("~/nwtest/more"))
SETN = {"S1":"S1_nodsnd_nidrec","S2":"S2_degree4","S3":"S3_degree4_inertia","S4":"S4_recency","S5":"S5_covariates"}
def loglik(theta, names, ev, cv, n, covint_mode="sum"):
    s = ev.sender.values-1; r = ev.receiver.values-1; M = len(s)
    th = dict(zip(names, theta)); ll = 0.0
    off = ~np.eye(n, dtype=bool)
    for m in range(M):
        hs, hr = s[:m], r[:m]
        outd = np.bincount(hs, minlength=n).astype(float); ind = np.bincount(hr, minlength=n).astype(float)
        eta = np.zeros((n, n)); xo = np.zeros(len(names))
        def add(name, mat):   # mat n x n over (sender j, receiver k)
            nonlocal eta, ll
            if name in th: eta += th[name]*mat
        def stat(name, mat):
            return mat
        nm1 = 1.0/(n-1)
        den = float(m)
        sh = lambda v: (v/den) if m > 0 else np.full(n, nm1)
        S = {}
        S["nodsnd"] = np.repeat(sh(outd)[:, None], n, 1)
        S["nidrec"] = np.repeat(sh(ind)[None, :], n, 0)
        S["nidsnd"] = np.repeat(sh(ind)[:, None], n, 1)
        S["nodrec"] = np.repeat(sh(outd)[None, :], n, 0)
        if "frpsndsnd" in th or "frrecsnd" in th:
            C = np.bincount(hs*n+hr, minlength=n*n).reshape(n, n).astype(float)  # C[j,k] = # past j->k
            Fp = np.where(outd[:, None] > 0, C/np.maximum(outd[:, None], 1), nm1)
            Fr = np.where(ind[:, None] > 0, C.T/np.maximum(ind[:, None], 1), nm1)  # C.T[j,k] = # past k->j
            S["frpsndsnd"] = Fp; S["frrecsnd"] = Fr
        for nm in th:
            if nm in S: eta += th[nm]*S[nm]
            elif nm.startswith("cov"):
                v = cv[nm.split("_")[1] if "_" in nm else nm].values  # covsnd_covsnd -> covsnd
                kind = nm.split("_")[0]
                if kind == "covsnd": eta += th[nm]*v[:, None]
                elif kind == "covrec": eta += th[nm]*v[None, :]
                elif kind == "covint": eta += th[nm]*(v[:, None]+v[None, :] if covint_mode == "sum" else v[:, None]*v[None, :])
            elif nm not in S: raise ValueError(nm)
        e = eta[off]; mx = e.max()
        ll += eta[s[m], r[m]] - (mx + np.log(np.exp(e-mx).sum()))
    return ll
def parse(x): return [float(t) for t in x.split("\t")]
if __name__ == "__main__":
    only = sys.argv[1].split(",") if len(sys.argv) > 1 else None
    rows = list(csv.DictReader(open(f"{B}/raw/rem173.csv")))
    out = []
    for cell in ["S1_nodsnd_nidrec_e200","S1_nodsnd_nidrec_e1000","S3_degree4_inertia_e200","S5_covariates_e1000","S5_covariates_e5000","S5_covariates_e5000_n100"]:
        if only and cell not in only: continue
        size = cell.split("_",3)[-1] if False else cell[cell.index("_e")+1:]
        # S1_nodsnd_nidrec_e200 -> size e200 ; S5_covariates_e5000_n100 -> e5000_n100
        size = "e" + cell.split("_e",1)[1]
        ev = pd.read_csv(f"{B}/data/rem/{size}_events.csv"); cv = pd.read_csv(f"{B}/data/rem/{size}_cov.csv"); n = len(cv)
        R = {x["impl"]: x for x in rows if x["cell"] == cell and x["rep"] == "1"}
        res = {}
        for impl in ("nwrem", "relevent_hessT", "relevent_hessF"):
            x = R[impl]; names = [t.lower() for t in x["names"].split("\t")]
            names = [t.replace(".1", "") if t.startswith("cov") else t for t in names]
            names = [t if "_" in t or not t.startswith("cov") else t+"_"+t for t in names]
            names = [t.replace("_cov", "_cov") for t in names]
            th = parse(x["ests"]); t0 = time.time()
            ll = loglik(th, names, ev, cv, n); res[impl] = (ll, time.time()-t0)
            out.append(dict(cell=cell, evaluated_at=impl, brute_ll=f"{ll:.8f}", reported_ll_in_csv=x["ll"], nwrem_e_ll=R["nwrem"]["ll"], brute_secs=f"{res[impl][1]:.1f}", est=" ".join(f"{t:.8g}" for t in th), names=",".join(names)))
            print(out[-1], flush=True)
    if not only:
        with open(f"{B}/resultsA/A1_brute.csv", "w", newline="") as f:
            w = csv.DictWriter(f, list(out[0])); w.writeheader(); w.writerows(out)

"""Diagnostic: Fisher-information standard errors from ALAAMEE's own dzA output: sqrt(diag(inv(cov(dzA)))) per run (t>1000), averaged over the 10 runs.
This is the quantity computeALAMEEcovariance.R uses for the 'MLE' part of the covariance before it divides the dzA covariance by the number of samples."""
import numpy as np, glob, os, sys, json
H = os.path.expanduser("~/nwtest/more"); W = H + "/alaam/work/main"
sys.path.insert(0, H + "/scripts/alaam")
out = {}
for m in ["K1", "L1", "G1", "S50", "S100", "S200", "S500"]:
    for s in range(1, 6):
        fs = sorted(glob.glob(f"{W}/{m}_ee_s{s}/dzA_values_net_*.txt")); ses = []; ns = []
        for f in fs:
            a = np.loadtxt(f, skiprows=1); a = a[a[:, 0] > 1000][:, 1:-1] if False else a[a[:, 0] > 1000]
            hdr = open(f).readline().split(); cols = [i for i, h in enumerate(hdr) if h not in ("t", "AcceptanceRate", "run")]
            x = a[:, cols]; C = np.cov(x.T)
            try: ses.append(np.sqrt(np.diag(np.linalg.inv(C)))); ns.append(len(x))
            except Exception: pass
        out[f"{m}_{s}"] = dict(se=np.mean(ses, axis=0).tolist() if ses else None, nsamp=int(np.mean(ns)) if ns else 0, runs=len(ses))
json.dump(out, open(H + "/results/alaamee_fisher_se.json", "w"), indent=1)
for m in ["K1", "L1", "G1", "S50", "S100", "S200", "S500"]:
    v = np.mean([out[f"{m}_{s}"]["se"] for s in range(1, 6) if out[f"{m}_{s}"]["se"]], axis=0)
    print(m, "samples/run", out[f"{m}_1"]["nsamp"], "Fisher SE (mean over seeds):", np.round(v, 3).tolist())

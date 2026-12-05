# Posterior tie probabilities, distances and mixing of nwlsm and latentnet, four chains each (outputs of lsm_post_nw.do and lsm_post_R.R in DIR).
# usage: python3 lsm_post.py DIR OUTFILE
import csv, sys, itertools, numpy as np
d, out = sys.argv[1], sys.argv[2]
def mat(p, w, n, c): return np.loadtxt(f"{d}/{p}_{w}_n{n}_c{c}.csv", delimiter=",")
def draws(p, n, c):
    r = list(csv.DictReader(open(f"{d}/{p}_draws_n{n}_c{c}.csv")))
    return np.array([float(x.get("beta", x.get("beta_cons"))) for x in r]), np.array([float(x["loglik"]) for x in r])
def rhat(ch):
    m, n = len(ch), min(map(len, ch)); x = np.array([c[:n] for c in ch])
    W = x.var(axis=1, ddof=1).mean(); Bn = x.mean(axis=1).var(ddof=1)
    return float(np.sqrt(((n - 1) / n * W + Bn) / W))
rows = []
for n in (50, 100, 200):
    iu = np.triu_indices(n, 1)
    r = {"actors": n}
    for w, name in (("P", "prob"), ("D", "dist")):
        ch = {p: np.array([mat(p, w, n, c)[iu] for c in (1, 2, 3, 4)]) for p in ("nw", "R")}
        a, b = ch["nw"].mean(0), ch["R"].mean(0)
        r[f"{name}_corr"] = np.corrcoef(a, b)[0, 1]; r[f"{name}_mean_absdiff"] = np.abs(a - b).mean(); r[f"{name}_max_absdiff"] = np.abs(a - b).max()
        r[f"{name}_mean_level"] = b.mean()
        # like for like: means of two chains, between the programs (all pairs of pairs) and within one program (the three 2+2 splits)
        two = list(itertools.combinations(range(4), 2))
        r[f"{name}_2chain_between"] = np.mean([np.abs(ch["nw"][list(i)].mean(0) - ch["R"][list(j)].mean(0)).mean() for i in two for j in two])
        for p in ("nw", "R"):
            r[f"{name}_2chain_within_{p}"] = np.mean([np.abs(ch[p][[0, k]].mean(0) - ch[p][[i for i in (1, 2, 3) if i != k]].mean(0)).mean() for k in (1, 2, 3)])
            r[f"{name}_mean_sd_over_chains_{p}"] = ch[p].std(0, ddof=1).mean()
    for p in ("nw", "R"):
        x = [draws(p, n, c) for c in (1, 2, 3, 4)]
        r[f"intercept_mean_{p}"] = np.mean([v[0].mean() for v in x]); r[f"intercept_chain_min_{p}"] = min(v[0].mean() for v in x); r[f"intercept_chain_max_{p}"] = max(v[0].mean() for v in x)
        r[f"intercept_sd_{p}"] = np.concatenate([v[0] for v in x]).std(ddof=1)
        r[f"rhat_intercept_{p}"] = rhat([v[0] for v in x]); r[f"rhat_loglik_{p}"] = rhat([v[1] for v in x]); r[f"draws_per_chain_{p}"] = len(x[0][0])
    rows.append(r)
with open(out, "w", newline="") as fh:
    w = csv.DictWriter(fh, list(rows[0])); w.writeheader(); w.writerows([{k: (f"{v:.5f}" if isinstance(v, float) or isinstance(v, np.floating) else v) for k, v in x.items()} for x in rows])
for x in rows:
    print(x["actors"]); [print("   %-32s %s" % (k, "%.4f" % v if k not in ("actors",) else v)) for k, v in x.items() if k != "actors"]

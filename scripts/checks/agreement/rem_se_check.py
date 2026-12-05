"""Standard errors of one relational event cell computed independently of all three programs: S1 (nodsnd, nidrec), 20,000 events, 100 actors,
the cell and effect in which the standard errors of remstimate differ most from those of nwrem.  Ordinal likelihood over all ordered pairs,
every statistic rebuilt from the event history.  The information matrix is computed (a) analytically, as the sum over events of the covariance of
the statistics under the fitted probabilities, and (b) as the numerical Hessian of the log likelihood (central differences).
Run from the repository folder: python3 scripts/checks/agreement/rem_se_check.py"""
import csv, numpy as np
ev = list(csv.DictReader(open("more_families/data/rem/e20000_events.csv"))); n = sum(1 for _ in open("more_families/data/rem/e20000_cov.csv")) - 1
snd = np.array([int(r["sender"]) for r in ev]) - 1; rec = np.array([int(r["receiver"]) for r in ev]) - 1
off = ~np.eye(n, dtype=bool); I, J = np.nonzero(off)
def pick(path, impl):
    for r in csv.DictReader(open(path)):
        if r["cell"] == "S1_nodsnd_nidrec_e20000" and r["impl"] == impl and r["status"] == "ok":
            return {k.lower(): (float(e), float(s)) for k, e, s in zip(r["names"].split("\t"), r["ests"].split("\t"), r["ses"].split("\t"))}, float(r["ll"])
    raise KeyError(impl)
nw, llnw = pick("more_families/raw/rem_one.csv", "nwrem"); rv, llrv = pick("more_families/remverse/raw/rv_fixed.csv", "remverse")
rl, llrl = pick("more_families/raw/rem_one.csv", "relevent_hessT")
b0 = np.array([nw["nodsnd"][0], nw["nidrec"][0]])
def run(bs, info_at=0):
    """log likelihood at every row of bs; analytic information at row info_at"""
    od = np.zeros(n); ind = np.zeros(n); ll = np.zeros(len(bs)); H = np.zeros((2, 2))
    for m, (s, r) in enumerate(zip(snd, rec)):
        d = max(m, 1); x = od[I] / d; y = ind[J] / d              # the first event has equal statistics for all pairs
        k = s * (n - 1) + r - (r > s)
        for q, b in enumerate(bs):
            eta = b[0] * x + b[1] * y; top = eta.max(); w = np.exp(eta - top); tot = w.sum()
            ll[q] += eta[k] - top - np.log(tot)
            if q == info_at:
                p = w / tot; ex, ey = p @ x, p @ y; dx, dy = x - ex, y - ey
                H += np.array([[p @ (dx * dx), p @ (dx * dy)], [p @ (dx * dy), p @ (dy * dy)]])
        od[s] += 1; ind[r] += 1
    return ll, H
h = 0.05
bs = [b0] + [b0 + h * np.array(v) for v in ((1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1))]
ll, info = run(bs)
f = ll
num = -np.array([[(f[1] - 2 * f[0] + f[2]) / h**2, (f[5] - f[6] - f[7] + f[8]) / (4 * h**2)], [(f[5] - f[6] - f[7] + f[8]) / (4 * h**2), (f[3] - 2 * f[0] + f[4]) / h**2]])
sa = np.sqrt(np.diag(np.linalg.inv(info))); sn = np.sqrt(np.diag(np.linalg.inv(num)))
print("log likelihood at the nwrem estimates: %.8f   nwrem %.8f  remverse %.8f  relevent %.8f" % (ll[0], llnw, llrv, -llrl / 2 if llrl > 0 else llrl))
for i, e in enumerate(("nodsnd", "nidrec")):
    print("%s estimate %.5f  SE: analytic %.6f  numerical %.6f | nwrem %.6f  relevent %.6f  remverse %.6f | remverse/analytic %.3f  nwrem/analytic %.6f"
          % (e, b0[i], sa[i], sn[i], nw[e][1], rl[e][1], rv[e][1], rv[e][1] / sa[i], nw[e][1] / sa[i]))

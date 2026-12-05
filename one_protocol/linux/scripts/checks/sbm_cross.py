# Cross-package agreement on B1..B4 (sbm_n50..300): nwsbm 1.1.0 vs sbm and blockmodels.  python3 -I sbm_cross.py -> results/sbm_cross.csv, sbm_cross.txt
import csv, os, sys, itertools, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from scipy.optimize import linear_sum_assignment
B = os.environ.get("BENCH") or os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); R = f"{B}/results/sbm_cross_raw"
def ari_nmi(a, b):
    import collections, math
    n = len(a); ct = collections.Counter(zip(a, b)); ra = collections.Counter(a); rb = collections.Counter(b)
    c2 = lambda x: x * (x - 1) / 2
    sij = sum(c2(v) for v in ct.values()); sa = sum(c2(v) for v in ra.values()); sb = sum(c2(v) for v in rb.values())
    exp = sa * sb / c2(n); mx = (sa + sb) / 2
    return 1.0 if mx == exp else (sij - exp) / (mx - exp)
def memb(p):
    rows = list(csv.DictReader(open(p))); return [int(float(r["block"])) for r in rows], int(rows[0]["Q"]), float(rows[0]["ICL"])
def pi(p): return np.loadtxt(p, delimiter=",", ndmin=2)
def align(za, zb, Pa, Pb):
    """Hungarian match of the labels of b to those of a on the confusion matrix; max |Pa - Pb[perm][:,perm]|"""
    qa, qb = Pa.shape[0], Pb.shape[0]
    if qa != qb: return float("nan")
    C = np.zeros((qa, qb))
    for x, y in zip(za, zb): C[x - 1, y - 1] += 1
    r, c = linear_sum_assignment(-C); perm = np.empty(qa, int); perm[r] = c
    return float(np.abs(Pa - Pb[np.ix_(perm, perm)]).max())
rows = []
for seed in (1, 2, 3):
    for k, n in enumerate((50, 100, 200, 300), 1):
        net = f"sbm_n{n}"; planted = [(i % 3) + 1 for i in range(n)]
        # pi of the planted model for the reference: within .30, between .04
        P0 = np.full((3, 3), 0.04); np.fill_diagonal(P0, 0.30)
        M = {}
        for impl in ("nwsbm", "sbm", "blockmodels"):
            pre = f"{R}/{'nwsbm' if impl == 'nwsbm' else 'R_' + impl}_{net}_s{seed}"
            z, q, icl = memb(pre + ".memb.csv"); M[impl] = (z, q, icl, pi(pre + ".pi.csv"))
        for other in ("sbm", "blockmodels"):
            zn, qn, _, Pn = M["nwsbm"]; zo, qo, _, Po = M[other]
            rows.append(dict(net=f"B{k}", n=n, seed=seed, other=other, Q_nwsbm=qn, Q_other=qo, ARI_nwsbm_other=ari_nmi(zn, zo),
                             ARI_nwsbm_planted=ari_nmi(zn, planted), ARI_other_planted=ari_nmi(zo, planted), maxabs_pi_diff=align(zn, zo, Pn, Po),
                             maxabs_pi_nwsbm_vs_planted=align(planted, zn, P0, Pn) if qn == 3 else float("nan"),
                             maxabs_pi_other_vs_planted=align(planted, zo, P0, Po) if qo == 3 else float("nan"),
                             ICL_nwsbm=M["nwsbm"][2], ICL_other=M[other][2]))
with open(f"{B}/results/sbm_cross.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
out = ["B1..B4 = sbm_n50..300, 3 planted blocks; nwsbm 1.1.0 default (maxblocks(5)) vs sbm 1.0.0 / blockmodels 1.2.1 (explore_max 5); seeds 1-3; pi diffs after Hungarian label matching, only when both chose the same Q"]
for r in rows: out.append(" ".join(f"{k}={v:.4g}" if isinstance(v, float) else f"{k}={v}" for k, v in r.items()))
open(f"{B}/results/sbm_cross.txt", "w").write("\n".join(out) + "\n"); print("\n".join(out))

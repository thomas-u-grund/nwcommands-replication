# ARI/NMI of each nwsbm setting's partition vs the 20-start reference and vs the planted blocks.
# usage: python3 -I scripts/checks/sbm_ari.py   (run from anywhere; reads data/sbmgrid_index.csv and results/sbm_ari_raw/memb_<tag>.csv[.gz], writes results/sbm_ari.csv and sbm_ari_summary.txt)
import csv, sys, math, os, collections, statistics as st
import gzip
B = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # the repository folder
def ari_nmi(a, b):
    n = len(a); ct = collections.Counter(zip(a, b)); ra = collections.Counter(a); rb = collections.Counter(b)
    c2 = lambda x: x * (x - 1) / 2
    sij = sum(c2(v) for v in ct.values()); sa = sum(c2(v) for v in ra.values()); sb = sum(c2(v) for v in rb.values())
    tot = c2(n); exp = sa * sb / tot; mx = (sa + sb) / 2
    ari = 1.0 if mx == exp else (sij - exp) / (mx - exp)
    H = lambda d: -sum(v / n * math.log(v / n) for v in d.values())
    mi = sum(v / n * math.log(v * n / (ra[x] * rb[y])) for (x, y), v in ct.items())
    ha, hb = H(ra), H(rb)
    nmi = 1.0 if ha == 0 and hb == 0 else (0.0 if ha + hb == 0 else 2 * mi / (ha + hb))
    return ari, nmi
idx = {r["file"]: r for r in csv.DictReader(open(f"{B}/data/sbmgrid_index.csv"))}
rows = []; summ = []
for tag in ["v112"]:
    p = f"{B}/results/sbm_ari_raw/memb_{tag}.csv"
    if os.path.exists(p + ".gz"): p += ".gz"
    if not os.path.exists(p): continue
    M = collections.defaultdict(dict)
    for r in csv.DictReader(gzip.open(p, "rt") if p.endswith(".gz") else open(p)):
        if r["block"] in (".", ""): M[(r["file"], r["opt"])]["fail"] = True; continue
        d = M[(r["file"], r["opt"])]; d.setdefault("z", []).append(int(float(r["block"]))); d["Q"] = int(r["Q"]); d["secs"] = float(r["secs"])
    for f, meta in idx.items():
        n = int(meta["n"]); K = int(meta["K"]); planted = [(i % K) + 1 for i in range(n)]
        ref = M.get((f, "restarts(20)"), {}).get("z")
        for opt in ["", "fast", "restarts(2)", "restarts(20)"]:
            d = M.get((f, opt))
            if not d or "z" not in d or len(d["z"]) != n: continue
            a_p, n_p = ari_nmi(d["z"], planted)
            a_r, n_r = ari_nmi(d["z"], ref) if ref else (float("nan"),) * 2
            rows.append(dict(version=tag, file=f, n=n, K=K, lev=meta["lev"], opt=opt or "default", Q=d["Q"], Qref=M[(f, "restarts(20)")]["Q"],
                             ari_ref=a_r, nmi_ref=n_r, ari_planted=a_p, nmi_planted=n_p, secs=d["secs"]))
with open(f"{B}/results/sbm_ari.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
out = []
def S(sel, label):
    for tag in ["v112"]:
        for opt in ["default", "fast", "restarts(2)", "restarts(20)"]:
            R = [r for r in rows if r["version"] == tag and r["opt"] == opt and sel(r)]
            if not R: continue
            f = lambda k: [r[k] for r in R]
            out.append(f"{label:10s} {tag} {opt:13s} N={len(R):3d} | vs ref: median {st.median(f('ari_ref')):.4f} min {min(f('ari_ref')):.4f} #<1 {sum(x < 0.9999999 for x in f('ari_ref')):3d} NMImed {st.median(f('nmi_ref')):.4f}"
                       f" | vs planted: median {st.median(f('ari_planted')):.4f} min {min(f('ari_planted')):.4f} #<1 {sum(x < 0.9999999 for x in f('ari_planted')):3d} NMImed {st.median(f('nmi_planted')):.4f} | Q!=Qref {sum(r['Q'] != r['Qref'] for r in R)} Q!=K {sum(r['Q'] != r['K'] for r in R)}")
S(lambda r: True, "all")
for lev in ["strong", "mid", "weak", "hard"]: S(lambda r, lev=lev: r["lev"] == lev, lev)
open(f"{B}/results/sbm_ari_summary.txt", "w").write("\n".join(out) + "\n"); print("\n".join(out))

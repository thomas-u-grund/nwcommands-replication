# nwsbm (default search) against sbm and blockmodels on the 192 planted-block networks: number of blocks, partition (adjusted Rand
# index) and ICL.  usage: python3 -I scripts/checks/agreement/sbm_vs_R.py
import collections, csv, gzip, os
B = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
def ari(a, b):
    c2 = lambda x: x * (x - 1) / 2
    s = lambda it: sum(c2(v) for v in collections.Counter(it).values())
    sij, sa, sb, tot = s(zip(a, b)), s(a), s(b), c2(len(a)); e = sa * sb / tot; m = (sa + sb) / 2
    return 1.0 if m == e else (sij - e) / (m - e)
def load(name, key):
    d = {}
    for r in csv.DictReader(gzip.open(f"{B}/results/sbm_ari_raw/{name}", "rt")):
        if key(r) is None: continue
        x = d.setdefault((r["file"], key(r)), dict(z={}, Q=int(r["Q"]), icl=float(r["ICL"])))
        x["z"][int(r["actor"])] = int(float(r["block"]))
    return d
nw = load("memb_v112.csv.gz", lambda r: "nwsbm" if r["opt"] == "" else None)
R = load("memb_R.csv.gz", lambda r: r["program"])
idx = {r["file"]: r for r in csv.DictReader(open(f"{B}/data/sbmgrid_index.csv"))}
rows = []
for (f, p), x in sorted(R.items()):
    y = nw[f, "nwsbm"]; k = sorted(y["z"]); assert k == sorted(x["z"])
    rows.append(dict(file=f, lev=idx[f]["lev"], program=p, Q_nwsbm=y["Q"], Q_R=x["Q"], ari=round(ari([y["z"][i] for i in k], [x["z"][i] for i in k]), 6),
                     icl_nwsbm=round(y["icl"], 5), icl_R=round(x["icl"], 5), icl_nw_minus_R=round(y["icl"] - x["icl"], 5)))
with open(f"{B}/results/sbm_vs_R.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, list(rows[0])); w.writeheader(); w.writerows(rows)
for p in ("sbm", "blockmodels"):
    for lev in ("all", "strong", "mid", "weak", "hard"):
        q = [r for r in rows if r["program"] == p and lev in ("all", r["lev"])]
        d = [r["icl_nw_minus_R"] for r in q]
        print(f"{p:12s}{lev:7s}N={len(q):3d} same Q {sum(r['Q_nwsbm'] == r['Q_R'] for r in q):3d}  ARI=1 {sum(r['ari'] > .999999 for r in q):3d}  min ARI {min(r['ari'] for r in q):.3f}"
              f"  ICL nwsbm higher by >0.5: {sum(v > .5 for v in d)}, lower by >0.5: {sum(v < -.5 for v in d)}, range {min(d):.3f} to {max(d):.3f}")

"""From existing raw rows only: per model max over parameters |mean nwsaom - mean RSiena| / mean RSiena SE (converged fits), old (3.39.0 rerun, nwsaom 1.9.2) and new (one protocol, nwsaom 1.10.2); converged counts; for the six models old/new nwsaom means and SEs."""
import csv, glob, collections, statistics as st, os
OLD = os.path.expanduser("~/nwlinux_edge/RR2/repo/timings/paper"); NEW = os.path.expanduser("~/nwtest/one/timings/runs/one")
ALIAS = {"inpop": "indegpopularity", "outpop": "outpopularity", "outact": "outactivity", "inact": "inactivity"}
def match(rn, nn):
    r = rn.lower(); r = ALIAS.get(r, r)
    for x in nn:
        if x == r or x.startswith(r + "_") or x == "beh_" + r: return x
def load(files):
    d = collections.defaultdict(list)
    for f in files:
        for r in csv.DictReader(open(f)):
            if r["status"] == "ok" and r["ests"]: d[(r["cell"], r["impl"])].append(r)
    return d
def stats(d, cell):
    R = d[(cell, "RSiena")]; N = d[(cell, "nwsaom")]
    Rc = [r for r in R if r["converged"] in ("1", "1.0")]; Nc = [r for r in N if r["converged"] in ("1", "1.0")]
    rn = R[0]["names"].split("\t"); nn = N[0]["names"].split("\t")
    def means(rows, names, key):
        v = collections.defaultdict(list)
        for r in rows:
            for n, x in zip(names, r[key].split("\t")):
                try: v[n].append(float(x))
                except ValueError: pass
        return {n: st.mean(x) for n, x in v.items() if x}
    mR, sR, mN, sN = means(Rc, rn, "ests"), means(Rc, rn, "ses"), means(Nc, nn, "ests"), means(Nc, nn, "ses")
    worst = (0, ""); 
    for p in rn:
        q = match(p, nn)
        if q is None or p not in mR or q not in mN or not sR.get(p): continue
        z = abs(mN[q] - mR[p]) / sR[p]
        if z > worst[0]: worst = (z, p)
    return dict(conv_R=len(Rc), n_R=len(R), conv_N=len(Nc), n_N=len(N), maxz=worst[0], at=worst[1], mN=mN, sN=sN)
old = load([OLD + "/saom_main.csv", OLD + "/saom_extra.csv"]); new = load(glob.glob(NEW + "/saom_main__*.csv") + glob.glob(NEW + "/saom_extra*.csv"))
rows = []; six = ["S100", "S200", "S500", "T200", "R4", "R5"]; detail = []
for cell in sorted({k[0] for k in new}, key=lambda c: (c[0] != "N", c)):
    if (cell, "RSiena") not in old: continue
    o, n = stats(old, cell), stats(new, cell)
    rows.append(dict(model=cell, old_maxz=f"{o['maxz']:.3f}", old_at=o["at"], new_maxz=f"{n['maxz']:.3f}", new_at=n["at"], conv_RSiena_old=f"{o['conv_R']}/{o['n_R']}", conv_nwsaom_old=f"{o['conv_N']}/{o['n_N']}",
                     conv_RSiena_new=f"{n['conv_R']}/{n['n_R']}", conv_nwsaom_new=f"{n['conv_N']}/{n['n_N']}"))
    if cell in six:
        for p in o["mN"]:
            detail.append(dict(model=cell, parameter=p, nwsaom_old_mean=f"{o['mN'][p]:.5g}", nwsaom_new_mean=f"{n['mN'].get(p, float('nan')):.5g}", nwsaom_old_mean_se=f"{o['sN'].get(p, float('nan')):.5g}", nwsaom_new_mean_se=f"{n['sN'].get(p, float('nan')):.5g}"))
for name, rr in (("saom_agree_old_new.csv", rows), ("saom_six_models_old_new.csv", detail)):
    w = csv.DictWriter(open(os.path.expanduser("~/nwtest/one/results/" + name), "w", newline=""), list(rr[0])); w.writeheader(); w.writerows(rr)
for r in rows: print(r)
print(); 
for d in detail: print(d)

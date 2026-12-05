"""Part 1 summary: per cell medians, ratios, estimate agreement; check against stored nwrem rep-1 rows."""
import csv, sys, os, statistics as st, collections, math
H = os.path.expanduser("~/nwtest/more"); RAW = H + "/raw/rem173.csv"
def rd(p): return list(csv.DictReader(open(p)))
rows = rd(RAW)
def vec(s): return [float(x) if x not in ("NA", "", ".") else float("nan") for x in s.split("\t")]
def nm(s): return [x.lower() for x in s.split("\t")]
cells = collections.OrderedDict()
for r in rows:
    cells.setdefault(r["cell"], collections.defaultdict(list))[r["impl"]].append(r)
out = []; hdr = "cell,n_hessT,n_hessF,n_nwrem,med_hessT,med_hessF,med_nwrem,ratio_hessT/nwrem,ratio_hessF/nwrem,max_|dmean|/SE_relevent,coef_at_max,nwrem_conv"
out.append(hdr)
for c, d in cells.items():
    def ok(i): return [r for r in d.get(i, []) if r["status"] == "ok" and r["secs"] not in ("", "NA")]
    def med(i):
        o = ok(i); return st.median(float(r["secs"]) for r in o) if o else None
    T, F, N = ok("relevent_hessT"), ok("relevent_hessF"), ok("nwrem")
    mT, mF, mN = med("relevent_hessT"), med("relevent_hessF"), med("nwrem")
    status = {i: ",".join(sorted(set(r["status"] for r in d.get(i, [])))) for i in d}
    rT = (mT / mN) if (mT and mN) else None; rF = (mF / mN) if (mF and mN) else None
    mx, which, lldiff = None, "", None
    if T and N:
        nT = nm(T[0]["names"]); nN = nm(N[0]["names"])
        mT_est = [st.mean(vec(r["ests"])[i] for r in T) for i in range(len(nT))]
        seT = [st.mean(vec(r["ses"])[i] for r in T) for i in range(len(nT))]
        mN_est = {n: st.mean(vec(r["ests"])[i] for r in N) for i, n in enumerate(nN)}
        for i, n in enumerate(nT):
            if n in mN_est and seT[i] > 0:
                z = abs(mT_est[i] - mN_est[n]) / seT[i]
                if mx is None or z > mx: mx, which = z, n
            elif n not in mN_est: which = which or f"MISSING:{n}"
        try: lldiff = max(abs(float(a["ll"]) - float(b["ll"])) for a in T[:1] for b in N[:1])
        except: pass
    conv = f"{sum(r['converged']=='1' for r in N)}/{len(N)}"
    f = lambda x, p=4: "" if x is None else f"{x:.{p}g}"
    out.append(",".join([c, str(len(T)), str(len(F)), str(len(N)), f(mT), f(mF), f(mN), f(rT), f(rF), f(mx, 3), which, conv]) + ("  # " + str(status) if any(v != "ok" for v in status.values()) else ""))
open(H + "/results/rem173_summary.csv", "w").write("\n".join(out) + "\n"); print("\n".join(out))
# stored comparison: rep-1 nwrem rows of stored runs vs the 1.7.3 rep-1 rows
stores = {"nwrem 1.0.10 (Mac, 26-27 Oct, raw/rem.csv)": os.path.expanduser("~/nwtest/core_main/bench/raw/rem.csv"),
          "nwrem 1.2.0 (Mac, 15 Nov, raw/rem_nwrem120.csv)": os.path.expanduser("~/nwtest/core_main/bench/raw/rem_nwrem120.csv"),
          "Linux raw_linux/rem.csv": os.path.expanduser("~/nwtest/bench_run/raw_linux/rem.csv"),
          "Linux rem_v130.csv (nwrem 1.3.0)": os.path.expanduser("~/nwtest/bench_run/raw_linux/rem_v130.csv"),
          "Linux rem_v140.csv (nwrem 1.4.0)": os.path.expanduser("~/nwtest/bench_run/raw_linux/rem_v140.csv")}
new = {r["cell"]: r for r in rows if r["impl"] == "nwrem" and r["rep"] == "1" and r["status"] == "ok"}
rep = []
for label, p in stores.items():
    if not os.path.exists(p): continue
    S = {}
    for r in rd(p):
        if r.get("impl", "nwrem") == "nwrem" and str(r["rep"]) == "1" and r["status"] == "ok": S[r["cell"]] = r
    vers = collections.Counter((r.get("info") or r.get("version") or "")[:22] for r in S.values())
    n_id = 0; diffs = []
    for c, a in new.items():
        if c not in S: continue
        b = S[c]
        if nm(a["names"]) != nm(b["names"]): diffs.append((c, "names differ")); continue
        va, vb = vec(a["ests"]), vec(b["ests"]); sa, sb = vec(a["ses"]), vec(b["ses"])
        dmax = max(abs(x - y) / max(abs(x), abs(y), 1e-12) for x, y in zip(va, vb))
        dsmax = max(abs(x - y) / max(abs(x), abs(y), 1e-12) for x, y in zip(sa, sb))
        if va == vb and sa == sb: n_id += 1
        else: diffs.append((c, f"max rel diff ests {dmax:.2e} ses {dsmax:.2e}"))
    rep.append(f"## {label}: {len(S)} stored rep-1 rows ({dict(vers)}); compared {len([c for c in new if c in S])}; identical {n_id}; differing {len(diffs)}")
    rep += ["   " + c + ": " + d for c, d in diffs]
open(H + "/results/rem173_vs_stored.txt", "w").write("\n".join(rep) + "\n"); print("\n".join(rep[:60]))

"""Compare raw/rem173_procs1.csv (new, `set processors 1`) with the stored nwrem rows of raw/rem173.csv. -> resultsC/C1_nwrem_procs1_vs_old.csv"""
import csv, os, statistics as st
H = os.environ["BENCH"]
old = [r for r in csv.DictReader(open(H + "/raw/rem173.csv")) if r["impl"] == "nwrem"]; new = list(csv.DictReader(open(H + "/raw/rem173_procs1.csv")))
def grp(rows, k): 
    d = {}
    for r in rows:
        if r["status"] == "ok": d.setdefault(r["cell"], {})[int(r["rep"])] = r
    return d
O, N = grp(old, 0), grp(new, 0); out = []
for c in O:
    o, n = O[c], N.get(c, {})
    mo = st.median(float(r["secs"]) for r in o.values()); mn = st.median(float(r["secs"]) for r in n.values()) if n else float("nan")
    same = [r for r in n if r in o]
    est = all(n[r]["ests"] == o[r]["ests"] for r in same); se = all(n[r]["ses"] == o[r]["ses"] for r in same); ll = all(n[r]["ll"] == o[r]["ll"] for r in same)
    out.append(dict(cell=c, reps_old=len(o), reps_new=len(n), median_old_s=f"{mo:.4f}", median_new_s=f"{mn:.4f}", ratio_new_over_old=f"{mn/mo:.3f}", estimates_identical=est, ses_identical=se, ll_identical=ll,
                    max_rel_diff_est=max((abs(float(a) - float(b)) / max(abs(float(b)), 1e-300) for r in same for a, b in zip(n[r]["ests"].split("\t"), o[r]["ests"].split("\t"))), default=0)))
w = csv.DictWriter(open(H + "/resultsC/C1_nwrem_procs1_vs_old.csv", "w", newline=""), list(out[0])); w.writeheader(); w.writerows(out)
for o in out: print(o["cell"].ljust(30), o["reps_old"], o["reps_new"], o["median_old_s"], o["median_new_s"], o["ratio_new_over_old"], o["estimates_identical"], o["ses_identical"], o["ll_identical"], "%.1e" % o["max_rel_diff_est"])

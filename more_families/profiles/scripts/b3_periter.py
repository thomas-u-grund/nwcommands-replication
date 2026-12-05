"""B.3: time per EE iteration (one iteration = 1000 proposals in both programs) from the benchmark data + checks of the iteration counts.
ALAAMEE: fit_ee_<run>.out 'secs' (one EE run = Algorithm S (100 iterations) + 50,000 EE iterations; theta file rows checked); nwalaam: raw/nwalaam.csv ee10 secs / (10 runs x 50,000)."""
import os, glob, csv, statistics as st, re
B = os.environ["BENCH"]; out = []
A = {}
for d in sorted(glob.glob(B + "/alaam/work/main/*_ee_s*")):
    model = os.path.basename(d).split("_")[0]
    for f in glob.glob(d + "/fit_ee_*.out"):
        t = dict(l.rstrip("\n").split("\t") for l in open(f)); run = re.search(r"fit_ee_(\d+)", f)[1]
        th = f"{d}/theta_values_net_{run}.txt"
        rows = sum(1 for _ in open(th)) if os.path.exists(th) else 0
        last = open(th).read().strip().splitlines()[-1].split()[0] if rows else ""
        A.setdefault(model, []).append((float(t["secs"]), int(t["eeiter"]), rows, last))
N = {}
for r in csv.DictReader(open(B + "/raw/nwalaam.csv")):
    if r["method"] == "ee10" and r["status"] == "ok" and r["secs"]: N.setdefault(r["model"], []).append(float(r["secs"]))
for m in sorted(set(A) | set(N)):
    a = A.get(m, []); n = N.get(m, [])
    row = dict(model=m, alaamee_runs=len(a), alaamee_ms_per_iter_median=f"{1000*st.median(x[0] for x in a)/50000:.2f}" if a else "", alaamee_ms_per_iter_min=f"{1000*min(x[0] for x in a)/50000:.2f}" if a else "", alaamee_ms_per_iter_max=f"{1000*max(x[0] for x in a)/50000:.2f}" if a else "",
               alaamee_eeiter_all_50000=all(x[1] == 50000 for x in a) if a else "", alaamee_theta_rows=sorted({x[2] for x in a}), alaamee_last_t=sorted({x[3] for x in a}),
               nwalaam_fits=len(n), nwalaam_us_per_iter_median=f"{1e6*st.median(n)/(10*50000):.1f}" if n else "", nwalaam_us_per_iter_min=f"{1e6*min(n)/(10*50000):.1f}" if n else "", nwalaam_us_per_iter_max=f"{1e6*max(n)/(10*50000):.1f}" if n else "")
    if a and n: row["ratio_alaamee_over_nwalaam"] = f"{(1000*st.median(x[0] for x in a)/50000)/(1e3*st.median(n)/(10*50000)):.0f}"
    out.append(row); print(row)
w = csv.DictWriter(open(B + "/resultsB/B3_per_iteration.csv", "w", newline=""), sorted({k for r in out for k in r}, key=lambda k: list(out[0]).index(k) if k in out[0] else 99)); w.writeheader(); w.writerows(out)

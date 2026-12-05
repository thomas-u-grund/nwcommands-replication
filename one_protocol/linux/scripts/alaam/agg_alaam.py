"""Part 2 aggregation: ALAAMEE (SA, EE with 10 runs) vs nwalaam (SA, EE runs(10), EE runs(30)). Writes results/alaam_*.csv and results/alaam_summary.md"""
import os, sys, csv, glob, re, subprocess, statistics as st, collections, json
H = os.path.expanduser("~/nwtest/more"); sys.path.insert(0, H + "/scripts/alaam")
from common import MODELS
W = H + "/alaam/work/main"; RES = H + "/results"
ORDER = ["K1", "L1", "G1", "S50", "S100", "S200", "S500"]
SEEDS = [1, 2, 3, 4, 5]
env = dict(os.environ, R_LIBS_USER=f"{H}/Rlib:{os.path.expanduser('~/R/x86_64-pc-linux-gnu-library/4.6')}")
def kv(p):
    d = {}
    for l in open(p):
        if "\t" in l.rstrip("\n"): k, v = l.rstrip("\n").split("\t", 1); d[k] = v
    return d
def f(x):
    try: return float(x)
    except: return float("nan")
rows = []   # (model, program, seed, secs, converged, [est], [se], [tratio], extra)
# ALAAMEE SA
for m in ORDER:
    for s in SEEDS:
        p = f"{W}/{m}_sa_s{s}/fit_sa_0.out"
        if not os.path.exists(p): continue
        d = kv(p); n = len(MODELS[m]["effects"])
        est = [f(x) for x in d.get("ests", "").split("\t")] if d.get("ests") else [float("nan")] * n
        se = [f(x) for x in d.get("ses", "").split("\t")] if d.get("ses") else [float("nan")] * n
        tr = [f(x) for x in d.get("tratios", "").split("\t")] if d.get("tratios") else [float("nan")] * n
        rows.append((m, "ALAAMEE-SA", s, f(d.get("est_secs") or d["secs"]), int(d.get("converged", "0") or 0), est, se, tr, {"sa_runs": d.get("sa_runs")}))
# ALAAMEE EE (10 runs): R covariance script
for m in ORDER:
    for s in SEEDS:
        dd = f"{W}/{m}_ee_s{s}"; runs = sorted(glob.glob(dd + "/fit_ee_*.out"))
        if len(runs) < 10: continue
        cache = dd + "/cov.txt"
        if not os.path.exists(cache):
            r = subprocess.run(["taskset", "-c", "16", "Rscript", H + "/alaam/ALAAMEE/R/computeALAMEEcovariance.R", "theta_values_net", "dzA_values_net"], cwd=dd, env=env, capture_output=True, text=True)
            open(cache, "w").write(r.stdout); open(dd + "/cov.err", "w").write(r.stderr)
        txt = open(cache).read(); pooled = txt.split("Pooled")[-1]
        est, se, tr = [], [], []
        for ln in pooled.splitlines():
            t = ln.split()
            if len(t) in (5, 6) and re.match(r"^-?[0-9.eE+-]+$|^NA$", t[1]) and (len(t) == 5 or t[5] == "*"): est.append(f(t[1])); se.append(f(t[3])); tr.append(f(t[4]))
        mm = re.search(r"ConvergedRuns (\d+)", txt); tot = re.search(r"TotalRuns (\d+)", txt)
        secs = [f(kv(p)["secs"]) for p in runs]
        n = len(MODELS[m]["effects"])
        if len(est) != n: est, se, tr = [float("nan")] * n, [float("nan")] * n, [float("nan")] * n
        rows.append((m, "ALAAMEE-EE10", s, sum(secs), int(mm.group(1)) if mm else 0, est, se, tr, {"run_median_secs": st.median(secs), "converged_runs": mm.group(1) if mm else "", "total_runs": tot.group(1) if tot else ""}))
# nwalaam
p = H + "/raw/nwalaam.csv"
if os.path.exists(p):
    for r in csv.DictReader(open(p)):
        prog = {"sa": "nwalaam-SA", "ee10": "nwalaam-EE10", "ee30": "nwalaam-EE30"}[r["method"]]
        n = len(MODELS[r["model"]]["effects"])
        if r["status"] != "ok" or not r["ests"]:
            rows.append((r["model"], prog, int(r["seed"]), f(r["secs"]), 0, [float("nan")] * n, [float("nan")] * n, [float("nan")] * n, {"status": r["status"], "rc": r["rc"]})); continue
        rows.append((r["model"], prog, int(r["seed"]), f(r["secs"]), int(float(r["converged"] or 0)), [f(x) for x in r["ests"].split("\t")], [f(x) for x in r["ses"].split("\t")], [f(x) for x in r["tratios"].split("\t")] if r["tratios"] else [], {"runs_used": r["runs_used"]}))
with open(RES + "/alaam_fits.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["model", "program", "seed", "secs", "converged", "effects", "estimates", "std_errors", "tratios", "extra"])
    for m, pr, s, sec, cv, e, se, tr, ex in rows:
        w.writerow([m, pr, s, sec, cv, " ".join(MODELS[m]["effects"]), " ".join(f"{x:.5g}" for x in e), " ".join(f"{x:.5g}" for x in se), " ".join(f"{x:.4g}" for x in tr), json.dumps(ex)])
by = collections.defaultdict(list)
for r in rows: by[(r[0], r[1])].append(r)
def nanmean(v): v = [x for x in v if x == x]; return st.mean(v) if v else float("nan")
def nansd(v): v = [x for x in v if x == x]; return st.stdev(v) if len(v) > 1 else float("nan")
out = ["# Part 2: nwalaam 1.4.2 vs ALAAMEE (23b80aa)", ""]
EXACT = {"K1": ([0.535, -0.832, 1.461], [0.941, 0.295, 0.394])}
pairs = [("nwalaam-SA", "ALAAMEE-SA"), ("nwalaam-EE10", "ALAAMEE-EE10"), ("nwalaam-EE30", "ALAAMEE-EE10")]
table = ["| model | program | n ok/seeds | converged | median s | ratio ALAAMEE/nwalaam |", "|---|---|---|---|---|---|"]
diffs = ["| model | comparison | max over coefficients of |mean nwalaam - mean ALAAMEE| / mean ALAAMEE SE | at coefficient | seed spread (SD of estimate over seeds), nwalaam / ALAAMEE, at that coefficient |", "|---|---|---|---|---|"]
for m in ORDER:
    effs = MODELS[m]["effects"]
    for pr in ["ALAAMEE-SA", "nwalaam-SA", "ALAAMEE-EE10", "nwalaam-EE10", "nwalaam-EE30"]:
        R = by.get((m, pr), [])
        if not R: continue
        secs = [r[3] for r in R if r[3] == r[3]]; ok = [r for r in R if r[5] and r[5][0] == r[5][0]]
        ref = {"nwalaam-SA": "ALAAMEE-SA", "nwalaam-EE10": "ALAAMEE-EE10", "nwalaam-EE30": "ALAAMEE-EE10"}.get(pr)
        ratio = ""
        if ref and by.get((m, ref)): ratio = f"{st.median(r[3] for r in by[(m, ref)]) / st.median(secs):.1f}" if secs else ""
        conv_den = (10 * len(R)) if ("EE10" in pr and pr.startswith("ALAAMEE")) else len(R)
        table.append(f"| {m} | {pr} | {len(ok)}/{len(R)} | {sum(r[4] for r in R)}/{conv_den} | {st.median(secs):.3g} | {ratio} |")
    for a, b in pairs:
        A, B = by.get((m, a), []), by.get((m, b), [])
        if not A or not B: continue
        best = (-1, "", 0, 0)
        for j, e in enumerate(effs):
            ea = nanmean([r[5][j] for r in A]); eb = nanmean([r[5][j] for r in B]); sb = nanmean([r[6][j] for r in B])
            if sb == sb and sb > 0 and ea == ea and eb == eb:
                z = abs(ea - eb) / sb
                if z > best[0]: best = (z, e, nansd([r[5][j] for r in A]), nansd([r[5][j] for r in B]))
        diffs.append(f"| {m} | {a} vs {b} | {best[0]:.3f} | {best[1]} | {best[2]:.3g} / {best[3]:.3g} |")
out += ["## Time and convergence", "", *table, "", "## Agreement of the mean estimates (5 seeds)", "", *diffs, ""]
# per coefficient detail
out += ["## Per coefficient (mean over seeds; SE = mean of the standard errors)", ""]
for m in ORDER:
    effs = MODELS[m]["effects"]
    out += [f"### {m} ({', '.join(effs)})", "", "| effect | " + " | ".join(p for p in ["ALAAMEE-SA", "nwalaam-SA", "ALAAMEE-EE10", "nwalaam-EE10", "nwalaam-EE30"] if by.get((m, p))) + (" | exact ML" if m in EXACT else "") + " |", "|---|" + "---|" * (len([p for p in ["ALAAMEE-SA", "nwalaam-SA", "ALAAMEE-EE10", "nwalaam-EE10", "nwalaam-EE30"] if by.get((m, p))]) + (1 if m in EXACT else 0))]
    for j, e in enumerate(effs):
        cells = []
        for p in ["ALAAMEE-SA", "nwalaam-SA", "ALAAMEE-EE10", "nwalaam-EE10", "nwalaam-EE30"]:
            R = by.get((m, p))
            if not R: continue
            cells.append(f"{nanmean([r[5][j] for r in R]):.3f} (se {nanmean([r[6][j] for r in R]):.3f}; sd {nansd([r[5][j] for r in R]):.3f})")
        if m in EXACT: cells.append(f"{EXACT[m][0][j]} (se {EXACT[m][1][j]})")
        out.append(f"| {e} | " + " | ".join(cells) + " |")
    out.append("")
open(RES + "/alaam_summary.md", "w").write("\n".join(out) + "\n"); print("\n".join(out[:60]))

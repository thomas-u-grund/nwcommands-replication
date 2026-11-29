import csv, os, sys, statistics as st, math, collections
NEW = r"C:\Users\<user>\bench_v339\B\raw_windows_r46"
OLD = r"C:\Users\<user>\bench_v339\repl\timings\second_machine\raw_windows_r46"
OUT = r"C:\Users\<user>\bench_v339\B\analysis"
FILES = ["dynam", "saom_main", "saom_extra", "ergm", "lsm", "sbm", "sbm_optblas"]
NWIMPL = {"nwdynam", "nwsaom", "nwergm", "nwergm_noll", "nwlsm", "nwsbm"}

def load(d, f):
    with open(os.path.join(d, f + ".csv"), newline="") as fh:
        return list(csv.DictReader(fh))

def fnum(s):
    try: return float(s)
    except: return float("nan")

def key(r): return (r["cell"], r["impl"], r["rep"])
def med(x): return st.median(x) if x else float("nan")
def gm(x):
    x = [v for v in x if v > 0 and not math.isnan(v)]
    return math.exp(sum(math.log(v) for v in x) / len(x)) if x else float("nan")

def vec(s): return [fnum(t) for t in s.split("\t")] if s else []

lines = []; P = lines.append
summ = []; ratios = {}
for f in FILES:
    n, o = load(NEW, f), load(OLD, f)
    status = collections.Counter(r["status"] for r in n)
    conv0 = sorted("%s/%s#%s" % key(r) for r in n if r["status"] == "ok" and r["converged"] == "0")
    P("## %s: new rows=%d (old %d), status=%s" % (f, len(n), len(o), dict(status)))
    P("   converged=0 (new): %s" % conv0)
    om = {key(r): r for r in o}
    same_e = diff_e = same_c = diff_c = nomatch = 0; maxrel = collections.defaultdict(float); diffs = []
    for r in n:
        m = om.get(key(r))
        if m is None or r["status"] != "ok" or m["status"] != "ok":
            nomatch += 1; continue
        if r["converged"] == m["converged"]: same_c += 1
        else: diff_c += 1; diffs.append(("conv", key(r), m["converged"], r["converged"]))
        if r["ests"] == m["ests"] and r["ses"] == m["ses"]: same_e += 1
        else:
            diff_e += 1
            a, b = vec(r["ests"]) + vec(r["ses"]), vec(m["ests"]) + vec(m["ses"])
            if len(a) != len(b): rel = float("inf")
            else:
                rel = max([abs(x - y) / max(abs(y), 1e-12) for x, y in zip(a, b) if not (math.isnan(x) and math.isnan(y))] or [0.0])
            maxrel[(r["impl"])] = max(maxrel[r["impl"]], rel)
            diffs.append(("est", key(r), rel))
    P("   matched cell/impl/rep: estimates+SE byte-identical %d, differ %d; converged flag same %d, differ %d; unmatched/non-ok %d" % (same_e, diff_e, same_c, diff_c, nomatch))
    if maxrel: P("   max relative difference (est/SE) by impl where different: %s" % {k: ("%.3g" % v) for k, v in maxrel.items()})
    for d in diffs[:60]: P("     DIFF " + str(d))
    if len(diffs) > 60: P("     ... %d more" % (len(diffs) - 60))
    # timing medians
    def meds(rows):
        d = collections.defaultdict(list)
        for r in rows:
            if r["status"] == "ok": d[(r["cell"], r["impl"])].append(fnum(r["secs"]))
        return {k: med(v) for k, v in d.items()}
    mn, mo = meds(n), meds(o)
    moved = []
    for k in sorted(mn):
        if k in mo and mo[k] > 0:
            q = mn[k] / mo[k]
            if abs(q - 1) > 0.10: moved.append((k, mo[k], mn[k], q))
    P("   cell/impl medians moving >10%% vs old: %d of %d" % (len(moved), len(mn)))
    with open(os.path.join(OUT, "moved_%s.csv" % f), "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["cell", "impl", "old_median_s", "new_median_s", "new/old"])
        for k, a, b, q in moved: w.writerow([k[0], k[1], "%.4f" % a, "%.4f" % b, "%.3f" % q])
    nwmoved = [m for m in moved if m[0][1] in NWIMPL]; other = [m for m in moved if m[0][1] not in NWIMPL]
    P("      of which nw* implementations: %d, comparison programs (R side): %d" % (len(nwmoved), len(other)))
    # ratio table
    cells = sorted({k[0] for k in mn}, key=lambda c: [r["rank"] for r in n if r["cell"] == c][0:1])
    for tag, M in (("old", mo), ("new", mn)):
        for (c, i), t in M.items():
            if i in NWIMPL: continue
            nwi = [x for x in NWIMPL if (c, x) in M and ((x == "nwergm_noll") == (i == "ergm_noll"))]
            if nwi and M[(c, nwi[0])] > 0:
                ratios.setdefault((f, i), {}).setdefault(tag, {})[c] = t / M[(c, nwi[0])]
    P("")
P("\n# Ratio table: median(comparison program) / median(nw*) per cell; 'x' = nw* faster")
P("study / comparison program | cells | old geomean | new geomean | old min-max | new min-max | cells moving >10%")
for (f, i), d in sorted(ratios.items()):
    o, n = d.get("old", {}), d.get("new", {})
    cs = sorted(set(o) & set(n))
    mv = sum(1 for c in cs if abs(n[c] / o[c] - 1) > 0.10)
    P("%s / %s | %d | %.2f | %.2f | %.2f-%.2f | %.2f-%.2f | %d" % (f, i, len(cs), gm([o[c] for c in cs]), gm([n[c] for c in cs]), min(o[c] for c in cs), max(o[c] for c in cs), min(n[c] for c in cs), max(n[c] for c in cs), mv))
with open(os.path.join(OUT, "ratios_per_cell.csv"), "w", newline="") as fh:
    w = csv.writer(fh); w.writerow(["study", "comparison", "cell", "old_ratio", "new_ratio"])
    for (f, i), d in sorted(ratios.items()):
        for c in sorted(set(d.get("old", {})) | set(d.get("new", {}))):
            w.writerow([f, i, c, "%.3f" % d.get("old", {}).get(c, float("nan")), "%.3f" % d.get("new", {}).get(c, float("nan"))])
open(os.path.join(OUT, "comparison_report.txt"), "w").write("\n".join(lines))
print("\n".join(lines))

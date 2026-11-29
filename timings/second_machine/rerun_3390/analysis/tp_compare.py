import csv, statistics as st, collections
def ld(p, mode=None):
    d = collections.defaultdict(list)
    for r in csv.DictReader(open(p)):
        d[(r["prog"], r["model"], r["mode"])].append(float(r["us_per_step"]))
    return {k: st.median(v) for k, v in d.items()}
def stats(p):
    d = {}
    for r in csv.DictReader(open(p)):
        if r["rep"] == "1": d[(r["prog"], r["model"], r["mode"], r["interval"])] = r["stats"]
    return d
O = r"C:\Users\<user>\bench_v339\repl\timings\second_machine\tp_slope3"
N = r"C:\Users\<user>\bench_v339\tp3\results"
o = ld(O + r"\tp_slope3_windows.csv"); n = ld(N + r"\tp_slope3_windows.csv")
out = []
for k in sorted(n):
    out.append("%s old %.3f new %.3f new/old %.2f" % (k, o[k], n[k], n[k] / o[k]))
for m in ("edges", "gwesp", "triangle"):
    out.append("%s ergm/nwergm(stats) us/step ratio: old %.2f new %.2f" % (m, o[("ergm", m, "stats")] / o[("nwergm", m, "stats")], n[("ergm", m, "stats")] / n[("nwergm", m, "stats")]))
so = stats(O + r"\tp_slope3_windows_stats.csv"); sn = stats(N + r"\tp_slope3_windows_stats.csv")
same = sum(1 for k in sn if k in so and so[k] == sn[k]); tot = sum(1 for k in sn if k in so)
out.append("mean simulated statistics (rep 1): identical strings %d of %d keys; differing:" % (same, tot))
for k in sorted(sn):
    if k in so and so[k] != sn[k]: out.append("  %s\n    old %s\n    new %s" % (k, so[k][:150], sn[k][:150]))
open(r"C:\Users\<user>\bench_v339\deliver_v339\analysis\tp_slope3_comparison.txt", "w").write("\n".join(out))
print("\n".join(out))

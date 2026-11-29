"""One command for the paper's SAOM coverage sentence: main run (84 effects, 3 seeds, defaults) + follow-up with explicit parameters (avDeg 2, outMore_ego 2, primCompress 10).
Usage: python3 saom_cov_merge.py MAIN_NW_LOG MAIN_R_CSV FOLLOW_NW_LOG FOLLOW_R_CSV [FOLLOW2_NW_LOG FOLLOW2_R_CSV]   (a second follow-up replaces the lines of the same effects, e.g. primCompress with parameter 5; nwsaom logs: lines 'COV idx short seed rc secs s tconv t b x se y'; R csv: idx,short,seed,rc,secs,tconv,b,se[,parm])
Agreement: median over the seeds of the coefficient in each program; difference / median RSiena SE <= 0.5.  Effects that failed (rc != 0 or no estimate) are dropped from the comparison."""
import csv, re, sys, collections, statistics as st
def num(x):
    try: return float(x)
    except Exception: return None
def nw(log):
    d = collections.defaultdict(list)
    for l in open(log, errors="replace"):
        m = re.match(r"COV (\d+) (\S+) (\d+) rc (\d+) secs\s+([\d.]+) tconv\s+(\S+) b\s+(\S+) se\s+(\S*)", l)
        if m: d[(int(m.group(1)), m.group(2))].append(dict(rc=int(m.group(4)), b=num(m.group(7)), se=num(m.group(8))))
    return d
def rr(path):
    d = collections.defaultdict(list)
    for r in csv.DictReader(l for l in open(path) if not l.startswith("#")): d[(int(r["idx"]), r["short"])].append(dict(rc=int(r["rc"]), b=num(r["b"]), se=num(r["se"])))
    return d
def table(N, R):
    out = {}
    for k in sorted(N):
        nb = [x["b"] for x in N[k] if x["rc"] == 0 and x["b"] is not None]; rb = [x["b"] for x in R.get(k, []) if x["rc"] == 0 and x["b"] is not None]
        rs = [x["se"] for x in R.get(k, []) if x["rc"] == 0 and x["se"] is not None]
        d = abs(st.median(nb) - st.median(rb)) / st.median(rs) if nb and rb and rs else None
        out[k[1]] = dict(nw_rc=sorted({x["rc"] for x in N[k]}), nw_n=len(nb), r_n=len(rb), r_se=bool(rs), nw_b=st.median(nb) if nb else None, r_b=st.median(rb) if rb else None, d=d)
    return out
main = table(nw(sys.argv[1]), rr(sys.argv[2])); follow = table(nw(sys.argv[3]), rr(sys.argv[4]))
final = dict(main); final.update({k: v for k, v in follow.items()})   # the follow-up replaces the main-run line of the same effect
follow2 = {}
if len(sys.argv) >= 7:
    follow2 = table(nw(sys.argv[5]), rr(sys.argv[6])); final.update(follow2)   # the second follow-up replaces the first (record of the failing lines stays in the input files)
print("effects:", len(final), "(main run %d, replaced by the follow-up: %s; by the second follow-up: %s)" % (len(main), sorted(follow), sorted(follow2)))
both = {k: v for k, v in final.items() if v["nw_n"] and v["r_n"]}
withse = {k: v for k, v in both.items() if v["d"] is not None}
ag = {k: v for k, v in withse.items() if v["d"] <= 0.5}
print("estimates in both programs:", len(both)); print("with an RSiena SE:", len(withse), "; within 0.5 SE:", len(ag))
print("not within 0.5 SE:", {k: (round(v["nw_b"], 3), round(v["r_b"], 3), round(v["d"], 2)) for k, v in withse.items() if v["d"] > 0.5})
print("both programs, no RSiena SE:", [k for k, v in both.items() if v["d"] is None])
print("nwsaom failed:", {k: v["nw_rc"] for k, v in final.items() if not v["nw_n"]}, "; RSiena failed:", [k for k, v in final.items() if not v["r_n"]])
print("follow-up lines:", {k: (v["nw_rc"], v["nw_b"], v["r_b"], v["d"]) for k, v in {**follow, **follow2}.items()})

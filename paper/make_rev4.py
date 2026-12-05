"""Tables of the arrangement with remverse as main comparator for relational events.  Run after make_revised.py: python3 make_rev4.py"""
import contextlib, io, os, csv, statistics as st, collections
# importing make_tables_more writes its tables again in their first layout: keep what is there
_T = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tables")
_keep = {f: open(os.path.join(_T, f)).read() for f in os.listdir(_T) if f.endswith(".tex")}
with contextlib.redirect_stdout(io.StringIO()):
    import make_tables_more as M
for _f, _s in _keep.items(): open(os.path.join(_T, _f), "w").write(_s)
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, "tables"); RV = os.path.join(os.path.dirname(HERE), "more_families", "remverse", "raw")
rows = []
for f in ("rv_fixed.csv", "rv2.csv"): rows += list(csv.DictReader(open(os.path.join(RV, f))))
assert len(rows) == 150 and all(r["status"] == "ok" for r in rows)
g = collections.defaultdict(list)
for r in rows: g[(r["cell"][:2], r["cell"][r["cell"].index("_e") + 1:])].append(r)
def info(r, k): return float(r["info"].split(k + "=")[1].split()[0].rstrip(";"))
C = {}
for k, v in g.items():
    assert len(v) == 5
    m = M.REM[k]; t = st.median(float(r["secs"]) for r in v)
    C[k] = dict(total=t, prep=st.median(info(r, "t_prep") for r in v), est=st.median(info(r, "t_est") for r in v), mb=max(info(r, "maxrss_MB") for r in v),
                conv=sum(r["converged"] == "1" for r in v), iters=st.median(int(r["iters"]) for r in v), nw=m["mN"], rel=m["mT"], ratio=t / m["mN"])
ORDER = [(s, z) for s in M.SETS for z in M.SIZES]
assert sorted(ORDER) == sorted(C)
RATIOS = [C[k]["ratio"] for k in ORDER]; CONV = [C[k]["ratio"] for k in ORDER if C[k]["conv"] == 5]
FITS = sum(C[k]["conv"] for k in ORDER)
def th(x): return "{:,.0f}".format(x).replace(",", "{,}")
def rat(x): return "%.1f" % x if x < 100 else th(x)
body = []
for s in M.SETS:
    for i, z in enumerate(M.SIZES):
        c = C[(s, z)]
        body.append("%s & %s & %s & %s & %s & %s & %s & %s & %s & %d/5 \\\\" % ("R" + s[1:] if i == 0 else "", M.SIZES[z], M.fsec(c["prep"]), M.fsec(c["est"]), M.fsec(c["total"]),
                    M.fsec(c["rel"]) if c["rel"] else "timeout", M.fsec(c["nw"]), rat(c["ratio"]), th(c["mb"]), c["conv"]))
    body.append("\\hline")
head = ("\\begin{tabular}{llrrrrrrrr}\n\\hline\n & & \\multicolumn{3}{c}{\\pkg{remverse} (s)} & \\pkg{relevent} & \\pkg{nwrem} & & peak & \\\\\n"
        "set & events / actors & prepare & estimate & total & (s) & (s) & ratio & MB & converged \\\\\n\\hline\n")
open(os.path.join(OUT, "remverse.tex"), "w").write(head + "\n".join(body) + "\n\\end{tabular}\n")
# selected cells for the paper: smallest and largest size of every set of effects
key = ["\\begin{tabular}{@{}L{4.2cm}R{2.1cm}R{1.0cm}R{1.1cm}R{1.0cm}R{1.3cm}R{1.0cm}R{1.4cm}@{}}", "\\toprule",
       " & & \\pkg{nwrem} & \\multicolumn{2}{c}{\\pkg{remverse}} & \\multicolumn{2}{c}{\\pkg{relevent}} & \\pkg{remverse} \\\\",
       "\\cmidrule(lr){4-5}\\cmidrule(lr){6-7}", "effect set & events / actors & time & time & ratio & time & ratio & converged \\\\", "\\midrule"]
for s, name in M.SETS.items():
    for i, z in enumerate(("e200", "e20000")):
        c = C[(s, z)]
        key.append("%s & %s & %s & %s & %s & %s & %s & %d/5 \\\\" % (name if i == 0 else "", M.SIZES[z], M.fsec(c["nw"]), M.fsec(c["total"]), rat(c["ratio"]),
                   (th(c["rel"]) if c["rel"] >= 1000 else M.fsec(c["rel"])) if c["rel"] else "timeout", rat(c["rel"] / c["nw"]) if c["rel"] else "--", c["conv"]))
    if s != "S5": key.append("\\addlinespace[2pt]")
open(os.path.join(OUT, "rem_key.tex"), "w").write("\n".join(key + ["\\bottomrule", "\\end{tabular}"]) + "\n")
MED, LO, HI = st.median(RATIOS), min(RATIOS), max(RATIOS)
t = open(os.path.join(OUT, "summary_short.tex")).read().split("\n")
i = [k for k, l in enumerate(t) if l.startswith("relevent (Hessian) vs nwrem")]; assert len(i) == 1
t.insert(i[0], "remverse vs nwrem & 30/30 & %.0f & %.1f--%s & %d/150 & 150/150 & all 150 returned; coefficients within 0.0025 SE of \\pkg{nwrem} \\\\" % (MED, LO, "%.0f" % HI, FITS))
open(os.path.join(OUT, "summary_short4.tex"), "w").write("\n".join(t))
t = open(os.path.join(OUT, "summary.tex")).read().split("\n")
i = [k for k, l in enumerate(t) if l.startswith("relevent (Hessian) vs nwrem")]; assert len(i) == 1
t.insert(i[0], "remverse vs nwrem & 30/30 & %.0f & %.1f--%.0f & coefficients within 0.0025 SE of nwrem \\\\" % (MED, LO, HI))
open(os.path.join(OUT, "summary4.tex"), "w").write("\n".join(t))
if __name__ == "__main__":
    print("remverse/nwrem: median %.1f range %.1f %.1f; converged cells %d median %.1f; fits converged %d" % (MED, LO, HI, len(CONV), st.median(CONV), FITS))
    print("total s", min(c["total"] for c in C.values()), max(c["total"] for c in C.values()), "MB", max(c["mb"] for c in C.values()))
    print("prep share", min(c["prep"] / c["total"] for c in C.values()), max(c["prep"] / c["total"] for c in C.values()))
    print("iterations", min(c["iters"] for c in C.values()), max(c["iters"] for c in C.values()))
    NOREIFY = [st.median(float(r["secs"]) - info(r, "t_remify") for r in g[k]) / C[k]["nw"] for k in ORDER]
    print("without remify: median ratio %.1f; remify at most %.3f s" % (st.median(NOREIFY), max(info(r, "t_remify") for r in rows)))
    q = [c["rel"] / c["total"] for c in C.values() if c["rel"]]; print("relevent/remverse", len(q), min(q), max(q))
    ll = {}
    nw = collections.defaultdict(list)
    for r in csv.DictReader(open(os.path.join(os.path.dirname(HERE), "more_families", "raw", "rem_one.csv"))):
        if r["impl"] == "nwrem" and r["status"] == "ok": nw[(r["cell"][:2], r["cell"][r["cell"].index("_e") + 1:])].append(r)
    d = [abs(st.mean(float(r["ll"]) for r in g[k]) - st.mean(float(r["ll"]) for r in nw[k])) for k in ORDER]
    dc = [abs(st.mean(float(r["ll"]) for r in g[k]) - st.mean(float(r["ll"]) for r in nw[k])) for k in ORDER if C[k]["conv"] == 5]
    print("max |dll|", max(d), "converged", max(dc))
    for k in (("S3", "e5000"), ("S4", "e5000"), ("S1", "e5000"), ("S3", "e20000"), ("S1", "e200"), ("S1", "e20000"), ("S5", "e5000_n100")): print(k, C[k])

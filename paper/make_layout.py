"""One layout for all result tables.  Runs after make_tables.py, make_tables_more.py and make_work_tables.py and writes the versions that the paper uses.
Column order everywhere: model | time in seconds (reference programs, then the Stata command) | time ratio (reference / Stata) |
agreement of the estimates | fits completed or converged (same program order) | columns of one family only."""
import contextlib, io, os, re, statistics as st
with contextlib.redirect_stdout(io.StringIO()):
    import make_tables as T, make_tables_more as M
OUT = T.OUT
def sec(x):
    if x is None: return "--"
    if x < 0.01: return "%.4f" % x
    if x < 1: return "%.3f" % x
    if x < 10: return "%.2f" % x
    if x < 100: return "%.1f" % x
    return "{:,.0f}".format(x).replace(",", "\\,")
def rat(a, b=1):
    if a is None or not b: return "--"
    x = a / b
    return "%.1f" % x if x < 100 else "{:,.0f}".format(x).replace(",", "\\,")
def diff(z): return "--" if z is None else ("<0.01" if z < 0.01 else "%.2f" % z)
def table(name, first, firstw, groups, body, w=1.5, sep=0.212):
    """groups: list of (heading, [subheadings]); body: list of rows (list of cells) or the string 'hline' or ('panel', text)."""
    n = sum(len(s) for _, s in groups)
    w = min(w, (15.4 - sum(firstw) - sep * (n + len(firstw) - 1)) / n)   # never wider than the text
    spec = "@{}" + "".join("L{%.2fcm}" % x for x in firstw) + "R{%.2fcm}" % w * n + "@{}"
    top, rules, col = [""] * len(first), [], len(first) + 1
    sub = list(first)
    for head, subs in groups:
        top.append("\\multicolumn{%d}{c}{\\scriptsize %s}" % (len(subs), head)); rules.append("\\cmidrule(lr){%d-%d}" % (col, col + len(subs) - 1)); col += len(subs); sub += ["{\\scriptsize %s}" % x for x in subs]
    L = ["\\begin{tabular}{%s}" % spec, "\\toprule", " & ".join(top) + " \\\\", "".join(rules), " & ".join(sub) + " \\\\", "\\midrule"]
    for r in body:
        if r == "hline": L.append("\\addlinespace[3pt]")
        elif isinstance(r, tuple): L.append("\\multicolumn{%d}{l}{\\textit{%s}} \\\\" % (len(first) + n, r[1]))
        else: L.append(" & ".join(r) + " \\\\")
    L += ["\\bottomrule", "\\end{tabular}"]
    open(os.path.join(OUT, name + ".tex"), "w").write("\n".join(L) + "\n")
def agree(rs_ref, rs_nw):
    """largest |difference of the mean estimates| / mean reference standard error, over parameters matched by position"""
    A = [([float(x) for x in r["ests"].split("\t")], [float(x) for x in r["ses"].split("\t")]) for r in rs_ref if r["status"] == "ok" and r["ests"] and r["ses"]]
    B = [[float(x) for x in r["ests"].split("\t")] for r in rs_nw if r["status"] == "ok" and r["ests"]]
    if not A or not B: return None
    return max(abs(st.mean(b) - st.mean(a)) / st.mean(s) for a, b, s in zip(zip(*[e for e, _ in A]), zip(*B), zip(*[s for _, s in A])))
med, conv = T.med, T.conv
# ---------------- ERGM
g = T.grp(T.rows("ergm")); body = []
for m in ("B1", "B2", "B3", "B4", "B5", "B6", "Lazega", "Mesa"):
    a, b = g.get((m, "ergm"), []), g.get((m, "nwergm"), []); a2, b2 = g.get((m + "_noll", "ergm_noll"), []), g.get((m + "_noll", "nwergm_noll"), [])
    body.append([T.NAMEMAP[m] + ": " + T.EDESC[m], sec(med(a)), sec(med(b)), rat(med(a), med(b)), diff(agree(a, b)), conv(a), conv(b), rat(med(a2), med(b2))])
table("ergm", ["Model"], [3.8], [("Time (s)", ["ergm", "nwergm"]), ("Time ratio", ["ergm"]), ("Est. diff.", ["(SE)"]), ("Converged", ["ergm", "nwergm"]), ("No log lik.", ["time ratio"])], body)
# ---------------- latent space
g = T.grp(T.rows("lsm")); body = []
def done(rs): return "%d/%d" % (len(T.secs(rs)), len(rs))
for k, n in enumerate((50, 100, 200)):
    a, b = g[("lsm_n%d" % n, "latentnet")], g[("lsm_n%d" % n, "nwlsm")]
    ic = lambda rs: st.mean(float(r["ests"].split("\t")[0]) for r in rs if r["status"] == "ok")
    ess = lambda rs: st.median(float(r["ests"].split("\t")[1]) / float(r["secs"]) for r in rs if r["status"] == "ok")
    body.append(["L%d: %d actors" % (k + 1, n), sec(med(a)), sec(med(b)), rat(med(a), med(b)), "%.3f" % abs(ic(a) - ic(b)), done(a), done(b), "%.0f" % ess(a), "%.0f" % ess(b), "%.1f" % (ess(b) / ess(a))])
table("lsm", ["Model"], [2.6], [("Time (s)", ["latent\\-net", "nwlsm"]), ("Time ratio", ["latent\\-net"]), ("Intercept", ["diff."]), ("Completed", ["latent\\-net", "nwlsm"]), ("ESS per second", ["latent\\-net", "nwlsm", "gain"])], body, 1.38)
# ---------------- block models
g = T.grp(T.rows("sbm")); body = []
for k, n in enumerate((50, 100, 200, 300)):
    c = "sbm_n%d" % n; a, b, d = g[(c, "sbm")], g[(c, "blockmodels")], g[(c, "nwsbm")]
    v = lambda rs, i: [float(r["ests"].split("\t")[i]) for r in rs if r["status"] == "ok"]
    dif = max(abs(x - y) for x in v(d, 1) for y in v(a, 1) + v(b, 1))
    q = ",".join(sorted({"%d" % x for x in v(a, 0) + v(b, 0) + v(d, 0)}))
    body.append(["B%d: %d actors" % (k + 1, n), sec(med(a)), sec(med(b)), sec(med(d)), rat(med(a), med(d)), rat(med(b), med(d)), "<0.001" if dif < 0.001 else "%.3f" % dif, done(a), done(b), done(d), q])
table("sbm", ["Model"], [2.1], [("Time (s)", ["sbm", "block\\-models", "nwsbm"]), ("Time ratio", ["sbm", "block\\-models"]), ("ICL", ["diff."]), ("Completed", ["sbm", "block\\-models", "nwsbm"]), ("Blocks", ["chosen"])], body, 1.2)
# ---------------- ALAAM
body = [("panel", "Stochastic approximation")]
for m in M.MODELS:
    v = M.AL[m]
    body.append([M.LAB[m], sec(v["saA"]), sec(v["saN"]), rat(v["saA"], v["saN"]), diff(v["zsa"]), "%d/5" % v["convA"], "%d/5" % v["convN"], "--"])
body += ["hline", ("panel", "Equilibrium expectation, 10 runs")]
for m in M.MODELS:
    v = M.AL[m]
    body.append([M.LAB[m], sec(v["eeA"]), sec(v["eeN10"]), rat(v["eeA"], v["eeN10"]), diff(v["zee"]), "--", "--", sec(v["eeN30"])])
table("alaam", ["Model"], [4.15], [("Time (s)", ["ALAAM\\-EE", "nwalaam"]), ("Time ratio", ["ALAAM\\-EE"]), ("Est. diff.", ["(SE)"]), ("Converged", ["ALAAM\\-EE", "nwalaam"]), ("Time (s)", ["nwalaam 30 runs"])], body, 1.5)
# ---------------- SAOM (all models and the selection)
g = T.grp(T.rows("saom_main") + T.rows("saom_extra")); full = []
for c in sorted({c for c, _ in g}, key=lambda c: int(T.NAMEMAP[c][1:])):
    a, b = g[(c, "RSiena")], g[(c, "nwsaom")]; lab = T.NAMEMAP[c]
    z = T.sm.get(c, "--")
    if lab == "S21": z += "$^{\\dagger}$"
    full.append([lab + ": " + T.SDESC[c], sec(med(a)), sec(med(b)), rat(med(a), med(b)), z, conv(a), conv(b)])
G = [("Time (s)", ["RSiena", "nwsaom"]), ("Time ratio", ["RSiena"]), ("Est. diff.", ["(SE)"]), ("Converged", ["RSiena", "nwsaom"])]
table("saom", ["Model"], [6.4], G, full, 1.4)
table("saom_sel", ["Model"], [6.4], G, [r for r in full if r[0].split(":")[0] in ("S1", "S2", "S8", "S9", "S14", "S16", "S19", "S21", "S22")], 1.4)
# ---------------- DyNAM
g = T.grp(T.rows("dynam")); body = []
for c in T.sel:
    a, b, d = g[(c, "gf_default")], g[(c, "gf_default_c")], g[(c, "nwdynam")]
    pp = [float(r["info"].split("preprocess_only_secs")[1].split()[0]) for r in b if "preprocess_only_secs" in r["info"]]
    s, ev, ac = c.split("_")
    lab = "%s; %s / %d" % (T.DYMAP[s], "{:,}".format(int(ev[1:])).replace(",", "{,}"), int(ac[1:]))
    body.append([lab, sec(med(a)), sec(med(b)), sec(med(d)), rat(med(a), med(d)), rat(med(b), med(d)), diff(agree(b, d)), conv(a), conv(b), done(d), sec(st.median(pp)) if pp else "--"])
table("dynam_key", ["Model; events / actors"], [2.9], [("Time (s)", ["default", "comp.", "nwdynam"]), ("Time ratio", ["default", "comp."]), ("Est. diff.", ["(SE)"]), ("Converged", ["default", "comp.", "nwdynam"]), ("Preproc.", ["(s)"])], body, 1.2, 0.141)
# ---------------- REM
def remtable(name, sizes):
    body = []
    for s in M.SETS:
        if body: body.append("hline")
        body.append(("panel", M.SETS[s]))
        for size in sizes:
            v = M.REM[(s, size)]; mT, mF, mN = v["mT"], v["mF"], v["mN"]
            word = lambda m, i: sec(m) if m is not None else ("timeout" if v["status"].get(i, {}).get("timeout") or i == "relevent_hessT" and mF is not None else "skipped")
            fin = lambda i: "%d/%d" % (v["status"].get(i, {}).get("ok", 0), sum(v["status"].get(i, {}).values()))
            body.append([size.join(("", "")) and M.SIZES[size], word(mT, "relevent_hessT"), word(mF, "relevent_hessF"), sec(mN), rat(mT, mN) if mT else "--", rat(mF, mN) if mF else "--",
                         diff(v["z"]), fin("relevent_hessT"), fin("relevent_hessF"), fin("nwrem")])
    table(name, ["Events / actors"], [2.5], [("Time (s)", ["rel.\\ Hess.", "rel.\\ no H.", "nwrem"]), ("Time ratio", ["rel.\\ Hess.", "rel.\\ no H."]), ("Est. diff.", ["(SE)"]), ("Completed", ["rel.\\ Hess.", "rel.\\ no H.", "nwrem"])], body, 1.3)
remtable("rem", ["e200", "e5000", "e20000"]); remtable("rem_full", list(M.SIZES))
# ---------------- summary
def tabrows(name):
    t = open(os.path.join(OUT, name + ".tex")).read()
    return [[c.strip() for c in l.rstrip()[:-2].split(" & ")] for l in t.splitlines() if l.rstrip().endswith("\\\\") and " & " in l]
S = tabrows("summary"); assert S[0][0].startswith("Reference program"), S[0]
body = [[r[0], r[2] + "/" + r[1], r[3], r[4], r[5]] for r in S[1:]]
L = ["\\begin{tabular}{@{}L{4.8cm}R{0.9cm}R{1.1cm}R{1.5cm}L{4.9cm}@{}}", "\\toprule", " & & \\multicolumn{2}{c}{Time ratio} & \\\\", "\\cmidrule(lr){3-4}",
     "Comparison & Cells & median & range & Agreement of estimates \\\\", "\\midrule"] + [" & ".join(r) + " \\\\" for r in body] + ["\\bottomrule", "\\end{tabular}"]
open(os.path.join(OUT, "summary.tex"), "w").write("\n".join(L) + "\n")
# ---------------- work tables: every ratio is reference / Stata
def flip(name, cols):
    """cols: list of (reference column, Stata column, ratio column), zero-based"""
    p = os.path.join(OUT, name + ".tex"); out = []
    for l in open(p).read().splitlines():
        c = [x.strip() for x in l.rstrip()[:-2].split(" & ")] if l.rstrip().endswith("\\\\") else None
        if c and c[0].startswith("S" if name == "saom_work" else "E"):
            for a, b, r in cols:
                if c[a] != "--" and c[b] != "--": c[r] = "%.2f" % (float(c[a]) / float(c[b]))
            l = " & ".join(c) + " \\\\"
        out.append(l)
    open(p, "w").write("\n".join(out) + "\n")
flip("saom_work", [(3, 4, 5)]); flip("mc_steps", [(1, 2, 3), (4, 5, 6)])
for name in ("saom_work", "mc_steps", "stata_decomp"):
    p = os.path.join(OUT, name + ".tex"); t = open(p).read()
    t = t.replace("\\begin{tabular}", "\\begin{tabular}", 1)
    h = t.split("\\hline\n")
    t = h[0] + "\\toprule\n" + h[1] + "\\midrule\n" + "".join(h[2:-1]) + "\\bottomrule\n" + h[-1]
    t = re.sub(r"\\cline\{(\d+-\d+)\}", r"\\cmidrule(lr){\1}", t)
    t = t.replace("\nmodel &", "\nModel &").replace("\nprogram & model or cell", "\nProgram & model or cell")
    open(p, "w").write(t)
print("one layout written")

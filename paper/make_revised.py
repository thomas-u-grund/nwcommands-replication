"""Tables of the revised arrangement (main_revised.tex, supplement_revised.tex).  Run after make_layout.py."""
import contextlib, io, os, collections
with contextlib.redirect_stdout(io.StringIO()):
    import make_layout as L
T, M, OUT = L.T, L.M, L.OUT
def count(rs): return sum(r["status"] == "ok" for r in rs), len(rs)
def nconv(rs):
    a, b = L.conv(rs).split("/"); return int(a), int(b)
def add(pairs):
    a = sum(p[0] for p in pairs); b = sum(p[1] for p in pairs); return "%d/%d" % (a, b)
g = T.grp(T.rows("ergm")); E = [add([nconv(g[(m, i)]) for m in ("B1", "B2", "B3", "B4", "B5", "B6", "Lazega", "Mesa")]) for i in ("ergm", "nwergm")]
g = T.grp(T.rows("lsm")); LS = [add([count(g[("lsm_n%d" % n, i)]) for n in (50, 100, 200)]) for i in ("latentnet", "nwlsm")]
g = T.grp(T.rows("sbm")); SB = {i: add([count(g[("sbm_n%d" % n, i)]) for n in (50, 100, 200, 300)]) for i in ("sbm", "blockmodels", "nwsbm")}
g = T.grp(T.rows("saom_main") + T.rows("saom_extra")); SA = [add([nconv(g[k]) for k in g if k[1] == i]) for i in ("RSiena", "nwsaom")]
g = T.grp(T.rows("dynam")); DY = [add([nconv(g[k]) for k in g if k[1] == "gf_default_c"]), add([count(g[k]) for k in g if k[1] == "nwdynam"])]
AL = ["%d/35" % sum(M.AL[m][k] for m in M.MODELS) for k in ("convA", "convN")]
def rem(i): return "%d/%d" % (sum(v["status"].get(i, {}).get("ok", 0) for v in M.REM.values()), 150)
S = {r[0]: r for r in L.tabrows("summary")}
rows = [("ergm vs nwergm", "ergm vs nwergm, default settings", E, "converged"),
        ("latentnet vs nwlsm", "latentnet vs nwlsm (1 thread)", LS, "completed"),
        ("sbm vs nwsbm$^{a}$", "sbm vs nwsbm, reference BLAS", [SB["sbm"], SB["nwsbm"]], "completed"),
        ("blockmodels vs nwsbm$^{a}$", "blockmodels vs nwsbm, reference BLAS", [SB["blockmodels"], SB["nwsbm"]], "completed"),
        ("ALAAMEE vs nwalaam, SA", "ALAAMEE vs nwalaam, stochastic approximation", AL, "converged"),
        ("RSiena vs nwsaom", "RSiena vs nwsaom", SA, "converged"),
        ("goldfish (compiled) vs nwdynam", "goldfish compiled engine vs nwdynam", DY, "conv.; returned"),
        ("relevent (Hessian) vs nwrem", "relevent (Hessian) vs nwrem", [rem("relevent_hessT"), rem("nwrem")], "finished; returned")]
agr = {"ergm vs nwergm": "within 0.09 SE (means over converged fits)",
       "latentnet vs nwlsm": "tie probabilities within 0.03 (separate chains)",
       "sbm vs nwsbm$^{a}$": "same blocks, ICL and partition", "blockmodels vs nwsbm$^{a}$": "same blocks, ICL and partition",
       "ALAAMEE vs nwalaam, SA": "within 0.13 SE of ALAAMEE", "RSiena vs nwsaom": "within 0.09 SE (means over converged fits)",
       "goldfish (compiled) vs nwdynam": "coefficients within $5\\times10^{-7}$ (common check)", "relevent (Hessian) vs nwrem": "within 0.036 SE (28 cells)"}
out = ["\\begin{tabular}{@{}L{3.5cm}R{0.8cm}R{0.9cm}R{1.35cm}R{1.15cm}R{1.15cm}L{3.9cm}@{}}", "\\toprule",
       " & & \\multicolumn{2}{c}{\\scriptsize Time ratio} & \\multicolumn{2}{c}{\\scriptsize Fits} & \\\\", "\\cmidrule(lr){3-4}\\cmidrule(lr){5-6}",
       "Comparison & Cells & {\\scriptsize median} & {\\scriptsize range} & {\\scriptsize reference} & {\\scriptsize Stata} & Agreement of estimates \\\\", "\\midrule"]
for name, key, fits, _ in rows:
    r = S[key]; out.append(" & ".join([name, r[1], r[2], r[3], fits[0], fits[1], agr[name]]) + " \\\\")
out += ["\\bottomrule", "\\end{tabular}"]
open(os.path.join(OUT, "summary_short.tex"), "w").write("\n".join(out) + "\n")
# DyNAM: nwdynam reports no convergence status, so its column is not headed "Converged"
t = open(os.path.join(OUT, "dynam_key.tex")).read()
a, b = "\\multicolumn{3}{c}{\\scriptsize Converged}", "\\cmidrule(lr){8-10}"
assert a in t and b in t
t = t.replace(a, "\\multicolumn{2}{c}{\\scriptsize Converged} & \\multicolumn{1}{c}{\\scriptsize Returned}").replace(b, "\\cmidrule(lr){8-9}\\cmidrule(lr){10-10}")
open(os.path.join(OUT, "dynam_key_rev.tex"), "w").write(t)
for n, k, f, w in rows: print(n, f, w)
# all 30 DyNAM cells in the layout of the short table (supplement)
g = T.grp(T.rows("dynam")); body = []
import statistics as st
for c in sorted({c for c, _ in g}, key=lambda c: (c.split("_")[0], int(c.split("_")[1][1:]), int(c.split("_")[2][1:]))):
    a, b, d = g[(c, "gf_default")], g[(c, "gf_default_c")], g[(c, "nwdynam")]
    pp = [float(r["info"].split("preprocess_only_secs")[1].split()[0]) for r in b if "preprocess_only_secs" in r["info"]]
    s, ev, ac = c.split("_")
    lab = "%s; %s / %d" % (T.DYMAP[s], "{:,}".format(int(ev[1:])).replace(",", "{,}"), int(ac[1:]))
    body.append([lab, L.sec(L.med(a)), L.sec(L.med(b)), L.sec(L.med(d)), L.rat(L.med(a), L.med(d)), L.rat(L.med(b), L.med(d)), L.diff(L.agree(b, d)), L.conv(a), L.conv(b), "%d/%d" % count(d), L.sec(st.median(pp)) if pp else "--"])
assert len(body) == 30
L.table("dynam_all", ["Model; events / actors"], [2.9], [("Time (s)", ["default", "comp.", "nwdynam"]), ("Time ratio", ["default", "comp."]), ("Est. diff.", ["(SE)"]), ("Converged", ["default", "comp.", "nwdynam"]), ("Preproc.", ["(s)"])], body, 1.2, 0.141)
t = open(os.path.join(OUT, "dynam_all.tex")).read()
t = t.replace("\\multicolumn{3}{c}{\\scriptsize Converged}", "\\multicolumn{2}{c}{\\scriptsize Converged} & \\multicolumn{1}{c}{\\scriptsize Returned}").replace("\\cmidrule(lr){8-10}", "\\cmidrule(lr){8-9}\\cmidrule(lr){10-10}")
open(os.path.join(OUT, "dynam_all.tex"), "w").write(t)

"""Figures of the arrangement with remverse as main comparator for relational events, all in grey.  Run after make_rev4.py's inputs exist: python3 make_figures_rev4.py
fig_agreement and fig_times (main text); fig_gof4, fig_overview4 and fig_where4 (supplement)."""
import contextlib, io, os, csv, math, itertools, collections, statistics as st
with contextlib.redirect_stdout(io.StringIO()):
    import make_figures as F, make_tables as T, make_rev4 as V
import matplotlib.pyplot as plt, matplotlib.ticker
from matplotlib.lines import Line2D
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE); OUT = F.OUT; PREV = os.environ.get("PREVIEW")
INK, MUTE, GRID, DOT, MID, LIGHT = "#111111", "#7a7a7a", "#d9d9d9", "#262626", "#8c8c8c", "#bfbfbf"
def save(fig, name, dpi=300):
    fig.savefig(os.path.join(OUT, name + ".pdf"), dpi=dpi)
    if PREV: fig.savefig(os.path.join(PREV, name + ".png"), dpi=150)
    plt.close(fig)
def clean(ax):
    for s in ("top", "right"): ax.spines[s].set_visible(False)
def fl(x):
    try: v = float(x); return None if math.isnan(v) else v
    except ValueError: return None
def mean(vs):
    v = [x for x in vs if x is not None]; return st.mean(v) if v else None
# ------------------------------------------------------------ estimates of both programs
src = open(os.path.join(REPO, "scripts", "benchmark", "summarize.py")).read().replace("os.makedirs(SUM, exist_ok=True)", "")
SM = dict(__name__="sm", __file__=os.path.join(REPO, "scripts", "benchmark", "summarize.py")); exec(src, SM)
def positional(ref, nw):
    A = [r for r in ref if r["status"] == "ok" and r["ests"]]; B = [r for r in nw if r["status"] == "ok" and r["ests"]]
    col = lambda rs: [mean(c) for c in zip(*[[fl(x) for x in r["ests"].split("\t")] for r in rs])]
    return list(zip(col(A), col(B))) if A and B else []
P = {}
g = T.grp(T.rows("ergm")); P["ERGM"] = [p for m in ("B1", "B2", "B3", "B4", "B5", "B6", "Lazega", "Mesa") for p in positional(g[(m, "ergm")], g[(m, "nwergm")])]
g = T.grp(T.rows("saom_main") + T.rows("saom_extra")); P["SAOM"] = []
for m in sorted({c for c, _ in g}):
    R, N = ([SM["params"](r) for r in g[(m, i)] if r["status"] == "ok" and r["converged"] == "1"] for i in ("RSiena", "nwsaom"))
    if m.startswith("X"): pm = list({**SM["EFF"][m], **SM["rate_map"](m)}.items())
    else:
        nwn = {SM["canon_nw"](k): k for k in N[0]}; pm = [(k, nwn[k]) for k in R[0] if k in nwn]
    assert len(pm) == len(R[0]), m
    P["SAOM"] += [(mean([p[a][0] for p in R]), mean([p[b][0] for p in N])) for a, b in pm]
LS = list(csv.DictReader(open(os.path.join(F.RES, "agreement_lsm_pairs.csv"))))
P["Latent space"] = [(float(r["latentnet"]), float(r["nwlsm"])) for r in LS]
P["Stochastic block"] = []
for n in (50, 100, 200, 300):
    rd = lambda p: [[float(x) for x in l.split(",")] for l in open(os.path.join(F.RES, "sbm_pi_oneproto", "%s_pi_%d.csv" % (p, n))).read().split()]
    A, B = rd("R"), rd("nw"); Q = len(A)
    per = min(itertools.permutations(range(Q)), key=lambda p: max(abs(A[i][j] - B[p[i]][p[j]]) for i in range(Q) for j in range(Q)))
    P["Stochastic block"] += [(A[i][j], B[per[i]][per[j]]) for i in range(Q) for j in range(i, Q)]
P["ALAAM"] = []
for m in ("K1", "L1", "G1", "S50", "S100", "S200", "S500"):
    A, B = ([[fl(x) for x in r["estimates"].split()] for r in F.alfit if r["model"] == m and r["program"] == p and fl(r["estimates"].split()[0]) is not None] for p in ("ALAAMEE-SA", "nwalaam-SA"))
    P["ALAAM"] += [(mean([a[j] for a in A]), mean([b[j] for b in B])) for j in range(len(A[0]))]
g = T.grp(T.rows("dynam")); P["DyNAM"] = [p for c in sorted({c for c, _ in g}) for p in positional(g[(c, "gf_default_c")], g[(c, "nwdynam")])]
def cname(x):
    x = x.lower(); return {"covsnd": "covsnd_covsnd", "covrec": "covrec_covrec", "covint": "covint_covint"}.get(x, x)
nwr = collections.defaultdict(list)
for r in F.remrows:
    if r["impl"] == "nwrem" and r["status"] == "ok": nwr[(r["cell"][:2], r["cell"][r["cell"].index("_e") + 1:])].append(r)
P["Relational event"] = []
for k in V.ORDER:
    A, B = V.g[k], nwr[k]; na = [cname(x) for x in A[0]["names"].split("\t")]; nb = [x.lower() for x in B[0]["names"].split("\t")]
    assert sorted(na) == sorted(nb), (k, na, nb)
    for i, n in enumerate(na):
        j = nb.index(n); P["Relational event"].append((mean([float(r["ests"].split("\t")[i]) for r in A]), mean([float(r["ests"].split("\t")[j]) for r in B])))
INFO = {"ERGM": ("coefficients\nof 8 models", "ergm", "nwergm"), "SAOM": ("coefficients and rates\nof 27 models", "RSiena", "nwsaom"),
        "Latent space": ("tie probabilities\nof 3 networks", "latentnet", "nwlsm"), "Stochastic block": ("block probabilities\nof 4 networks", "sbm", "nwsbm"),
        "ALAAM": ("coefficients\nof 7 models", "ALAAMEE", "nwalaam"), "DyNAM": ("coefficients\nof 30 cells", "goldfish", "nwdynam"),
        "Relational event": ("coefficients\nof 30 cells", "remverse", "nwrem")}
fig, axs = plt.subplots(2, 4, figsize=(7.4, 4.7))
for ax, (fam, (what, ref, nw)) in zip(axs.flat, INFO.items()):
    x = [a for a, b in P[fam]]; y = [b for a, b in P[fam]]; lo, hi = min(x + y), max(x + y); pad = (hi - lo) * 0.06; lo -= pad; hi += pad
    ax.plot([lo, hi], [lo, hi], color=MID, lw=0.8, zorder=1)
    ax.scatter(x, y, s=1.5 if fam == "Latent space" else 11, color=DOT, linewidth=0, zorder=3, rasterized=len(x) > 1000)
    ax.set_xlim(lo, hi); ax.set_ylim(lo, hi); ax.set_aspect("equal"); ax.locator_params(nbins=4); ax.tick_params(labelsize=6.5); clean(ax)
    ax.set_title(fam, fontsize=8.5, loc="left", pad=21); ax.text(0, 1.03, "{:,} {}".format(len(x), what), transform=ax.transAxes, fontsize=6.5, color=INK)
    ax.set_xlabel(ref, fontsize=7.5); ax.set_ylabel(nw, fontsize=7.5)
k = axs.flat[7]; k.axis("off")
k.text(0, 0.55, "Each dot is one estimate\nin one model. A panel\npools all models of\na family.\n\nAcross: the reference\nprogram.\nUp: the Stata command.\n\nOn the line: the two\nprograms agree.", transform=k.transAxes, fontsize=7.5, color=INK, va="center")
fig.tight_layout(w_pad=0.8, h_pad=1.8); save(fig, "fig_agreement")
print({k: len(v) for k, v in P.items()})
# ------------------------------------------------------------ fit times of all cells
def pts(rs, ref, nw): return [(d[ref], d[nw]) for d in F.meds(rs).values() if ref in d and nw in d]
al = [dict(cell=r["model"], impl=r["program"], status="ok", secs=r["secs"]) for r in F.alfit]
TP = [("ERGM", "ergm vs nwergm", pts(F.er, "ergm", "nwergm")), ("SAOM", "RSiena vs nwsaom", pts(F.sa, "RSiena", "nwsaom")), ("Latent space", "latentnet vs nwlsm", pts(F.lm, "latentnet", "nwlsm")),
      ("Stochastic block", "sbm, blockmodels vs nwsbm", pts(F.sb, "sbm", "nwsbm") + pts(F.sb, "blockmodels", "nwsbm")), ("ALAAM", "ALAAMEE (SA) vs nwalaam", pts(al, "ALAAMEE-SA", "nwalaam-SA")),
      ("DyNAM", "goldfish vs nwdynam", pts(F.dy, "gf_default_c", "nwdynam")), ("Relational event", "remverse vs nwrem", [(V.C[k]["total"], V.C[k]["nw"]) for k in V.ORDER])]
fig, axs = plt.subplots(2, 4, figsize=(7.4, 4.3), sharex=True, sharey=True); lo, hi = 0.004, 2000
for ax, (fam, sub, p) in zip(axs.flat, TP):
    assert all(lo < a < hi and lo < b < hi for a, b in p), fam
    for k, ls in ((1, "-"), (10, (0, (4, 3))), (100, (0, (1, 2))), (1000, (0, (1, 4)))):
        ax.plot([lo * k, hi], [lo, hi / k], color=MID, lw=0.9 if k == 1 else 0.7, ls=ls, zorder=1)
    ax.scatter([a for a, b in p], [b for a, b in p], s=15, color=DOT, edgecolor="white", linewidth=0.4, zorder=3)
    ax.set_title(fam, fontsize=8.5, loc="left", pad=12); ax.text(0, 1.02, sub, transform=ax.transAxes, fontsize=6.8, color=INK)
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(lo, hi); ax.set_ylim(lo, hi); ax.set_aspect("equal")
    t = [0.01, 1, 100]; ax.set_xticks(t); ax.set_yticks(t); ax.minorticks_off()
    f = matplotlib.ticker.FuncFormatter(lambda v, q: "{:,g}".format(v)); ax.xaxis.set_major_formatter(f); ax.yaxis.set_major_formatter(f)
    ax.tick_params(labelsize=6.8, labelbottom=True); clean(ax)
# two checks of one case each, hollow and linked to the case they change (the Stata time is that of the same case)
def check(ax, x0, x1, y, text, tx, ty):
    ax.annotate("", (x1, y), (x0, y), arrowprops=dict(arrowstyle="-", color=INK, lw=0.7, shrinkA=2.5, shrinkB=2.5), zorder=4)
    ax.scatter([x1], [y], s=20, facecolor="white", edgecolor=INK, linewidth=0.9, zorder=5)
    ax.text(tx, ty, text, fontsize=5.6, color=INK, ha="left", va="bottom", linespacing=1.1, zorder=6)
dyc = F.meds(F.dy)["C1_e20000_n100"]; check(axs.flat[5], dyc["gf_default_c"], F.GF_REUSE, dyc["nwdynam"], "statistics reused\n(1 case)", 0.006, 0.42)
sbc = F.meds(F.sb)["sbm_n200"]
for ref, mk in (("sbm", F.mkl("sbm_n200")), ("blockmodels", F.mkl("blockmodels_n200"))): check(axs.flat[3], sbc[ref], mk, sbc["nwsbm"], "", 1, 1)
axs.flat[3].text(0.006, 1.2, "R with MKL\n(200 actors only)", fontsize=5.6, color=INK, ha="left", va="bottom", linespacing=1.1)
k = axs.flat[7]; k.axis("off")
k.legend(handles=[Line2D([], [], marker="o", ls="", color=DOT, markersize=4.5, label="one model and size"), Line2D([], [], marker="o", ls="-", lw=0.7, color=INK, markerfacecolor="white", markersize=4.5, label="check of a single case"), Line2D([], [], color=MID, lw=0.9, label="equal time"),
                  Line2D([], [], color=MID, lw=0.7, ls=(0, (4, 3)), label="reference 10 times"), Line2D([], [], color=MID, lw=0.7, ls=(0, (1, 2)), label="100 times"),
                  Line2D([], [], color=MID, lw=0.7, ls=(0, (1, 4)), label="1,000 times")], loc="center left", frameon=False, fontsize=7)
fig.supxlabel("Reference program: time of one fit (s)", fontsize=8.5); fig.supylabel("Stata command: time of one fit (s)", fontsize=8.5)
fig.tight_layout(w_pad=0.6, h_pad=1.6); save(fig, "fig_times")
assert all(a > b for fam, sub, p in TP for a, b in p)
# ------------------------------------------------------------ goodness of fit of the Lazega example
R = list(csv.DictReader(open(os.path.join(F.RES, "example_gof_lazega_distance.csv"))))
fig, ax = plt.subplots(figsize=(6.0, 2.7))
for i, r in enumerate(R):
    a, m, b, ob = (float(r[k]) for k in ("sim_min", "sim_mean", "sim_max", "observed"))
    ax.plot([i - 0.12] * 2, [a, b], color=LIGHT, lw=5, solid_capstyle="butt", zorder=2); ax.plot([i - 0.24, i], [m] * 2, color=MUTE, lw=2, zorder=3)
    ax.plot([i + 0.14], [ob], ls="", marker="D", color=INK, markersize=6, markeredgecolor="white", zorder=4)
ax.set_xticks(range(len(R))); ax.set_xticklabels([r["distance"] if r["distance"] != "Inf" else "not\nreachable" for r in R])
ax.set_xlabel("Geodesic distance between two lawyers"); ax.set_ylabel("Ordered pairs"); ax.set_ylim(-80, 3700)
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, p: "{:,.0f}".format(v))); clean(ax); ax.grid(axis="y", color=GRID, lw=0.6); ax.set_axisbelow(True)
ax.legend(handles=[Line2D([], [], ls="", marker="D", color=INK, markersize=6, label="observed"), Line2D([], [], color=LIGHT, lw=5, label="100 simulated networks: range"),
                   Line2D([], [], color=MUTE, lw=2, label="and mean")], frameon=False, fontsize=7.8, loc="upper right")
fig.tight_layout(); save(fig, "fig_gof4")
# ------------------------------------------------------------ ratios of every cell (as fig_overview, with remverse)
data, FLAGS = list(F.data), dict(F.FLAGS)
i = [k for k, d in enumerate(data) if d[0].startswith("relevent, Hessian")][0]
lab = "remverse vs nwrem\n(30 cells)"; data.insert(i, (lab, V.RATIOS)); FLAGS[lab] = [V.C[k]["conv"] < 5 for k in V.ORDER]
fig, ax = plt.subplots(figsize=(6.3, 6.5))
for k, (lb, v) in enumerate(data):
    y = len(data) - 1 - k; jit = [((j * 0.6180339) % 1 - 0.5) * 0.36 for j in range(len(v))]; fg = FLAGS.get(lb, [False] * len(v))
    ax.scatter([a for a, b in zip(v, fg) if not b], [y + j for j, b in zip(jit, fg) if not b], s=22, color=DOT, edgecolor="white", linewidth=0.6, zorder=3)
    ax.scatter([a for a, b in zip(v, fg) if b], [y + j for j, b in zip(jit, fg) if b], s=22, facecolor="white", edgecolor=DOT, linewidth=1.0, zorder=3)
    ax.plot([st.median(v)] * 2, [y - 0.34, y + 0.34], color=MID, lw=2.4, zorder=4, solid_capstyle="butt")
ax.axvline(1, color=MUTE, lw=0.8, zorder=1); ax.set_xscale("log"); ax.set_xlim(0.3, 8000)
ax.set_yticks(range(len(data))); ax.set_yticklabels([d[0] for d in reversed(data)], fontsize=7.5)
ax.set_xlabel("Reference time / Stata time (log scale; above 1: Stata faster)", fontsize=8); ax.grid(axis="x", color=GRID, lw=0.6); ax.set_axisbelow(True); clean(ax)
ax.text(1.06, len(data) - 0.45, "equal", fontsize=7, color=MUTE)
ax.legend(handles=[Line2D([], [], marker="o", ls="", color=DOT, markersize=5, label="one cell (median of up to 5 fits)"),
                   Line2D([], [], marker="o", ls="", markerfacecolor="white", markeredgecolor=DOT, markersize=5, label="cell with a fit that did not converge (ALAAMEE: that gave no estimates)"),
                   Line2D([], [], color=MID, lw=2.4, label="median over cells")], loc="upper center", bbox_to_anchor=(0.4, -0.12), ncol=1, frameon=False, fontsize=7.5)
fig.tight_layout(); save(fig, "fig_overview4")
# ------------------------------------------------------------ where the reference programs spend their time
CAT = [("Preparation, initialisation", "#1a1a1a"), ("Core kernel", "#666666"), ("Linear-algebra library", "#999999"), ("R or Python code (incl. NumPy calls)", "#c4c4c4"), ("Not attributed", "#f0f0f0")]
DOM = {"nwergm": "compiled sampler", "nwsaom": "compiled simulation", "nwdynam": "preparing the events", "nwlsm": "search for starting values", "nwsbm": "reference BLAS", "nwrem": "compiled likelihood", "nwalaam": "Python code, incl. NumPy"}
fam = [f for f in F.fam if f[3] != "nwrem"]
fam.insert(len(fam) - 1, ("REM-R3, 5,000 events", "remverse", [6.8, 92.9, 0, 0, 0.3], "nwrem", None, None, None))
fig, bx = plt.subplots(figsize=(7.0, 6.0))
for i, (famname, rn, v, sn, rs, cell, rimpl) in enumerate(fam):
    y = len(fam) - 1 - i; left = 0
    for (cn, col), x in zip(CAT, v):
        if x > 0: bx.barh(y, x, left=left, color=col, edgecolor="#555555", linewidth=0.5, height=0.42)
        left += x
    big = max(range(len(v)), key=lambda k: v[k]); basis = {"nwdynam": "elapsed time", "nwrem": "step-by-step timing", "nwalaam": "py-spy samples"}.get(sn, "sampling profile")
    bx.text(0, y + 0.37, "%s, %s (%s): %s %.0f%%" % (famname.replace("ALAAM-A2, EE", "ALAAM-A2, equilibrium expectation"), rn.split(",")[0], basis, DOM[sn], v[big]), fontsize=9, color=INK, va="center")
bx.set_yticks([]); bx.set_xlim(0, 100); bx.set_ylim(-0.4, len(fam) - 0.4); bx.set_xticks([0, 25, 50, 75, 100]); bx.tick_params(labelsize=9)
bx.set_xlabel("Share of the time of the reference program (%)", fontsize=9)
bx.legend(handles=[plt.Rectangle((0, 0), 1, 1, facecolor=c, edgecolor="#555555", linewidth=0.5) for _, c in CAT], labels=[n for n, _ in CAT], loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=2, frameon=False, fontsize=8.5)
for s in ("top", "right", "left"): bx.spines[s].set_visible(False)
fig.subplots_adjust(left=0.03, right=0.97, top=0.99, bottom=0.21); save(fig, "fig_where4")
print("figures of version 4 written")

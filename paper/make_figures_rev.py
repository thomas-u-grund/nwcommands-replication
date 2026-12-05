"""Figures of the revised arrangement.  Run after make_figures.py data are available: python3 make_figures_rev.py
fig_effects: how two comparisons change with the workflow or the library; fig_gof: the geodesic check of the Lazega example;
fig_where_rev: the profile overview (supplement), with the dominant operation named on each row."""
import contextlib, csv, io, os, statistics as st
with contextlib.redirect_stdout(io.StringIO()):
    import make_figures as F
import matplotlib.pyplot as plt, matplotlib.ticker
from matplotlib.lines import Line2D
OUT, INK, MUTE, GRID, C1, C2 = F.OUT, F.INK, F.MUTE, F.GRID, F.C1, F.C2
def frame(ax):
    for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
    ax.grid(axis="x", color=GRID, lw=0.6); ax.set_axisbelow(True); ax.tick_params(axis="y", length=0)
# ---------------- figure of the two configuration changes
g = F.meds(F.dy)["C1_e20000_n100"]; gf, nw, reuse = g["gf_default_c"], g["nwdynam"], F.GF_REUSE
sb = F.meds(F.sb)["sbm_n200"]
ref = dict(sbm=sb["sbm"], blockmodels=sb["blockmodels"]); mk = dict(sbm=F.mkl("sbm_n200"), blockmodels=F.mkl("blockmodels_n200")); ns = sb["nwsbm"]
fig, (a, b) = plt.subplots(2, 1, figsize=(6.3, 4.0), gridspec_kw=dict(height_ratios=[1, 1.15]))
def dot(ax, x, y, kind):
    st_ = dict(base=dict(marker="o", color=C1), changed=dict(marker="o", color=C2), stata=dict(marker="D", color=INK))[kind]
    ax.plot([x], [y], ls="", markersize=7.5, markeredgecolor="white", markeredgewidth=0.8, zorder=4, **st_)
def lab(ax, x, y, s, side=1, dy=0):
    ax.annotate(s, (x, y), xytext=(7 * side, dy), textcoords="offset points", ha="left" if side > 0 else "right", va="center", fontsize=8, color=INK)
for y, (name, x, kind) in enumerate(reversed([("goldfish, from data objects", gf, "base"), ("goldfish, statistics reused", reuse, "changed"), ("nwdynam, from data objects", nw, "stata")])):
    dot(a, x, y, kind); lab(a, x, y, "%.1f s" % x if x > 10 else "%.2f s" % x)
a.set_yticks(range(3)); a.set_yticklabels(["nwdynam", "goldfish, statistics reused", "goldfish, preparing events"])
a.set_xscale("log"); a.set_xlim(0.1, 100); a.xaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, p: "%g" % v))
a.set_ylim(-0.6, 2.6); a.set_xlabel("Time of one fit in seconds (log scale)")
a.set_title("A. Preparing the event statistics: one DyNAM, 20,000 events, 100 actors", fontsize=8.6, loc="left", x=-0.45)
for y, n in ((1, "sbm"), (0, "blockmodels")):
    b.annotate("", (mk[n], y), (ref[n], y), arrowprops=dict(arrowstyle="->", color=MUTE, lw=0.9, shrinkA=6, shrinkB=6))
    dot(b, ref[n], y, "base"); dot(b, mk[n], y, "changed"); lab(b, ref[n], y, "%.2f s" % ref[n]); lab(b, mk[n], y, "%.2f s" % mk[n], -1)
b.axvline(ns, color=INK, lw=0.9, ls=(0, (4, 3)), zorder=2); dot(b, ns, -1, "stata"); lab(b, ns, -1, "%.2f s" % ns)
b.set_yticks([1, 0, -1]); b.set_yticklabels(["sbm", "blockmodels", "nwsbm"]); b.set_xlim(0, 0.9); b.set_ylim(-1.5, 1.5)
b.set_xlabel("Time of one fit in seconds (linear scale)")
b.set_title("B. Changing R's linear-algebra library: one block model, 200 actors", fontsize=8.6, loc="left", x=-0.45)
frame(a); frame(b)
fig.legend(handles=[Line2D([], [], ls="", marker="o", color=C1, markersize=6.5, label="R, benchmark set-up"),
                    Line2D([], [], ls="", marker="o", color=C2, markersize=6.5, label="R, changed (statistics reused; MKL)"),
                    Line2D([], [], ls="", marker="D", color=INK, markersize=6, label="Stata command")], loc="lower center", ncol=3, frameon=False, fontsize=7.8)
fig.subplots_adjust(left=0.33, right=0.95, top=0.93, bottom=0.2, hspace=0.85)
fig.savefig(os.path.join(OUT, "fig_effects.pdf")); fig.savefig(os.path.join(os.environ.get("PREVIEW", OUT), "prev_fig_effects.png"), dpi=170); plt.close(fig)
# ---------------- goodness of fit of the Lazega example: geodesic distances
R = list(csv.DictReader(open(os.path.join(F.RES, "example_gof_lazega_distance.csv"))))
fig, ax = plt.subplots(figsize=(6.0, 2.7))
for i, r in enumerate(R):
    lo, mean, hi, ob = (float(r[k]) for k in ("sim_min", "sim_mean", "sim_max", "observed"))
    ax.plot([i - 0.12] * 2, [lo, hi], color=C1, lw=5, solid_capstyle="butt", alpha=0.45, zorder=2)
    ax.plot([i - 0.24, i], [mean] * 2, color=C1, lw=2, zorder=3)
    ax.plot([i + 0.14], [ob], ls="", marker="D", color=INK, markersize=6, markeredgecolor="white", zorder=4)
d3 = R[2]; ax.annotate("distance 3: %s observed,\n%s to %s simulated" % (d3["observed"], d3["sim_min"], d3["sim_max"]), (2.14, float(d3["observed"])), xytext=(2.65, 2100), fontsize=8,
                       arrowprops=dict(arrowstyle="-", color=MUTE, lw=0.7))
ax.set_xticks(range(len(R))); ax.set_xticklabels([r["distance"] if r["distance"] != "Inf" else "not\nreachable" for r in R])
ax.set_xlabel("Geodesic distance between two lawyers"); ax.set_ylabel("Ordered pairs"); ax.set_ylim(-80, 3700)
ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v, p: "{:,.0f}".format(v)))
for s in ("top", "right"): ax.spines[s].set_visible(False)
ax.grid(axis="y", color=GRID, lw=0.6); ax.set_axisbelow(True)
ax.legend(handles=[Line2D([], [], ls="", marker="D", color=INK, markersize=6, label="observed"), Line2D([], [], color=C1, lw=5, alpha=0.45, label="100 simulated networks: range"),
                   Line2D([], [], color=C1, lw=2, label="and mean")], frameon=False, fontsize=7.8, loc="upper right")
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig_gof.pdf")); fig.savefig(os.path.join(os.environ.get("PREVIEW", OUT), "prev_fig_gof.png"), dpi=170); plt.close(fig)
# ---------------- profile overview for the supplement
DOM = {"nwergm": "compiled sampler", "nwsaom": "compiled simulation", "nwdynam": "preparing the events", "nwlsm": "search for starting values",
       "nwsbm": "reference BLAS", "nwrem": "compiled likelihood", "nwalaam": "Python code, incl. NumPy"}
fig, bx = plt.subplots(figsize=(7.0, 6.0))
for i, (famname, rn, v, sn, rs, cell, rimpl) in enumerate(F.fam):
    y = (len(F.fam) - 1 - i); left = 0
    for (cn, col), x in zip(F.CAT, v):
        if x > 0: bx.barh(y, x, left=left, color=col, edgecolor="white", linewidth=1.2, height=0.42)
        left += x
    big = max(range(len(v)), key=lambda k: v[k])
    basis = {"nwdynam": "elapsed time", "nwrem": "Rprof", "nwalaam": "py-spy samples"}.get(sn, "sampling profile")
    bx.text(0, y + 0.37, "%s, %s (%s): %s %.0f%%" % (famname.replace("ALAAM-A2, EE", "ALAAM-A2, equilibrium expectation"), rn.split(",")[0], basis, DOM[sn], v[big]), fontsize=9, color=INK, va="center")
bx.set_yticks([]); bx.set_xlim(0, 100); bx.set_ylim(-0.4, len(F.fam) - 0.4); bx.set_xticks([0, 25, 50, 75, 100]); bx.tick_params(labelsize=9)
bx.set_xlabel("Share of the time of the reference program (%)", fontsize=9)
bx.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c) for _, c in F.CAT], labels=[n for n, _ in F.CAT], loc="upper center", bbox_to_anchor=(0.5, -0.1), ncol=2, frameon=False, fontsize=8.5)
for s in ("top", "right", "left"): bx.spines[s].set_visible(False)
fig.subplots_adjust(left=0.03, right=0.97, top=0.99, bottom=0.21)
fig.savefig(os.path.join(OUT, "fig_where_rev.pdf")); fig.savefig(os.path.join(os.environ.get("PREVIEW", OUT), "prev_fig_where_rev.png"), dpi=150)
print("revised figures written")

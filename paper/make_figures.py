"""Figures of the paper, from the timing files (../timings/paper) and result files (../results).  Run: python3 make_figures.py"""
import csv, os, statistics as st
from collections import defaultdict
import matplotlib
import matplotlib.ticker
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
HERE = os.path.dirname(os.path.abspath(__file__)); RAW = os.path.join(os.path.dirname(HERE), "timings/paper"); RES = os.path.join(os.path.dirname(HERE), "results")
OUT = os.path.join(HERE, "figures"); os.makedirs(OUT, exist_ok=True)
# validated categorical slots (dataviz palette, light mode): blue, orange; ink for text
C1, C2, INK, MUTE, GRID = "#2a78d6", "#eb6834", "#0b0b0b", "#52514e", "#dcdcd8"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8.5, "axes.edgecolor": MUTE, "axes.linewidth": 0.6, "text.color": INK,
                     "axes.labelcolor": INK, "xtick.color": MUTE, "ytick.color": MUTE, "pdf.fonttype": 42})
def rows(n):
    p = os.path.join(RAW, n + ".csv"); return list(csv.DictReader(open(p))) if os.path.exists(p) else []
def meds(rs):
    g = defaultdict(lambda: defaultdict(list))
    for r in rs:
        if r["status"] == "ok" and r["secs"] not in ("", "NA"): g[r["cell"]][r["impl"]].append(float(r["secs"]))
    return {c: {i: st.median(v) for i, v in d.items() if len(v) >= 3} for c, d in g.items()}
def ratios(rs, ref, nw):
    m = meds(rs); return [d[ref] / d[nw] for d in m.values() if ref in d and nw in d]
def nonconv(rs, ref, nw):
    """ratios of cells with at least one fit that did not converge (either program), same order as ratios()"""
    bad = {r["cell"] for r in rs if r["impl"] in (ref, nw) and r.get("converged") not in ("1",)}
    m = meds(rs); return [c in bad for c, d in m.items() if ref in d and nw in d]

# ---------- Figure 1: ratio of the R time to the Stata time, per cell
dy, sa, er, lm, sb = rows("dynam"), rows("saom_main") + rows("saom_extra"), rows("ergm"), rows("lsm"), rows("sbm")
data = [("ergm, default settings\n(8 models)", ratios(er, "ergm", "nwergm")),
        ("RSiena\n(27 models)", ratios(sa, "RSiena", "nwsaom")),
        ("goldfish, default engine\n(30 cells)", ratios(dy, "gf_default", "nwdynam")),
        ("goldfish, compiled engines\n(30 cells)", ratios(dy, "gf_default_c", "nwdynam")),
        ("latentnet\n(3 sizes)", ratios(lm, "latentnet", "nwlsm")),
        ("sbm, reference BLAS\n(4 sizes)", ratios(sb, "sbm", "nwsbm")),
        ("blockmodels, reference BLAS\n(4 sizes)", ratios(sb, "blockmodels", "nwsbm")),
        ("sbm, R with MKL\n(B3)", [0.217 / meds(sb)["sbm_n200"]["nwsbm"]]),
        ("blockmodels, R with MKL\n(B3)", [0.210 / meds(sb)["sbm_n200"]["nwsbm"]])]
FLAGS = {data[0][0]: nonconv(er, "ergm", "nwergm"), data[1][0]: nonconv(sa, "RSiena", "nwsaom"),
         data[2][0]: nonconv(dy, "gf_default", "nwdynam"), data[3][0]: nonconv(dy, "gf_default_c", "nwdynam")}
fig, ax = plt.subplots(figsize=(6.3, 3.9))
for k, (lab, v) in enumerate(data):
    y = len(data) - 1 - k
    jit = [((i * 0.6180339) % 1 - 0.5) * 0.36 for i in range(len(v))]
    fl = FLAGS.get(lab, [False] * len(v))
    ax.scatter([a for a, b in zip(v, fl) if not b], [y + j for j, b in zip(jit, fl) if not b], s=22, color=C1, edgecolor="#fcfcfb", linewidth=0.8, zorder=3)
    ax.scatter([a for a, b in zip(v, fl) if b], [y + j for j, b in zip(jit, fl) if b], s=22, facecolor="#fcfcfb", edgecolor=C1, linewidth=1.1, zorder=3)
    ax.plot([st.median(v)] * 2, [y - 0.32, y + 0.32], color=INK, lw=2, zorder=4, solid_capstyle="butt")
ax.axvline(1, color=MUTE, lw=0.8, zorder=1); ax.set_xscale("log"); ax.set_xlim(0.3, 3000)
ax.set_yticks(range(len(data))); ax.set_yticklabels([d[0] for d in reversed(data)], fontsize=7.5)
ax.set_xlabel("Time of the R program / time of the Stata program (log scale; above 1: Stata faster)", fontsize=8)
ax.grid(axis="x", color=GRID, lw=0.6); ax.set_axisbelow(True)
for s in ("top", "right"): ax.spines[s].set_visible(False)
ax.text(1.06, len(data) - 0.45, "equal", fontsize=7, color=MUTE)
ax.legend(handles=[Line2D([], [], marker="o", ls="", color=C1, markersize=5, label="one cell (median of up to 5 fits; 7 for ERGM)"),
                   Line2D([], [], marker="o", ls="", markerfacecolor="#fcfcfb", markeredgecolor=C1, markersize=5, label="cell with a fit that did not converge"),
                   Line2D([], [], color=INK, lw=2, label="median over cells")], loc="lower right", frameon=False, fontsize=7.5)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig_overview.pdf")); plt.close(fig)

# ---------- Figure 2: share of the R program's time spent in compiled code
share = [("ergm, E6", 12.47 / 14.77), ("ergm, E4", 6.00 / 8.22), ("RSiena, S16", 8.08 / 8.32), ("RSiena, S8", 0.50 / 0.65),
         ("goldfish, compiled engine", 0.02), ("latentnet, L2", 5.54 / 20.89), ("sbm, B3", 0.63 / 2.10)]
fig, ax = plt.subplots(figsize=(6.3, 2.5))
for k, (lab, f) in enumerate(share):
    y = len(share) - 1 - k
    ax.barh(y, f * 100, height=0.55, color=C1)
    ax.text(f * 100 + 1.2, y, ("<= 2" if lab.startswith("goldfish") else "%.0f" % (f * 100)) + " %", va="center", fontsize=7.5, color=INK)
ax.set_yticks(range(len(share))); ax.set_yticklabels([s[0] for s in reversed(share)], fontsize=7.5); ax.set_xlim(0, 100)
ax.set_xlabel("Share of the R program's time inside compiled code (%)")
ax.grid(axis="x", color=GRID, lw=0.6); ax.set_axisbelow(True)
for s in ("top", "right"): ax.spines[s].set_visible(False)
fig.tight_layout(); fig.savefig(os.path.join(OUT, "fig_compiled_share.pdf")); plt.close(fig)

print("figures written:", sorted(os.listdir(OUT)))

# ---------- Figure: where the time goes, R and Stata programs side by side (one cell per family)
DECOMP = os.path.join(os.path.dirname(HERE), "results", "decomp_all.txt")
def stata_shares():
    d = {}
    for l in open(DECOMP):
        if "|" not in l or l.startswith("cell"): continue
        left, right = l.split("|")[0], l.split("|")[1]
        name = left[:24].strip(); tot = float(left[24:].strip().split()[0]) if left[24:].strip() else None
        p = [float(x.strip().rstrip("%")) for x in right.split()[:4]]
        d[name] = p                # prep, kernel, between, after (percent of the timed fit)
    return d
SS = stata_shares()
CAT = [("Preparation, initialisation", "#d55e00"), ("Core kernel", "#0072b2"), ("Linear-algebra library", "#56b4e9"), ("Other: interpreter-level code (R or Stata)", "#8f8e8a"), ("Other: not attributed", "#dcdcd8")]
# family, R program, R shares (prep, kernel, LA, interpreter, unattributed), Stata program, Stata cell key, time ratio R / Stata in that cell
fam = [("ERGM E6, 1000 actors", "ergm", [0, 74.5, 0, 14.9, 10.6], "nwergm", "ERGM B6", 3.3), ("SAOM S16", "RSiena", [0, 97, 0, 3, 0], "nwsaom", "SAOM R1", 3.6),
       ("DyNAM, 20,000 events", "goldfish", [99, 1, 0, 0, 0], "nwdynam", "DyNAM C1_e20000_n100", 134), ("Latent space L2", "latentnet", [69, 26.5, 0, 0, 4.5], "nwlsm", "LSM n100", 4.7),
       ("Block model B3", "sbm", [0, 3, 64, 27, 6], "nwsbm", "SBM n200 v1.1.0", 2.7)]
fig, bx = plt.subplots(figsize=(7.6, 4.6))
ytick = []; ylab = []
for i, (famname, rn, v, sn, key, ratio_) in enumerate(fam):
    y0 = (len(fam) - 1 - i) * 2.3; left = 0
    for (cn, col), x in zip(CAT, v):
        if x > 0:
            bx.barh(y0 + 0.5, x, left=left, color=col, edgecolor="white", linewidth=1.0, height=0.8)
            if x >= 9: bx.text(left + x / 2, y0 + 0.5, "%d%%" % x, ha="center", va="center", fontsize=6.8, color=INK if col in ("#56b4e9", "#dcdcd8") else "white")
        left += x
    sw = 100.0 / ratio_; sh = SS.get(key)
    if sh:
        parts = [sh[0], sh[1], 0, sh[2] + sh[3], 0]; left = 0
        for (cn, col), x in zip(CAT, parts):
            w = sw * x / 100.0
            if w > 0: bx.barh(y0 - 0.4, w, left=left, color=col, edgecolor="white", linewidth=0.6, height=0.8, hatch="////", alpha=0.95)
            left += w
    else:
        bx.barh(y0 - 0.4, sw, color="white", edgecolor=MUTE, linewidth=0.9, hatch="////", height=0.8)
    bx.text(sw + 1.5, y0 - 0.4, "%.1f%%  (%s times faster)%s" % (sw, ("%.1f" % ratio_).rstrip("0").rstrip("."), "" if sh else ", not decomposed"), va="center", fontsize=6.6, color=INK)
    ytick += [y0 + 0.5, y0 - 0.4]; ylab += [rn, sn]
    bx.text(-27, y0 + 0.05, famname, fontsize=7.4, ha="right", va="center", color=INK, fontweight="bold", clip_on=False)
bx.set_yticks(ytick); bx.set_yticklabels(ylab, fontsize=7, style="italic")
bx.set_xlim(0, 105); bx.set_ylim(-1.1, len(fam) * 2.3 - 0.6); bx.set_xticks([0, 25, 50, 75, 100]); bx.set_xlabel("time as a share of the time of the R program (%)")
leg = [plt.Rectangle((0, 0), 1, 1, color=c) for _, c in CAT] + [plt.Rectangle((0, 0), 1, 1, facecolor="white", edgecolor=MUTE, hatch="////")]
bx.legend(handles=leg, labels=[n for n, _ in CAT] + ["Hatched: Stata program (blue = all time inside the plug-in calls)"], loc="upper center", bbox_to_anchor=(0.45, -0.14), ncol=2, frameon=False, fontsize=6.8)
fig.text(0.02, 0.012, "Not like for like: R bars are shares of profile samples by function; Stata bars are time before the first, inside, between and after the plug-in calls.\nThe Stata part \"inside the plug-in\" includes set-up and linear algebra inside the plug-in, which a profile of the R programs counts separately.", fontsize=6.3, color=MUTE, ha="left", va="bottom")
bx.spines["top"].set_visible(False); bx.spines["right"].set_visible(False)
fig.tight_layout(rect=(0, 0.055, 1, 1)); fig.savefig(os.path.join(OUT, "fig_where.pdf")); fig.savefig(os.path.join(OUT, "prev_fig_where.png"), dpi=150)

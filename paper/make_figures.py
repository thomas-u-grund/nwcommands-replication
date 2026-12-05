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
_SENS = os.path.join(os.path.dirname(HERE), "one_protocol", "linux", "timings", "one", "sens_blas.csv")
GF_REUSE = st.median(float(open(os.path.join(os.path.dirname(_SENS), "..", "..", "results", "gfcache_keys", "rep%d.txt" % i)).read().split("\nreuse\t")[1].split()[0]) for i in range(1, 6))
def mkl(cell): return st.median(float(r["secs"]) for r in csv.DictReader(open(_SENS)) if r["cell"] == cell and r["impl"] == "mkl")
data = [("ergm, default settings\n(8 models)", ratios(er, "ergm", "nwergm")),
        ("RSiena\n(27 models)", ratios(sa, "RSiena", "nwsaom")),
        ("goldfish, compiled engine\n(30 cells)", ratios(dy, "gf_default_c", "nwdynam")),
        ("  default engine\n(30 cells)", ratios(dy, "gf_default", "nwdynam")),
        ("  prepared statistics reused\n(1 cell)", [GF_REUSE / meds(dy)["C1_e20000_n100"]["nwdynam"]]),
        ("latentnet\n(3 sizes)", ratios(lm, "latentnet", "nwlsm")),
        ("sbm, reference BLAS\n(4 sizes)", ratios(sb, "sbm", "nwsbm")),
        ("blockmodels, reference BLAS\n(4 sizes)", ratios(sb, "blockmodels", "nwsbm")),
        ("sbm, R with MKL\n(B3)", [mkl("sbm_n200") / meds(sb)["sbm_n200"]["nwsbm"]]),
        ("blockmodels, R with MKL\n(B3)", [mkl("blockmodels_n200") / meds(sb)["sbm_n200"]["nwsbm"]])]
import more_data
_T, _F, = more_data.rem_ratios(); _sa, _ee, _fl = more_data.alaam_ratios()
data += [("relevent, Hessian vs nwrem\n(%d of 30 cells)" % len(_T), _T), ("relevent, no Hessian\n(%d of 30 cells)" % len(_F), _F), ("ALAAMEE, stochastic approx.\n(7 models)", _sa), ("ALAAMEE, equilibrium exp.\n(7 models, 10 runs)", _ee)]
_lab = {d[0].split("\n")[0]: d[0] for d in data}
FLAGS = {_lab["ergm, default settings"]: nonconv(er, "ergm", "nwergm"), _lab["RSiena"]: nonconv(sa, "RSiena", "nwsaom"),
         _lab["goldfish, compiled engine"]: nonconv(dy, "gf_default_c", "nwdynam"), _lab["  default engine"]: nonconv(dy, "gf_default", "nwdynam"), _lab["ALAAMEE, stochastic approx."]: _fl}
_ORD = ["ergm", "latentnet", "sbm, reference", "blockmodels, reference", "sbm, R with", "blockmodels, R with", "ALAAMEE, stochastic", "ALAAMEE, equilibrium",
        "RSiena", "goldfish, compiled", "  default", "  prepared", "relevent, Hessian", "relevent, no"]
assert len(data) == len(_ORD)
data = [next(d for d in data if d[0].startswith(p)) for p in _ORD]
fig, ax = plt.subplots(figsize=(6.3, 6.2))
for k, (lab, v) in enumerate(data):
    y = len(data) - 1 - k
    jit = [((i * 0.6180339) % 1 - 0.5) * 0.36 for i in range(len(v))]
    fl = FLAGS.get(lab, [False] * len(v))
    ax.scatter([a for a, b in zip(v, fl) if not b], [y + j for j, b in zip(jit, fl) if not b], s=22, color=C1, edgecolor="#fcfcfb", linewidth=0.8, zorder=3)
    ax.scatter([a for a, b in zip(v, fl) if b], [y + j for j, b in zip(jit, fl) if b], s=22, facecolor="#fcfcfb", edgecolor=C1, linewidth=1.1, zorder=3)
    ax.plot([st.median(v)] * 2, [y - 0.32, y + 0.32], color=INK, lw=2, zorder=4, solid_capstyle="butt")
ax.axvline(1, color=MUTE, lw=0.8, zorder=1); ax.set_xscale("log"); ax.set_xlim(0.3, 8000)
ax.set_yticks(range(len(data))); ax.set_yticklabels([d[0] for d in reversed(data)], fontsize=7.5)
ax.set_xlabel("Reference time / Stata time (log scale; above 1: Stata faster)", fontsize=8)
ax.grid(axis="x", color=GRID, lw=0.6); ax.set_axisbelow(True)
for s in ("top", "right"): ax.spines[s].set_visible(False)
ax.text(1.06, len(data) - 0.45, "equal", fontsize=7, color=MUTE)
ax.legend(handles=[Line2D([], [], marker="o", ls="", color=C1, markersize=5, label="one cell (median of up to 5 fits)"),
                   Line2D([], [], marker="o", ls="", markerfacecolor="#fcfcfb", markeredgecolor=C1, markersize=5, label="cell with a fit that did not converge (ALAAMEE: that gave no estimates)"),
                   Line2D([], [], color=INK, lw=2, label="median over cells")], loc="upper center", bbox_to_anchor=(0.4, -0.13), ncol=1, frameon=False, fontsize=7.5)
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

# ---------- Figure: where the R program spends its time (one cell per family), with the fit times of both programs
CAT = [("Preparation, initialisation", "#d55e00"), ("Core kernel", "#0072b2"), ("Linear-algebra library", "#56b4e9"), ("R or Python code (incl. NumPy calls)", "#8f8e8a"), ("Not attributed", "#dcdcd8")]
# family, R program, R shares (preparation, kernel, linear algebra, interpreter, unattributed), Stata program, timing rows, cell, R implementation
fam = [("ERGM-E6, 1000 actors", "ergm", [0, 75.1, 0, 14.5, 10.4], "nwergm", er, "B6", "ergm"),
       ("SAOM-S16", "RSiena", [0, 97, 0, 3, 0], "nwsaom", sa, "R1", "RSiena"),
       ("DyNAM-D1, 20,000 events", "goldfish, compiled engine", [97, 0, 0, 0, 3], "nwdynam", dy, "C1_e20000_n100", "gf_default_c"),
       ("LSM-L2", "latentnet", [69, 26.5, 0, 0, 4.5], "nwlsm", lm, "lsm_n100", "latentnet"),
       ("SBM-B3", "sbm, reference BLAS", [0, 3, 64, 27, 6], "nwsbm", sb, "sbm_n200", "sbm")]
# the two further families (Linux profiles in ../more_families/profiles; ALAAMEE: py-spy shares of an equilibrium-expectation run on L1, kernel = change statistics and graph accessors)
_MF = os.path.join(os.path.dirname(HERE), "more_families")
remrows = list(csv.DictReader(open(os.path.join(_MF, "raw", "rem_one.csv"))))
alfit = list(csv.DictReader(open(os.path.join(_MF, "results", "alaam_fits_one.csv"))))
alrows = [dict(cell="L1", impl=r["program"], status="ok", secs=r["secs"]) for r in alfit if r["model"] == "L1"]
fam += [("REM-R5, 5,000 events", "relevent", [2.7, 97.2, 0, 0, 0.1], "nwrem", remrows, "S5_covariates_e5000", "relevent_hessT"),
        ("ALAAM-A2, EE", "ALAAMEE", [0, 25, 0, 75, 0], "nwalaam", alrows, "L1", "ALAAMEE-EE10")]
def secs_label(x): return ("%.3f" if x < 1 else "%.2f" if x < 10 else "%.1f" if x < 1000 else "%.0f") % x
fig, bx = plt.subplots(figsize=(7.6, 4.7))
for i, (famname, rn, v, sn, rs, cell, rimpl) in enumerate(fam):
    y = len(fam) - 1 - i; left = 0
    for (cn, col), x in zip(CAT, v):
        if x > 0:
            bx.barh(y, x, left=left, color=col, edgecolor="white", linewidth=1.0, height=0.62)
            if x >= 9: bx.text(left + x / 2, y, "%.0f%%" % x, ha="center", va="center", fontsize=7, color=INK if col in ("#56b4e9", "#dcdcd8") else "white")
        left += x
    m = meds(rs)[cell]
    if sn == "nwalaam": m = dict(m, nwalaam=m["nwalaam-EE10"])
    bx.text(103, y, "%s: %s s\n%s: %s s" % (rn.split(",")[0], secs_label(m[rimpl]), sn, secs_label(m[sn])), va="center", fontsize=7, color=INK)
    bx.text(-2, y + 0.13, famname, fontsize=7.4, ha="right", va="center", color=INK, fontweight="bold", clip_on=False)
    basis = {"nwdynam": "elapsed time", "nwrem": "Rprof", "nwalaam": "py-spy samples"}.get(sn, "sampling profile")
    bx.text(-2, y - 0.2, rn.split(",")[0] + ": " + basis, fontsize=6.8, ha="right", va="center", color=MUTE, style="italic", clip_on=False)
    print("fig_where", famname, rimpl, secs_label(m[rimpl]), sn, secs_label(m[sn]), "shares", v)
bx.set_yticks([]); bx.set_xlim(0, 100); bx.set_ylim(-0.5, len(fam) - 0.5); bx.set_xticks([0, 25, 50, 75, 100])
bx.set_xlabel("Share of the time of the reference program (%)")
bx.legend(handles=[plt.Rectangle((0, 0), 1, 1, color=c) for _, c in CAT], labels=[n for n, _ in CAT], loc="upper center", bbox_to_anchor=(0.5, -0.17), ncol=3, frameon=False, fontsize=7)
fig.text(0.865, 0.965, "median fit time", fontsize=7, color=MUTE, ha="left", va="top")
for s in ("top", "right", "left"): bx.spines[s].set_visible(False)
fig.subplots_adjust(left=0.215, right=0.85, top=0.92, bottom=0.25)
fig.savefig(os.path.join(OUT, "fig_where.pdf")); fig.savefig(os.path.join(os.environ.get("PREVIEW", OUT), "prev_fig_where.png"), dpi=170)

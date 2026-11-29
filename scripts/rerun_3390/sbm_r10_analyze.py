"""restarts(10) vs restarts(20) arm of nwsbm 1.1.0 (interleaved per network). Reads results/sbm_ari_raw/memb_r10r20.csv.
Reports: median per-network speed-up (reference time / setting time, reference = restarts(20) of the same run), same Q, ICL lower by >0.5 (count, largest loss), ARI vs reference (min, number below 1)."""
import csv, os, sys, collections, statistics as st
B = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
exec(open(B + "/scripts/checks/sbm_ari.py").read().split("idx = {")[0].split("import gzip")[1] if False else "")
src = open(B + "/scripts/checks/sbm_ari.py").read()
head = src.split("idx = {")[0]
ns = {"__file__": B + "/scripts/checks/sbm_ari.py"}; exec(head, ns); ari_nmi = ns["ari_nmi"]
M = collections.defaultdict(dict)
for r in csv.DictReader(open(B + "/results/sbm_ari_raw/memb_r10r20.csv")):
    if r["block"] in (".", ""): M[(r["file"], r["opt"])]["fail"] = True; continue
    d = M[(r["file"], r["opt"])]; d.setdefault("z", []).append(int(float(r["block"]))); d["Q"] = int(r["Q"]); d["icl"] = float(r["ICL"]); d["secs"] = float(r["secs"])
files = sorted({f for f, _ in M})
sp = []; same = 0; low = 0; loss = 0.0; ari = []
for f in files:
    a = M[(f, "restarts(10)")]; b = M[(f, "restarts(20)")]
    sp.append(b["secs"] / a["secs"]); same += a["Q"] == b["Q"]; dl = b["icl"] - a["icl"]; low += dl > 0.5; loss = max(loss, dl)
    ari.append(ari_nmi(a["z"], b["z"])[0])
print("networks", len(files))
print("restarts(10) vs restarts(20): median speed-up %.2f (min %.2f max %.2f), same Q %d/%d, ICL lower >0.5: %d, largest loss %.2f, ARI vs ref: median %.4f min %.4f number below 1: %d" % (
    st.median(sp), min(sp), max(sp), same, len(files), low, loss, st.median(ari), min(ari), sum(x < 0.9999999 for x in ari)))
print("median secs restarts(10) %.3f restarts(20) %.3f" % (st.median(M[(f, "restarts(10)")]["secs"] for f in files), st.median(M[(f, "restarts(20)")]["secs"] for f in files)))

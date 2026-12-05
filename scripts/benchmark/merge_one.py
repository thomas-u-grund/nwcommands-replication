"""Builds the data that the paper reads from the one-protocol Linux run in ../../one_protocol/linux:
timings/paper/*.csv, more_families/raw/rem_one.csv, more_families/results/alaam_fits_one.csv and alaamee_fisher_se_one.json (from the ALAAMEE traces),
results/ (second-stage results) and results/saom_agreement/."""
import csv, glob, io, json, os, shutil, tarfile
import numpy as np
B = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); L = B + "/one_protocol/linux"; RAW = L + "/timings/one"
def rd(p): return list(csv.DictReader(open(p)))
def wr(p, rows):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
def cat(pat, drop=()):
    rows = [r for f in sorted(glob.glob(RAW + "/" + pat)) for r in rd(f) if r["cell"] not in drop]
    keys = [(r["cell"], r["impl"], r["rep"]) for r in rows]; assert len(keys) == len(set(keys)), pat
    return rows
for name, pat in (("ergm", "ergm.csv"), ("lsm", "lsm.csv"), ("sbm", "sbm.csv"), ("dynam", "dynam__*.csv"), ("saom_main", "saom_main__*.csv"), ("saom_extra", "saom_extra.csv")):
    r = cat(pat, drop=("X8",)); wr(B + "/timings/paper/%s.csv" % name, r); print(name, len(r), len({x["cell"] for x in r}), "cells")
r = cat("rem__*.csv"); wr(B + "/more_families/raw/rem_one.csv", r); print("rem", len(r))
# ---------------- ALAAMs
NAME = {"alaamee_sa": "ALAAMEE-SA", "nwalaam_sa": "nwalaam-SA", "alaamee_ee10": "ALAAMEE-EE10", "nwalaam_ee10": "nwalaam-EE10", "nwalaam_ee30": "nwalaam-EE30"}
rows = cat("alaam__*.csv"); se = {(r["cell"], r["rep"]): r for r in rows if r["impl"] == "alaamee_ee10_se"}; out = []
for r in rows:
    if r["impl"] not in NAME: continue
    assert r["status"] == "ok", r
    m = r["cell"].rsplit("_", 1)[0]; e = se[(r["cell"], r["rep"])] if r["impl"] == "alaamee_ee10" else r
    n = len(r["names"].split("\t"))
    vec = lambda s: " ".join(s.split("\t")) if s else " ".join(["nan"] * n)
    out.append(dict(model=m, program=NAME[r["impl"]], seed=r["rep"], secs=r["secs"], converged=r["converged"] if r["converged"] in ("0", "1") else "",
                    effects=" ".join(r["names"].split("\t")), estimates=vec(e["ests"]), std_errors=vec(e["ses"]), tratios="", extra=r["info"]))
wr(B + "/more_families/results/alaam_fits_one.csv", out); print("alaam", len(out))
# Fisher-information standard errors from ALAAMEE's own dzA output: sqrt(diag(inv(cov(dzA)))) for t > 1000 in each run, averaged over the 10 runs
runs = {}
with tarfile.open(L + "/alaam_traces.tgz") as tf:
    for t in tf.getmembers():
        p = t.name.split("/")
        if t.isfile() and "_ee10_s" in t.name and p[-1].startswith("dzA_values_net_"):
            text = tf.extractfile(t).read().decode(); hdr = text.split("\n", 1)[0].split()
            a = np.loadtxt(io.StringIO(text), skiprows=1); a = a[a[:, hdr.index("t")] > 1000]
            x = a[:, [i for i, h in enumerate(hdr) if h not in ("t", "AcceptanceRate", "run")]]
            model, seed = p[-2].split("_ee10_s")
            if int(seed) > 5: continue   # trace folder of a smoke test, not one of the five seeds
            runs.setdefault("%s_%s" % (model, seed), []).append((np.sqrt(np.diag(np.linalg.inv(np.cov(x.T)))), len(x)))
fish = {k: dict(se=np.mean([s for s, _ in v], axis=0).tolist(), nsamp=int(np.mean([n for _, n in v])), runs=len(v)) for k, v in sorted(runs.items())}
assert len(fish) == 35 and all(v["runs"] == 10 for v in fish.values()), {k: v["runs"] for k, v in fish.items()}
json.dump(fish, open(B + "/more_families/results/alaamee_fisher_se_one.json", "w"), indent=1)
# ---------------- second-stage results (replace the results of the earlier releases)
RES = B + "/results"
for f in glob.glob(RES + "/cnt3_?.csv"): os.remove(f)
for f in sorted(os.listdir(L + "/results")):
    s = L + "/results/" + f
    if os.path.isdir(s): shutil.copytree(s, RES + "/" + f, dirs_exist_ok=True)
    else: shutil.copy(s, RES + "/" + f)
import sys, tempfile
sys.path.insert(0, B + "/scripts/benchmark")
_tmp = tempfile.mkdtemp(); os.environ["BENCH"] = _tmp; os.environ.setdefault("SCR", _tmp)
import summarize as SM
SM.RAW = B + "/timings/paper"; SM.SUM = RES + "/saom_agreement"
for study in ("saom_main", "saom_extra"):
    SM.saom([study + ".csv"], study + ".csv")
# check against the agreement table computed on the Linux machine (models S1 to S20, matched there by name)
mine = {r["model"]: float(r["max_diff_se"]) for r in rd(RES + "/saom_agreement/saom_main.csv")}
for r in rd(L + "/results/saom_agree_old_new.csv"):
    if r["model"] in mine: assert abs(mine[r["model"]] - float(r["new_maxz"])) <= 0.0051, (r["model"], mine[r["model"]], r["new_maxz"])

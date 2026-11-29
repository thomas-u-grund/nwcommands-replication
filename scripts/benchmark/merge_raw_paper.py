"""Builds timings/paper/ (the data of the paper) from timings/runs/rerun_3390/ (nwcommands 3.39.0, nwergm 1.16.1, nwsaom 1.9.2, nwdynam 1.11.2,
nwlsm 1.0.6, nwsbm 1.1.0): Stata rows of nwdynam and nwsaom from the quiet reruns, ergm study with 7 repeats. """
import csv, os, shutil
B = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); OUT = B + "/timings/paper"; os.makedirs(OUT, exist_ok=True)
def rd(p): return list(csv.DictReader(open(p)))
def wr(p, rows, fields):
    with open(p, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields); w.writeheader(); w.writerows(rows)
def merge(study, quiet, stata_impl):
    base = rd(B + "/timings/runs/rerun_3390/final/%s.csv" % study); fields = list(base[0].keys()); q = rd(B + "/timings/runs/rerun_3390/final/%s" % quiet)
    rows = [r for r in base if r["impl"] != stata_impl] + [r for r in q if r["impl"] == stata_impl]
    wr(OUT + "/%s.csv" % study, rows, fields); print(study, len(base), "->", len(rows))
merge("dynam", "dynam_nwdynam_quiet.csv", "nwdynam")
for s in ("saom_main", "saom_extra"):
    q = "%s_nwsaom_quiet.csv" % s
    if os.path.exists(B + "/timings/runs/rerun_3390/final/" + q): merge(s, q, "nwsaom")
    else: shutil.copy(B + "/timings/runs/rerun_3390/final/%s.csv" % s, OUT + "/%s.csv" % s); print(s, "loud (quiet rerun pending)")
# S14 (cell S500): RSiena repeats 2-5 rerun with the 300 s skip lifted (timings/runs/saom_s14/), appended to the main SAOM study
_m = OUT + "/saom_main.csv"; _rm = rd(_m); _fm = list(_rm[0].keys())
wr(_m, [r for r in _rm if not (r["cell"] == "S500" and r["impl"] == "RSiena" and r["rep"] in ("2", "3", "4", "5"))] + rd(B + "/timings/runs/rerun_3390/saom_s14/saom_main_s500.csv"), _fm)
# model X8 is not part of the study (poorly specified model); its rows stay in the raw run folders but not in timings/paper/
_p = OUT + "/saom_extra.csv"; _r = rd(_p); wr(_p, [r for r in _r if r["cell"] != "X8"], list(_r[0].keys()))
shutil.copy(B + "/timings/runs/rerun_3390/final/v110_sbm.csv", OUT + "/sbm.csv"); shutil.copy(B + "/timings/runs/rerun_3390/ergm_final/ergm.csv", OUT + "/ergm.csv")
shutil.copy(B + "/timings/runs/rerun_3390/final/lsm.csv", OUT + "/lsm.csv"); shutil.copy(B + "/timings/runs/rerun_3390/first/lsm_threads.csv", OUT + "/lsm_threads.csv")

# Both SAOM convergence diagnostics (overall maximum ratio; largest absolute t-ratio of a single parameter) for the 27 benchmark
# models: refits every converged-or-not benchmark fit with its seed, untimed, from temporary copies of the benchmark scripts that
# write one more line, and records whether the estimates equal those of the benchmark run.
# usage: python3 saom_tratios.py OUT.csv   env: BENCH, STATA, NWC, BENCH_ADOPATH, WORK, JOBS
import csv, os, subprocess, sys, tempfile, shutil
from concurrent.futures import ThreadPoolExecutor
B = os.environ["BENCH"]; W = os.environ["WORK"]; STATA = os.environ.get("STATA", "stata-mp")
S = f"{B}/scripts/benchmark"
r = open(f"{S}/saom_one.R").read(); key = 'wr("names", nm)'
assert r.count(key) == 1
open(f"{W}/saom_one_t.R", "w").write(r.replace(key, 'wr("tconv_ind", sprintf("%.5f", max(abs(ans$tconv)))); ' + key))
d = open(f"{S}/saom_one_quiet.do").read(); key = 'file write fh "converged`T\''
assert d.count(key) == 1
add = ('tempname TC\nmatrix `TC\' = e(tconv)\nlocal tind = 0\nforvalues j = 1/`=colsof(`TC\')\' {\n\tlocal tind = max(`tind\', abs(el(`TC\', 1, `j\')))\n}\n'
       'file write fh "tconv_ind`T\'`=string(`tind\', "%12.5f")\'" _n\n')
i = d.index('local eng "`e(engine)\'"')
d = d[:i] + add.replace('file write fh "tconv_ind`T\'`=string(`tind\', "%12.5f")\'" _n\n', "") + d[i:]
d = d.replace(key, 'file write fh "tconv_ind`T\'`=string(`tind\', "%12.5f")\'" _n\n' + key)
open(f"{W}/saom_one_t.do", "w").write(d)
raw = [x for f in ("saom_main", "saom_extra") for x in csv.DictReader(open(f"{B}/timings/paper/{f}.csv")) if x["impl"] in ("RSiena", "nwsaom") and x["status"] == "ok"]
def run(x):
    m, impl, seed = x["cell"], x["impl"], x["rep"]
    w = tempfile.mkdtemp(dir=W); out = f"{w}/out"; env = dict(os.environ, MODEL=m, SEED=seed, OUT=out, CORES="1", BENCH_PLUS=f"{w}/plus", BENCH_PROCS="1", OMP_NUM_THREADS="1")
    if impl == "RSiena": cmd = ["Rscript", f"{W}/saom_one_t.R", m, seed, out]
    else: shutil.copy(f"{W}/saom_one_t.do", f"{w}/fit.do"); cmd = [STATA, "-b", "do", "fit.do"]
    subprocess.run(cmd, cwd=w, env=env, capture_output=True, timeout=3600)
    res = {}
    if os.path.exists(out):
        for l in open(out):
            p = l.rstrip("\n").split("\t"); res[p[0].strip()] = [v.strip() for v in p[1:]]
    row = dict(model=m, program=impl, seed=seed, tconv_max=res.get("tconv_max", [""])[0], tconv_ind_max=res.get("tconv_ind", [""])[0], bench_converged=x["converged"])
    if "ests" in res:
        a = [float(v) for v in res["ests"]]; b = [float(v) for v in x["ests"].split("\t")]; se = [float(v) for v in x["ses"].split("\t")]
        row["max_diff_from_benchmark_in_se"] = "%.2e" % max(abs(u - v) / s for u, v, s in zip(a, b, se) if s > 0)
    else: row["max_diff_from_benchmark_in_se"] = ""
    shutil.rmtree(w, ignore_errors=True); print(row, flush=True); return row
with ThreadPoolExecutor(int(os.environ.get("JOBS", "4"))) as ex: rows = list(ex.map(run, raw))
with open(sys.argv[1], "w", newline="") as fh:
    c = csv.DictWriter(fh, list(rows[0])); c.writeheader(); c.writerows(rows)

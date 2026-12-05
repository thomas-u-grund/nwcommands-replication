# The six SAOM benchmark models on copies of the Glasgow data (S12-S15, S19, S20), refitted with the corrected data script and the
# seeds of the benchmark, untimed; compared with the benchmark runs (estimates, standard errors, convergence ratio).
# env: BENCH, STATA, RELEASES = "label=folder,label=folder" (folders with checkouts of nwcommands and nwsaom).  usage: ... OUT.csv
import csv, os, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
B = os.environ["BENCH"]; STATA = os.environ.get("STATA", "stata-mp")
REL = dict(x.split("=", 1) for x in os.environ["RELEASES"].split(","))
raw = [x for f in ("saom_main", "saom_extra") for x in csv.DictReader(open(f"{B}/timings/paper/{f}.csv"))
       if x["impl"] == "nwsaom" and x["status"] == "ok" and x["cell"] in ("S100", "S200", "S500", "T200", "R4", "R5")]
def run(job):
    x, lab = job; root = REL[lab]; w = tempfile.mkdtemp(); out = f"{w}/out"
    path = ":".join(f"{root}/{p}{s}" for p in ("nwcommands", "nwsaom") for s in ("", "/lib", "/lib/plugins/macos", "/lib/plugins/unix"))
    env = dict(os.environ, BENCH=B, BENCH_ADOPATH=path, NWC=f"{root}/nwcommands", BENCH_PLUS=f"{w}/plus", BENCH_PROCS="1", OUT=out, SEED=x["rep"], CORES="1", MODEL=x["cell"])
    shutil.copy(f"{B}/scripts/benchmark/saom_one_quiet.do", f"{w}/fit.do")
    subprocess.run([STATA, "-b", "do", "fit.do"], cwd=w, env=env, capture_output=True)
    res = {l.split("\t")[0]: l.rstrip("\n").split("\t")[1:] for l in open(out)} if os.path.exists(out) else {}
    shutil.rmtree(w, ignore_errors=True)
    return dict(model=x["cell"], seed=x["rep"], release=lab, ran=int(bool(res)),
                same_estimates=int(res.get("ests") == x["ests"].split("\t")), same_ses=int(res.get("ses") == x["ses"].split("\t")),
                same_converged=int(res.get("converged", [""])[0] == x["converged"]), tconv_max=res.get("tconv_max", [""])[0])
jobs = [(x, lab) for x in raw for lab in REL]
with ThreadPoolExecutor(int(os.environ.get("JOBS", "5"))) as ex: rows = list(ex.map(run, jobs))
with open(sys.argv[1], "w", newline="") as fh:
    c = csv.DictWriter(fh, list(rows[0])); c.writeheader(); c.writerows(rows)
for lab in REL:
    q = [r for r in rows if r["release"] == lab]
    print(lab, "fits", len(q), "ran", sum(r["ran"] for r in q), "same estimates", sum(r["same_estimates"] for r in q), "same SEs", sum(r["same_ses"] for r in q), "same convergence", sum(r["same_converged"] for r in q))

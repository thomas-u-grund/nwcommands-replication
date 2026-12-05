"""Seconds per Monte Carlo step in complete fits without log-likelihood evaluation: fit time (no gdb) / counted steps of the same seed (the steps column of results/cnt3_*.csv, counted without the untimed warm-up fit).
Usage: source env/env.sh; python3 scripts/profiling/step_time3.py -> results/step_time3.csv"""
import os, subprocess, csv, re
B = os.environ["BENCH"]; STATA = os.environ["STATA"]; NW3 = os.environ["NW3"]; NWC = NW3 + "/nwcommands"
ADO = ":".join([NWC, NWC + "/lib", NWC + "/lib/plugins/unix", NW3 + "/nwergm", NW3 + "/nwergm/lib", NW3 + "/nwergm/lib/plugins/unix"])
st = {}
import glob
for f in sorted(glob.glob(B + "/results/cnt3_?.csv")):
    for r in csv.DictReader(open(f)):
        if r["loglik"] == "0": st[(r["program"], r["model"], int(r["seed"]))] = (int(r["steps"]), int(r["sampler_calls"]))
rows = []
for model in ("B4", "B5", "B6", "Lazega", "Mesa"):
    for seed in (1, 2, 3):
        o = subprocess.run(["taskset", "-c", "6", "Rscript", B + "/scripts/profiling/ergm_fit1.R", model, str(seed), "/tmp/x"], env=dict(os.environ, BENCH=B), capture_output=True, text=True).stdout
        secs = float(re.search(r"FITSECS ([0-9.]+)", o).group(1)); s, c = st[("ergm", model, seed)]
        rows.append(["ergm", model, seed, secs, s, c, secs / s * 1e6]); print(rows[-1], flush=True)
        out = "/tmp/stt_%s_%d.tsv" % (model, seed)
        env = dict(os.environ, MODEL=model, SEED=str(seed), OUT=out, BENCH=B, BENCH_PLUS=os.environ["SCR"] + "/plus_empty", NWC=NWC, BENCH_ADOPATH=ADO, EXTRA="nologlik", BENCH_PROCS="1")
        subprocess.run(["taskset", "-c", "6", "timeout", "900", STATA, "-b", "do", B + "/scripts/benchmark/ergm_nw.do"], env=env, cwd=B + "/logs", capture_output=True)
        secs = float(re.search(r"secs\t([0-9.]+)", open(out).read()).group(1)); s, c = st[("nwergm", model, seed)]
        rows.append(["nwergm", model, seed, secs, s, c, secs / s * 1e6]); print(rows[-1], flush=True)
w = csv.writer(open(B + "/results/step_time3.csv", "w", newline="")); w.writerow(["program", "model", "seed", "secs", "steps", "sampler_calls", "us_per_step"]); w.writerows(rows)

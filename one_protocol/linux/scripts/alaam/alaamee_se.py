"""ALAAMEE's R-script standard errors of the 10 EE runs of one fit (timed separately).  Usage: alaamee_se.py MODEL SEED OUTFILE  (env BENCH)
Runs R/computeALAMEEcovariance.R on $BENCH/alaam_traces/<MODEL>_ee10_s<SEED>/ ; secs = wall time of the Rscript call; ests/ses/names = pooled estimates and SEs parsed from its output."""
import os, sys, re, subprocess, time
B = os.environ.get("BENCH", os.path.expanduser("~/nwtest/one")); sys.path.insert(0, B + "/scripts/alaam")
from common import MODELS
model, seed, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
d = f"{B}/alaam_traces/{model}_ee10_s{seed}"
if not os.path.exists(d + "/theta_values_net_9.txt"): raise SystemExit("traces missing")
env = dict(os.environ, R_LIBS_USER=f"{os.path.expanduser('~/nwtest/more')}/Rlib:{os.path.expanduser('~/R/x86_64-pc-linux-gnu-library/4.6')}", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1")
t0 = time.time()
r = subprocess.run(["Rscript", B + "/scr/ALAAMEE/R/computeALAMEEcovariance.R", "theta_values_net", "dzA_values_net"], cwd=d, env=env, capture_output=True, text=True)
secs = time.time() - t0
open(d + "/cov.txt", "w").write(r.stdout); open(d + "/cov.err", "w").write(r.stderr)
pooled = r.stdout.split("Pooled")[-1]; est, se = [], []
for ln in pooled.splitlines():
    t = ln.split()
    if len(t) in (5, 6) and re.match(r"^-?[0-9.eE+-]+$|^NA$", t[1]) and (len(t) == 5 or t[5] == "*"): est.append(t[1]); se.append(t[3])
open(out, "w").write(f"secs\t{secs:.3f}\nconverged\t{int(len(est)==len(MODELS[model]['effects']))}\niters\t.\nnames\t" + "\t".join(MODELS[model]["effects"]) + "\nests\t" + "\t".join(est) + "\nses\t" + "\t".join(se) + "\nversion\tALAAMEE R computeALAMEEcovariance.R\n")

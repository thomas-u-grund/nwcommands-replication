"""Work counts of ALAAMEE's SA from its stdout logs.  One row per fit (model, seed): number of SA runs (loops), steps (sampler calls) and proposals in
phase 1, 2, 3 (summed over the runs), total estimation time printed by ALAAMEE.  Steps = sampler calls; proposals = steps x 'iters per step' (+ the phase-3 burn-in, one call of `burnin` proposals).
Usage: BENCH=... python3 count_alaamee_sa.py -> resultsB/B_alaamee_sa_counts.csv"""
import os, re, csv, glob
B = os.environ["BENCH"]; rows = []
for d in sorted(glob.glob(B + "/alaam/work/main/*_sa_s*")):
    tag = os.path.basename(d); model, _, s = tag.split("_"); log = d + "/stdout_sa_0.log"
    if not os.path.exists(log): continue
    T = open(log).read()
    runs = len(re.findall(r"Running stochastic approximation \(run", T))
    p1s = p1p = p2s = p2p = p3s = p3p = 0; ph1 = []; cur = None
    for line in T.splitlines():
        m = re.match(r"Phase 1 steps =\s+(\d+) iters per step =\s+(\d+)", line)
        if m: a, b = int(m[1]), int(m[2]); p1s += a; p1p += a*b; cur = b
        m = re.match(r"Phase 2 subphases =\s+(\d+)\s+iters per step =\s+(\d+)", line)
        if m: cur = int(m[2])
        m = re.match(r"\s+subphase \d+ finished after (\d+) iterations", line)
        if m: p2s += int(m[1]); p2p += int(m[1])*cur
        m = re.match(r"Phase 3 steps =\s+(\d+) iters per step =\s+(\d+) burnin =\s+(\d+)", line)
        if m: a, b, c = int(m[1]), int(m[2]), int(m[3]); p3s += a; p3p += a*b + c
    t = re.search(r"Total estimation time \( *(\d+) *runs\) was ([0-9.eE+-]+) s", T)
    rows.append(dict(model=model, seed=s.lstrip("s"), sa_runs=runs, sa_runs_reported=t[1] if t else "", phase1_steps=p1s, phase2_steps=p2s, phase3_steps=p3s, steps_total=p1s+p2s+p3s,
                     proposals_phase1=p1p, proposals_phase2=p2p, proposals_phase3_incl_burnin=p3p, proposals_total=p1p+p2p+p3p, converged=int("Converged." in T), est_secs=t[2] if t else ""))
os.makedirs(B + "/resultsB", exist_ok=True)
w = csv.DictWriter(open(B + "/resultsB/B_alaamee_sa_counts.csv", "w", newline=""), list(rows[0])); w.writeheader(); w.writerows(rows)
for r in rows: print(r["model"], r["seed"], "runs", r["sa_runs"], "steps", r["steps_total"], "proposals %.3g" % r["proposals_total"], "conv", r["converged"], "secs", r["est_secs"])

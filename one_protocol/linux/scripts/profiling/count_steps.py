"""Direct count of the Monte Carlo steps of complete fits (no log-likelihood evaluation): ergm via a breakpoint on MCMC_wrapper (samplesize, burnin, interval),
nwergm via a breakpoint on stata_call (mode 0 = sampling; samplesize, burnin, interval in the argument string).  steps of a call = burnin + (samplesize - 1) * interval.
Usage: source env/env.sh; python3 scripts/profiling/count_steps.py -> results/mc_steps.csv"""
import os, subprocess, csv, re
B = os.environ["BENCH"]; STATA = os.environ["STATA"]; NW3 = os.environ["NW3"]; NWC = NW3 + "/nwcommands"
RLIB = os.environ["R_LIBS_USER"]
G_R = '''set breakpoint pending on
set pagination off
handle SIGUSR1 SIGUSR2 SIGALRM SIGCHLD SIGSEGV nostop noprint pass
break MCMC_wrapper
commands
silent
printf "EC %d %d %d\\n", (int)Rf_asInteger(samplesize), (int)Rf_asInteger(burnin), (int)Rf_asInteger(interval)
continue
end
run
'''
G_S = '''set breakpoint pending on
set pagination off
handle SIGUSR1 SIGUSR2 SIGALRM SIGCHLD SIGSEGV nostop noprint pass
break stata_call
commands
silent
printf "SC %s\\n", *(char **)$rsi
continue
end
run
'''
open("/tmp/g_r.gdb", "w").write(G_R); open("/tmp/g_s.gdb", "w").write(G_S)
ADO = ":".join([NWC, NWC + "/lib", NWC + "/lib/plugins/unix", NW3 + "/nwergm", NW3 + "/nwergm/lib", NW3 + "/nwergm/lib/plugins/unix"])
rows = []
for model in ("B4", "B5", "B6", "Lazega", "Mesa"):
    for seed in (1, 2, 3, 4, 5):
        env = dict(os.environ, BENCH=B, R_LIBS_USER=RLIB)
        out = subprocess.run(["taskset", "-c", "6", "timeout", "900", "gdb", "-batch", "-x", "/tmp/g_r.gdb", "--args", "Rscript", B + "/scripts/profiling/ergm_fit1.R", model, str(seed), "/tmp/x"], env=env, capture_output=True, text=True); out = out.stdout + out.stderr
        calls = [tuple(map(int, m)) for m in re.findall(r"^EC (\d+) (\d+) (\d+)", out, re.M)]
        steps = sum(b + max(s - 1, 0) * i for s, b, i in calls); draws = sum(s for s, b, i in calls)
        rows.append(["ergm", model, seed, len(calls), draws, steps]); print(rows[-1], flush=True)
        env = dict(os.environ, MODEL=model, SEED=str(seed), OUT="/tmp/x", BENCH=B, BENCH_PLUS=os.environ["SCR"] + "/plus_empty", NWC=NWC, BENCH_ADOPATH=ADO, EXTRA="nologlik", BENCH_PROCS="1")
        out = subprocess.run(["taskset", "-c", "6", "timeout", "900", "gdb", "-batch", "-x", "/tmp/g_s.gdb", "--args", STATA, "-b", "do", B + "/scripts/benchmark/ergm_nw.do"], env=env, cwd=B + "/logs", capture_output=True, text=True); out = out.stdout + out.stderr
        calls = []
        for m in re.findall(r"^SC (.*)$", out, re.M):
            t = m.split()
            if t and t[0] == "0" and len(t) > 8: calls.append((int(float(t[5])), int(float(t[6])), int(float(t[7]))))
        # tokens: mode n directed bipartite nties_in samplesize burnin interval
        steps = sum(b + max(s - 1, 0) * i for s, b, i in calls); draws = sum(s for s, b, i in calls)
        rows.append(["nwergm", model, seed, len(calls), draws, steps]); print(rows[-1], flush=True)
w = csv.writer(open(B + "/results/mc_steps.csv", "w", newline="")); w.writerow(["program", "model", "seed", "sampler_calls", "draws", "steps"]); w.writerows(rows)

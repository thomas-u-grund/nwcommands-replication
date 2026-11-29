"""Monte Carlo steps of complete fits, with and without the log-likelihood evaluation; seeds 1-7; gdb breakpoints on the sampler entry of each program.
Usage: source env/env4.sh; python3 scripts/profiling/count_steps2.py LANE CORE MODEL[,MODEL...]  -> results/mc_steps2_<LANE>.csv"""
import os, subprocess, csv, re, sys
B = os.environ["BENCH"]; STATA = os.environ["STATA"]; NW3 = os.environ["NW3"]; NWC = NW3 + "/nwcommands"
lane, core, models = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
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
open("/tmp/g2_r_%s.gdb" % lane, "w").write(G_R); open("/tmp/g2_s_%s.gdb" % lane, "w").write(G_S)
ADO = ":".join([NWC, NWC + "/lib", NWC + "/lib/plugins/unix", NW3 + "/nwergm", NW3 + "/nwergm/lib", NW3 + "/nwergm/lib/plugins/unix"])
out = B + "/results/" + os.environ.get("OUTPFX", "mc_steps2") + "_%s.csv" % lane
w = csv.writer(open(out, "w", newline="")); w.writerow(["program", "model", "seed", "loglik", "sampler_calls", "draws", "steps", "calls_other_modes", "planned"])
for model in models:
    for ll in os.environ.get("LLMODES", "1 0").split():
        for seed in range(1, int(os.environ.get('NSEEDS', '7')) + 1):
            env = dict(os.environ, BENCH=B, LOGLIK=ll)
            o = subprocess.run(["taskset", "-c", core, "timeout", "1500", "gdb", "-batch", "-x", "/tmp/g2_r_%s.gdb" % lane, "--args", "Rscript", B + "/scripts/profiling/ergm_fit1b.R", model, str(seed), "/tmp/x"], env=env, capture_output=True, text=True)
            o = o.stdout + o.stderr
            calls = [tuple(map(int, m)) for m in re.findall(r"^EC (\d+) (\d+) (\d+)", o, re.M)]
            steps = sum(b + max(s - 1, 0) * i for s, b, i in calls); draws = sum(s for s, b, i in calls)
            w.writerow(["ergm", model, seed, ll, len(calls), draws, steps, 0, sum(b + s_ * i for s_, b, i in calls)]); print("ergm", model, seed, ll, len(calls), steps, flush=True)
            env = dict(os.environ, MODEL=model, SEED=str(seed), OUT="/tmp/x2_%s" % lane, BENCH=B, BENCH_PLUS=os.environ["SCR"] + "/plus_empty", NWC=NWC, BENCH_ADOPATH=ADO, EXTRA=("" if ll == "1" else "nologlik"), BENCH_PROCS="1")
            o = subprocess.run(["taskset", "-c", core, "timeout", "1500", "gdb", "-batch", "-x", "/tmp/g2_s_%s.gdb" % lane, "--args", STATA, "-b", "do", B + "/scripts/profiling/ergm_nw_count.do"], env=env, cwd=B + "/logs", capture_output=True, text=True)
            o = o.stdout + o.stderr
            calls = []; other = 0
            for m in re.findall(r"^SC (.*)$", o, re.M):
                t = m.split()
                if t and t[0] == "0" and len(t) > 8: calls.append((int(float(t[5])), int(float(t[6])), int(float(t[7]))))
                else: other += 1
            steps = sum(b + max(s - 1, 0) * i for s, b, i in calls); draws = sum(s for s, b, i in calls)
            w.writerow(["nwergm", model, seed, ll, len(calls), draws, steps, other, sum(b + s_ * i for s_, b, i in calls)]); print("nwergm", model, seed, ll, len(calls), steps, other, flush=True)

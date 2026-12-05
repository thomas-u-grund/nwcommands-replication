"""Run all ALAAMEE jobs (SA and EE) in parallel on distinct P-cores, one fresh process per job.
EE: NRUNS runs per (model, seed), run r uses python seed 1000*seed + r; SA: one process per (model, seed), python seed = seed."""
import os, sys, subprocess, time, itertools, queue, threading
H = os.path.expanduser("~/nwtest/more"); W = H + "/alaam/work/main"
MODELS = sys.argv[1].split(","); SEEDS = [int(x) for x in sys.argv[2].split(",")]; NRUNS = int(sys.argv[3]); CORES = [int(x) for x in sys.argv[4].split(",")]
jobs = []
for s in SEEDS:
    for m in MODELS:
        jobs.append((m, "sa", s, 0))
for s in SEEDS:
    for m in MODELS:
        for r in range(NRUNS): jobs.append((m, "ee", s, r))
q = queue.Queue()
for j in jobs: q.put(j)
lock = threading.Lock(); logf = open(H + "/logs/alaamee_all.log", "a")
def worker(core):
    while True:
        try: m, me, s, r = q.get_nowait()
        except queue.Empty: return
        d = f"{W}/{m}_{me}_s{s}"; out = f"{d}/fit_{me}_{r}.out"
        if os.path.exists(out): continue
        os.makedirs(d, exist_ok=True)
        seed = s if me == "sa" else 1000 * s + r
        t0 = time.time()
        with open(f"{d}/stdout_{me}_{r}.log", "w") as lf:
            p = subprocess.run(["taskset", "-c", str(core), "perl", "-e", "alarm 3600; exec @ARGV", "python3", H + "/scripts/alaam/alaamee_fit.py", m, me, str(seed), str(r), d],
                               stdout=lf, stderr=subprocess.STDOUT, env=dict(os.environ, OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", PYTHONHASHSEED="0"))
        with lock:
            logf.write(f"{time.strftime('%F %T')} core {core} {m} {me} seed {s} run {r} rc {p.returncode} wall {time.time()-t0:.1f}\n"); logf.flush()
ths = [threading.Thread(target=worker, args=(c,)) for c in CORES]
[t.start() for t in ths]; [t.join() for t in ths]
open(H + "/alaam/work/main/ALAAMEE_DONE", "w").write("done\n")

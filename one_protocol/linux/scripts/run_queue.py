"""Three lanes (cores 4, 6, 8; the sibling threads 5, 7, 9 stay idle) take jobs from jobs.txt in order.  Line format: id|command  (command run with env/env.sh sourced, BENCH_LANE and BENCH_CPUS set).
A job is done when its id is in jobs.done (written when the command exits with 0).  jobs.txt may grow while the queue runs; the queue waits for new jobs until the file STOP exists.
Resumable: restart the script; the plans skip fits already in their raw CSV."""
import os, subprocess, threading, time
B = os.path.expanduser("~/nwtest/one"); JOBS = B + "/jobs.txt"; DONE = B + "/jobs.done"; LANES = {"A": "4", "B": "6", "C": "8"}
lock = threading.Lock(); running = set()
def done(): return set(open(DONE).read().split()) if os.path.exists(DONE) else set()
def next_job():
    with lock:
        d = done()
        for l in open(JOBS):
            l = l.strip()
            if not l or l.startswith("#"): continue
            i, cmd = l.split("|", 1)
            if i not in d and i not in running: running.add(i); return i, cmd
    return None
def lane(name, cpu):
    while True:
        j = next_job()
        if j is None:
            if os.path.exists(B + "/STOP"): return
            time.sleep(60); continue
        i, cmd = j; t0 = time.time()
        env = dict(os.environ, BENCH_LANE=name, BENCH_CPUS=cpu)
        with open(f"{B}/logs/job_{i}.log", "a") as lf:
            p = subprocess.run(["bash", "-c", f"source {B}/env/env.sh; cd {B}/scripts/benchmark; {cmd}"], stdout=lf, stderr=subprocess.STDOUT, env=env)
        with lock:
            running.discard(i)
            with open(B + "/logs/queue.log", "a") as q: q.write(f"{time.strftime('%F %T')} lane {name} cpu {cpu} job {i} rc {p.returncode} {time.time()-t0:.0f}s\n")
            if p.returncode == 0:
                with open(DONE, "a") as d: d.write(i + "\n")
ts = [threading.Thread(target=lane, args=a) for a in LANES.items()]
[t.start() for t in ts]; [t.join() for t in ts]
open(B + "/QUEUE_FINISHED", "w").write("done\n")

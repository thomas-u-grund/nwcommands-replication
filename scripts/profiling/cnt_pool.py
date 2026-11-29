"""Run shell jobs in parallel, each pinned to its own core.  Usage: cnt_pool.py JOBFILE [CORES]  (job line: command with {core} placeholder)"""
import sys, subprocess, queue, threading
jobs = [l.strip() for l in open(sys.argv[1]) if l.strip() and not l.startswith("#")]
cores = queue.Queue()
for c in (sys.argv[2].split(",") if len(sys.argv) > 2 else [str(i) for i in range(2, 16)]): cores.put(c)
jq = queue.Queue()
for j in jobs: jq.put(j)
def worker():
    while True:
        try: j = jq.get_nowait()
        except queue.Empty: return
        c = cores.get()
        try: subprocess.run(j.replace("{core}", c), shell=True)
        finally: cores.put(c)
        print("done", j.replace("{core}", c), flush=True)
ts = [threading.Thread(target=worker) for _ in range(cores.qsize())]
[t.start() for t in ts]; [t.join() for t in ts]

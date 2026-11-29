"""Windows port of benchlib.py (the Linux driver). Same protocol, same CSV columns, same repeat rule.
Only the OS-specific parts differ:
  * pinning: the driver pins ITSELF (SetProcessAffinityMask) to the logical CPU(s) in BENCH_CPUS; every fit process inherits it
  * kill switch 600 s: subprocess timeout + `taskkill /F /T` (whole process tree) instead of `perl alarm`
  * lock: msvcrt.locking instead of fcntl.flock
  * n_other: tasklist instead of ps
  * load1: no /proc/loadavg on Windows; recorded instead = CPU busy over 0.5 s, in logical-core equivalents (GetSystemTimes)
Cell lists and settings are untouched.
"""
import csv, os, subprocess, sys, time, ctypes, msvcrt

KILL = 600
FIELDS = ["pkg", "cell", "group", "rank", "impl", "rep", "status", "load1", "n_other", "wall", "secs", "converged",
          "iters", "ll", "names", "ests", "ses", "info", "start"]
NCPU = os.cpu_count() or 1

def pin_self(cpus):
    """cpus: comma list of logical processor numbers, e.g. '8' or '8,10'."""
    if not cpus:
        return
    mask = 0
    for c in str(cpus).split(","):
        mask |= 1 << int(c)
    k = ctypes.windll.kernel32
    k.GetCurrentProcess.restype = ctypes.c_void_p
    k.SetProcessAffinityMask.argtypes = [ctypes.c_void_p, ctypes.c_size_t]
    ok = k.SetProcessAffinityMask(k.GetCurrentProcess(), mask)
    if not ok:
        raise RuntimeError("SetProcessAffinityMask failed")

class _FT(ctypes.Structure):
    _fields_ = [("lo", ctypes.c_uint32), ("hi", ctypes.c_uint32)]

def _ft(f): return (f.hi << 32) | f.lo

def load1():
    try:
        i, k, u = _FT(), _FT(), _FT()
        g = ctypes.windll.kernel32.GetSystemTimes
        g(ctypes.byref(i), ctypes.byref(k), ctypes.byref(u)); a = (_ft(i), _ft(k), _ft(u))
        time.sleep(0.5)
        g(ctypes.byref(i), ctypes.byref(k), ctypes.byref(u)); b = (_ft(i), _ft(k), _ft(u))
        di, dk, du = b[0] - a[0], b[1] - a[1], b[2] - a[2]
        tot = dk + du          # kernel time includes idle
        return (tot - di) / tot * NCPU if tot else float("nan")
    except Exception:
        return float("nan")

NAMES = ("statamp-64.exe", "statase-64.exe", "statabe-64.exe", "stata.exe", "rscript.exe", "r.exe", "rterm.exe")
def n_other():
    out = subprocess.check_output(["tasklist", "/FO", "CSV", "/NH"], text=True, errors="replace").splitlines()
    n = 0
    for l in out:
        nm = l.split('","')[0].strip('"').lower()
        if nm in NAMES:
            n += 1
    return n

def parse_out(path):
    d = {}
    if not os.path.exists(path):
        return d
    for l in open(path):
        l = l.rstrip("\n")
        if "\t" in l:
            k, v = l.split("\t", 1)
            d[k] = v
    return d

def run_one(argv, env, out, logdir, tag):
    """Run one fit; returns (status, wall)."""
    if os.path.exists(out):
        os.remove(out)
    e = dict(os.environ); e.update(env); e["OUT"] = out
    for k in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
        e.setdefault(k, "1")
    os.makedirs(logdir, exist_ok=True)
    t0 = time.time()
    with open(os.path.join(logdir, tag + ".out"), "w") as lf:
        p = subprocess.Popen(argv, env=e, cwd=logdir, stdout=lf, stderr=subprocess.STDOUT)
        try:
            rc = p.wait(timeout=KILL)
        except subprocess.TimeoutExpired:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(p.pid)], capture_output=True)   # our own process tree only
            rc = -9
            try: p.wait(timeout=30)
            except Exception: pass
    wall = time.time() - t0
    if os.path.exists(out):
        status = "ok"
    elif wall >= KILL - 2 or rc == -9:
        status = "timeout"
    else:
        status = "error"
    if status == "ok":
        for ext in (".out", ".log"):
            q = os.path.join(logdir, tag + ext)
            if os.path.exists(q): os.remove(q)
    else:   # keep the Stata log of a failure (Stata writes <dofile>.log into the working directory)
        for a in argv:
            if a.lower().endswith(".do"):
                lg = os.path.join(logdir, os.path.splitext(os.path.basename(a))[0] + ".log")
                if os.path.exists(lg):
                    try: os.replace(lg, os.path.join(logdir, tag + ".log"))
                    except Exception: pass
    return status, wall

def read_done(raw):
    done = {}
    if os.path.exists(raw):
        for r in csv.DictReader(open(raw)):
            done[(r["cell"], r["impl"], int(r["rep"]))] = r
    return done

def run_plan(pkg, cells, raw, workdir, maxreps=7, log=print):
    maxreps = min(maxreps, int(os.environ.get("MAXREPS", maxreps)))
    pin_self(os.environ.get("BENCH_CPUS", ""))
    os.makedirs(workdir, exist_ok=True)
    global _LOCK
    lockdir = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "logs")
    os.makedirs(lockdir, exist_ok=True)
    _LOCK = open(os.path.join(lockdir, ".bench%s.lock" % os.environ.get("BENCH_LANE", "")), "w")
    msvcrt.locking(_LOCK.fileno(), msvcrt.LK_LOCK, 1)
    done = read_done(raw)
    new = not os.path.exists(raw)
    fh = open(raw, "a", newline="")
    w = csv.DictWriter(fh, FIELDS)
    if new: w.writeheader()
    bad = {}
    for r in done.values():
        if r["status"] in ("timeout",) or (r["secs"] not in ("", "NA") and float(r["secs"]) > 300):
            bad[(r["group"], r["impl"])] = True
    def record(c, im, rep, status, wall, d, l1, no):
        row = dict(pkg=pkg, cell=c["cell"], group=c["group"], rank=c["rank"], impl=im["name"], rep=rep, status=status,
                   load1="%.2f" % l1, n_other=no, wall="%.2f" % wall, secs=d.get("secs", ""), converged=d.get("converged", ""),
                   iters=d.get("iters", ""), ll=d.get("ll", ""), names=d.get("names", ""),
                   ests=d.get("ests", ""), ses=d.get("ses", ""),
                   info=d.get("version", d.get("info", "")), start=time.strftime("%Y-%m-%d %H:%M:%S"))
        w.writerow(row); fh.flush()
        return row
    def fit(c, im, rep):
        key = (c["cell"], im["name"], rep)
        if key in done:
            return done[key]
        no = 0
        if not os.environ.get("BENCH_LANE"):
            for _ in range(30):
                no = n_other()
                if no == 0: break
                time.sleep(2)
        else:
            no = n_other()
        l1 = load1()
        out = os.path.join(workdir, "out_%s_%s_%d.tsv" % (c["cell"], im["name"], rep)).replace("\\", "/")
        fmt = dict(rep=rep, out=out, seed=rep)
        argv = [a.format(**fmt) for a in im["argv"]]
        env = {k: v.format(**fmt) for k, v in im.get("env", {}).items()}
        tag = "%s_%s_%d" % (c["cell"], im["name"], rep)
        status, wall = run_one(argv, env, out, os.path.join(workdir, "failed"), tag)
        d = parse_out(out) if status == "ok" else {}
        if status == "ok" and os.path.exists(out): os.remove(out)
        row = record(c, im, rep, status, wall, d, l1, no)
        log("%s %-14s %-12s rep %d %-8s %8s s  load %.2f  other %d" % (pkg, c["cell"], im["name"], rep, status, row["secs"] or "-", l1, no))
        if status == "timeout" or (row["secs"] and float(row["secs"]) > 300):
            bad[(c["group"], im["name"])] = True
        return row
    for c in cells:
        impls = []
        for im in c["impls"]:
            if (c["group"], im["name"]) in bad:
                key = (c["cell"], im["name"], 1)
                if key not in done:
                    record(c, im, 1, "skipped", 0.0, {}, load1(), 0)
                    log("%s %-14s %-12s skipped (too slow on a smaller cell)" % (pkg, c["cell"], im["name"]))
            else:
                impls.append(im)
        if not impls: continue
        first = [fit(c, im, 1) for im in impls]
        tmax = 0.0; to = False
        for r in first:
            if r["status"] == "timeout": to = True
            elif r["secs"] not in ("", "NA"): tmax = max(tmax, float(r["secs"]))
        reps = 1 if (to or tmax > 400) else (3 if tmax > 200 else 5 if tmax > 60 else maxreps)
        reps = min(reps, c.get("maxreps", maxreps))
        for rep in range(2, reps + 1):
            for im in impls:
                if any(r["status"] == "timeout" for r in first if r["impl"] == im["name"]):
                    continue
                fit(c, im, rep)
    fh.close()

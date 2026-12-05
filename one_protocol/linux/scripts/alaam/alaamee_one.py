"""One ALAAMEE fit (one protocol): fresh process, untimed warm-up fit in the same process, timer around the estimation call(s) only.
Usage: alaamee_one.py MODEL METHOD(sa|ee10) SEED OUTFILE   (env BENCH)
sa:   random.seed(SEED); estimateALAAMSA.run_on_network_attr (ALAAMEE's loop of up to 20 SA runs until |t|<0.1), goodness of fit skipped (as before).
ee10: 10 EE runs in sequence in this process (run r: random.seed(1000*SEED + r), 50,000 iterations, theta/dzA traces kept in $BENCH/alaam_traces/<MODEL>_ee10_s<SEED>/); time = the 10 runs.
Warm-up (untimed, same process, same method): karate (K1) EE run of 500 iterations (ee10) / the same for sa, in a scratch folder."""
import sys, os, time, random, io, re, tempfile
B = os.environ.get("BENCH", os.path.expanduser("~/nwtest/one")); sys.path.insert(0, B + "/scripts/alaam"); sys.path.insert(0, B + "/scr/ALAAMEE/python")
from functools import partial
from common import *
model, method, seed, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), os.path.abspath(sys.argv[4])
import changeStatisticsALAAM as U
import changeStatisticsALAAMdirected as Dd
from changeStatisticsALAAM import param_func_to_label
def funcs_of(M):
    def func(e):
        if e == "density": return U.changeDensity
        if e == "activity": return U.changeActivity
        if e == "contagion": return (Dd if M["directed"] else U).changeContagion
        if e == "triangle1": return U.changeTriangleT1
        if e == "sender": return Dd.changeSender
        if e == "receiver": return Dd.changeReceiver
        if e.startswith("ego("):
            v = e[4:-1]; return partial(U.changeoOb, v) if v in M["bin"] else partial(U.changeoOc, v)
        raise ValueError(e)
    return [func(e) for e in M["effects"]]
def kw_of(M):
    dd = f"{D}/{M['data']}"
    return dd, dict(outcome_bin_filename=dd + "/outcome.txt", binattr_filename=(dd + "/binattr.txt") if M["bin"] else None,
                    contattr_filename=(dd + "/contattr.txt") if M["cont"] else None, directed=M["directed"])
import estimateALAAMEE, estimateALAAMSA
# ---- warm-up (untimed): karate EE, 500 iterations, in a scratch folder; stdout silenced
Mw = MODELS["K1"]; ddw, kww = kw_of(Mw); fw = funcs_of(Mw); lw = [param_func_to_label(f) for f in fw]
cwd0 = os.getcwd(); scratch = tempfile.mkdtemp(prefix="alaamee_warm_"); os.chdir(scratch); random.seed(99)
old = sys.stdout; sys.stdout = io.StringIO()
try:
    estimateALAAMEE.run_on_network_attr(ddw + "/net.net", fw, lw, kww["outcome_bin_filename"], binattr_filename=None, contattr_filename=None, EEiterations=500, run=0, directed=False)
finally: sys.stdout = old
os.chdir(cwd0)
# ---- the fit
M = MODELS[model]; dd, kw = kw_of(M); funcs = funcs_of(M); labels = [param_func_to_label(f) for f in funcs]
def wr(d): open(out, "w").write("".join(f"{k}\t{v}\n" for k, v in d.items()))
if method == "ee10":
    work = f"{B}/alaam_traces/{model}_ee10_s{seed}"; os.makedirs(work, exist_ok=True); os.chdir(work)
    old = sys.stdout; sys.stdout = open(work + "/stdout.log", "w"); t0 = time.time(); per = []
    try:
        for r in range(int(os.environ.get("ALAAMEE_RUNS", "10"))):
            random.seed(1000 * seed + r); t1 = time.time()
            estimateALAAMEE.run_on_network_attr(dd + "/net.net", funcs, labels, kw["outcome_bin_filename"], binattr_filename=kw["binattr_filename"],
                contattr_filename=kw["contattr_filename"], EEiterations=int(os.environ.get("ALAAMEE_EEITER", "50000")), run=r, directed=M["directed"])
            per.append(time.time() - t1)
        secs = time.time() - t0
    finally: sys.stdout = old
    wr(dict(secs=f"{secs:.3f}", converged=1, iters="10x50000", names="\t".join(M["effects"]), version="ALAAMEE 23b80aa ee10 runs_secs=" + ",".join(f"{x:.2f}" for x in per)))
else:
    work = f"{B}/alaam_traces/{model}_sa_s{seed}"; os.makedirs(work, exist_ok=True); os.chdir(work)
    class Done(Exception): pass
    def stopgof(*a, **k): raise Done()
    estimateALAAMSA.gof = stopgof
    buf = io.StringIO(); old = sys.stdout
    class Tee:
        def write(self, s): buf.write(s)
        def flush(self): pass
    sys.stdout = Tee(); random.seed(seed); t0 = time.time()
    try:
        estimateALAAMSA.run_on_network_attr(dd + "/net.net", funcs, labels, kw["outcome_bin_filename"], binattr_filename=kw["binattr_filename"],
            contattr_filename=kw["contattr_filename"], directed=M["directed"])
    except Done: pass
    sys.stdout = old; secs = time.time() - t0; txt = buf.getvalue(); open(work + "/stdout.log", "w").write(txt)
    m = re.search(r"Total estimation time \( *(\d+) *runs\) was ([0-9.eE+-]+) s", txt); tab = []
    if "Estimate  Std.Error t-ratio" in txt:
        hdr = txt.index("Estimate  Std.Error t-ratio"); lines = txt[hdr:].splitlines()[1:1 + len(labels)]
        for ln, e in zip(lines, M["effects"]):
            f = ln.replace("*", " ").split(); tab.append((e, f[-3], f[-2], f[-1]))
    wr(dict(secs=f"{secs:.3f}", converged=int("Converged." in txt), iters=f"{m.group(1)} SA runs" if m else "", names="\t".join(r[0] for r in tab) if tab else "\t".join(M["effects"]),
            ests="\t".join(r[1] for r in tab), ses="\t".join(r[2] for r in tab), tratios="\t".join(r[3] for r in tab), version="ALAAMEE 23b80aa sa est_secs=" + (m.group(2) if m else "")))

"""One ALAAMEE process.  Usage: alaamee_fit.py MODEL METHOD(sa|ee) SEED RUN WORKDIR [EEITER]
sa: one stochastic-approximation estimation (ALAAMEE's loop of up to 20 SA runs until |t|<0.1), GoF skipped (after the result is printed).
ee: one EE run (RUN = run number, writes theta_values_net_RUN.txt / dzA_values_net_RUN.txt into WORKDIR); EEITER default 50000.
Writes WORKDIR/fit_<method>_<RUN>.out (key<TAB>values) and prints ALAAMEE's own output to stdout."""
import sys, os, time, random, io, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, "/home/USER/nwtest/more/alaam/ALAAMEE/python")
from functools import partial
from common import *
model, method, seed, run, work = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
eeiter = int(sys.argv[6]) if len(sys.argv) > 6 else 50000
M = MODELS[model]; dd = f"{D}/{M['data']}"
import changeStatisticsALAAM as U
if M["directed"]:
    import changeStatisticsALAAMdirected as Dd
def func(e):
    if e == "density": return U.changeDensity
    if e == "activity": return U.changeActivity
    if e == "contagion": return (Dd if M["directed"] else U).changeContagion
    if e == "triangle1": return U.changeTriangleT1
    if e == "sender": return Dd.changeSender
    if e == "receiver": return Dd.changeReceiver
    if e.startswith("ego("):
        v = e[4:-1]
        return partial(U.changeoOb, v) if v in M["bin"] else partial(U.changeoOc, v)
    raise ValueError(e)
funcs = [func(e) for e in M["effects"]]
from changeStatisticsALAAM import param_func_to_label
labels = [param_func_to_label(f) for f in funcs]
work = os.path.abspath(work)
os.makedirs(work, exist_ok=True); os.chdir(work)
random.seed(seed)
kw = dict(outcome_bin_filename=dd + "/outcome.txt", binattr_filename=(dd + "/binattr.txt") if M["bin"] else None,
          contattr_filename=(dd + "/contattr.txt") if M["cont"] else None, directed=M["directed"])
out = f"{work}/fit_{method}_{run}.out"
t0 = time.time()
if method == "ee":
    import estimateALAAMEE
    estimateALAAMEE.run_on_network_attr(dd + "/net.net", funcs, labels, kw["outcome_bin_filename"], binattr_filename=kw["binattr_filename"],
        contattr_filename=kw["contattr_filename"], EEiterations=eeiter, run=run, directed=M["directed"])
    secs = time.time() - t0
    open(out, "w").write(f"secs\t{secs:.3f}\nseed\t{seed}\neeiter\t{eeiter}\n")
else:
    import estimateALAAMSA
    class Done(Exception): pass
    def stopgof(*a, **k): raise Done()
    estimateALAAMSA.gof = stopgof
    buf = io.StringIO(); old = sys.stdout
    class Tee:
        def write(self, s): old.write(s); buf.write(s)
        def flush(self): old.flush()
    sys.stdout = Tee()
    try:
        estimateALAAMSA.run_on_network_attr(dd + "/net.net", funcs, labels, kw["outcome_bin_filename"], binattr_filename=kw["binattr_filename"],
            contattr_filename=kw["contattr_filename"], directed=M["directed"])
    except Done: pass
    sys.stdout = old
    secs = time.time() - t0
    txt = buf.getvalue()
    m = re.search(r"Total estimation time \( *(\d+) *runs\) was ([0-9.eE+-]+) s", txt)
    tab = []
    if "Estimate  Std.Error t-ratio" in txt:
        hdr = txt.index("Estimate  Std.Error t-ratio"); lines = txt[hdr:].splitlines()[1:1 + len(labels)]
        for ln, e in zip(lines, M["effects"]):
            f = ln.replace("*", " ").split(); tab.append((e, f[-3], f[-2], f[-1]))
    conv = "Converged." in txt
    open(out, "w").write(f"secs\t{secs:.3f}\nest_secs\t{m.group(2) if m else ''}\nsa_runs\t{m.group(1) if m else ''}\nseed\t{seed}\nconverged\t{int(conv)}\nnames\t" + "\t".join(r[0] for r in tab) +
        "\nests\t" + "\t".join(r[1] for r in tab) + "\nses\t" + "\t".join(r[2] for r in tab) + "\ntratios\t" + "\t".join(r[3] for r in tab) + "\n")

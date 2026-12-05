# One score criterion for both programs on all DyNAM cells: the gradient and Hessian of nwdynam's likelihood code, evaluated at the
# nwdynam solution and at the goldfish (compiled engine, first fit) estimates stored in timings/paper/dynam.csv. A scratch copy of
# unw_dynam.do is given a wrapper around its optimiser; the installed package is not changed. Reported per cell and solution: log
# likelihood, largest absolute score, length of the Newton step in standard error units sqrt(g'(-H)^-1 g), and the largest absolute
# coefficient difference from the nwdynam solution. Untimed.
# usage: python3 dynam_score.py NWDYNAM_CHECKOUT SETUP.do OUT.csv   (SETUP.do puts nwcommands and nwdynam on the ado-path; env STATA)
import csv, os, re, subprocess, sys, tempfile
B = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
pkg, setup, out = sys.argv[1:4]; STATA = os.environ.get("STATA", "stata-mp")
w = tempfile.mkdtemp()
src = open(f"{pkg}/unw_dynam.do").read()
head = "void dynam_nat_optimize(pointer(class DynamNat scalar) scalar pN, real scalar mode, real rowvector theta0data,\n\t\treal rowvector theta_hat, real matrix V, real scalar ll) {\n"
assert src.count(head) == 1
i = src.index(head); j = src.index("\n}\n", i) + 3
wrapper = head + """	dynam_nat_optimize0(pN, mode, theta0data, theta_hat, V, ll)
	if (st_global("SCORECHECK") != "") dynam_scorecheck(pN, theta_hat)
}
void dynam_scorecheck(pointer(class DynamNat scalar) scalar pN, real rowvector th) {
	real rowvector g, t
	real matrix H
	real scalar y, k
	for (k = 1; k <= 2; k++) {
		if (k == 1) t = th
		else t = strtoreal(tokens(st_global("GFEST")))
		if (cols(t) != cols(th)) {
			printf("SC badlength\\n")
			return
		}
		dynam_nat_eval(2, t, pN, y, g, H)
		printf("SC %s %s ll %21.12f maxg %12.5e decse %12.5e maxdiff %12.5e\\n", st_global("SCORECHECK"), k == 1 ? "nwdynam" : "goldfish", y, max(abs(g)), sqrt(max((0, g * invsym(-H) * g'))), max(abs(t - th)))
	}
}
"""
open(f"{w}/unw_patched.do", "w").write(src[:i] + src[i:j].replace("void dynam_nat_optimize(", "void dynam_nat_optimize0(", 1) + "\n" + wrapper + src[j:])
opt = {"C1": "", "C2": "inertia recip indeg same(group)", "C3": "inertia trans", "R1i": "submodel(rate) intercept", "R2i": "submodel(rate) intercept indeg outdeg ego(x)"}
cells = {}
for r in csv.DictReader(open(f"{B}/timings/paper/dynam.csv")):
    if r["impl"] in ("gf_default_c", "nwdynam") and r["status"] == "ok": cells.setdefault(r["cell"], {}).setdefault(r["impl"], r)
do = [f'do "{os.path.abspath(setup)}"', "set more off", "set linesize 240", f'qui do "{w}/unw_patched.do"',
      """capture program drop _dyn_load
program define _dyn_load
	args id bdir
	nwclear
	qui import delimited "`bdir'/data/dynam/`id'_events.csv", clear varnames(1)
	qui nwset sender receiver, eventtime(eventtime) name(evnet)
	qui import delimited "`bdir'/data/dynam/`id'_actors.csv", clear varnames(1)
	tempfile av
	qui save `av'
	qui nwload evnet, xvars
	qui merge 1:1 _n using `av', nogenerate
end"""]
for c, d in cells.items():
    st_, size = c.split("_", 1); g = d["gf_default_c"]
    do += ['global SCORECHECK ""', f'_dyn_load {size} "{B}"', f'global SCORECHECK "{c}"', 'global GFEST "' + g["ests"].replace("\t", " ") + '"',
           f"capture noisily nwdynam evnet, {opt[st_]}"]
open(f"{w}/score.do", "w").write("\n".join(do) + "\n")
subprocess.run([STATA, "-b", "do", "score.do"], cwd=w, capture_output=True)
res = {}
for l in open(f"{w}/score.log"):
    m = re.match(r"SC (\S+) (nwdynam|goldfish) ll\s+(\S+) maxg\s+(\S+) decse\s+(\S+) maxdiff\s+(\S+)", l)
    if m: res[m[1], m[2]] = [float(m[i]) for i in (3, 4, 5, 6)]
assert len(res) == 2 * len(cells), (len(res), len(cells), f"see {w}/score.log")
with open(out, "w", newline="") as fh:
    c_ = csv.writer(fh); c_.writerow("cell program loglik max_abs_score newton_step_se max_abs_diff_from_nwdynam_solution goldfish_converged goldfish_reported_loglik nwdynam_benchmark_loglik".split())
    for (c, p), v in res.items():
        c_.writerow([c, p, "%.12f" % v[0], "%.3e" % v[1], "%.3e" % v[2], "%.3e" % v[3], cells[c]["gf_default_c"]["converged"], cells[c]["gf_default_c"]["ll"], cells[c]["nwdynam"]["ll"]])
for p in ("nwdynam", "goldfish"):
    d = {c: v for (c, q), v in res.items() if q == p}; worst = max(d, key=lambda c: d[c][2])
    print(p, len(d), "cells; max |score| %.2e; max Newton step (SE units) %.2e in %s; max |coef - nwdynam| %.2e" % (max(v[1] for v in d.values()), d[worst][2], worst, max(v[3] for v in d.values())))
print("max |ll(nwdynam solution) - ll(goldfish estimates)| %.2e" % max(abs(res[c, "nwdynam"][0] - res[c, "goldfish"][0]) for c in cells))
print("max |goldfish reported ll - ll of the same estimates in nwdynam code| %.2e" % max(abs(res[c, "goldfish"][0] - float(cells[c]["gf_default_c"]["ll"])) for c in cells))
print("max |nwdynam ll here - benchmark| %.2e" % max(abs(res[c, "nwdynam"][0] - float(cells[c]["nwdynam"]["ll"])) for c in cells))

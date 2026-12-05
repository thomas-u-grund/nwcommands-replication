# Table and PASS/FAIL of scripts/checks/quickcheck.sh.  usage: python3 -I quickcheck_report.py OUTDIR
import sys, os
D = sys.argv[1]
def rd(p):
    d = {}
    if not os.path.exists(p): return d
    for ln in open(p):
        k, *v = ln.rstrip("\n").split("\t")
        d[k] = [x.strip() for x in v if x.strip() != ""]
    return d
def fl(x):
    try: return float(x)
    except Exception: return float("nan")
# family: (label, programs, tolerance description, max SE-unit difference allowed or None)
FAM = [("ergm", "ERGM Lazega", "ergm / nwergm", 0.5), ("saom", "SAOM Glasgow w1-2", "RSiena / nwsaom", 0.5),
       ("dynam", "DyNAM 200 ev.", "goldfish / nwdynam", 0.01), ("lsm", "LSM 50 actors", "latentnet / nwlsm", None), ("sbm", "SBM 50 actors", "sbm / nwsbm", None),
       ("remverse", "REM 200 ev.", "remverse / nwrem", 0.1), ("rem", "REM 200 ev.", "relevent / nwrem", 0.1)]
ok_all = True; lines = []
hdr = f"{'family':18s} {'programs':20s} {'coef':14s} {'estimate A':>12s} {'estimate B':>12s} {'diff (SE)':>10s} {'secs A':>7s} {'secs B':>7s}  tolerance  result"
lines.append(hdr); lines.append("-" * len(hdr))
for key, label, progs, tol in FAM:
    A = rd(f"{D}/{key}.r"); B = rd(f"{D}/{key}.stata"); res = "FAIL"; detail = []
    if not A or not B or "ests" not in A or "ests" not in B:
        lines.append(f"{label:18s} {progs:20s} {'(fit missing)':14s} {'':>12s} {'':>12s} {'':>10s} {'':>7s} {'':>7s}  {'':9s}  FAIL"); ok_all = False; continue
    ea, eb = [fl(x) for x in A["ests"]], [fl(x) for x in B["ests"]]
    sa = [fl(x) for x in A.get("ses", [])]; na = A.get("names", []); nb = B.get("names", [])
    ta, tb = A["secs"][0], B["secs"][0]
    if key in ("ergm", "saom", "dynam", "rem", "remverse"):
        # pair the coefficients by name when both programs report the same names (the order differs for SAOM), else by position
        if sorted(x.lower() for x in na) == sorted(x.lower() for x in nb):
            ix = [[x.lower() for x in nb].index(x.lower()) for x in na]; eb = [eb[i] for i in ix]; nb = [nb[i] for i in ix]
        # remverse: in standard errors of nwrem, as in the paper (the standard errors of remverse differ in some cells)
        if key == "remverse": sa = [fl(x) for x in B.get("ses", [])]; sa = [sa[i] for i in ix] if len(sa) == len(ea) else []
        n = min(len(ea), len(eb)); worst = 0.0; first = True
        for i in range(n):
            se = sa[i] if i < len(sa) else float("nan")
            d = abs(ea[i] - eb[i]) / se if se == se and se > 0 else float("nan")
            if d == d: worst = max(worst, d)
            lines.append(f"{label if first else '':18s} {progs if first else '':20s} {(na[i] if i < len(na) else str(i+1))[:14]:14s} {ea[i]:12.4f} {eb[i]:12.4f} {d:10.3f} {ta if first else '':>7s} {tb if first else '':>7s}")
            first = False
        res = "PASS" if (n > 0 and len(ea) == len(eb) and worst <= tol) else "FAIL"
        lines[-1] += f"  max {worst:.3f} <= {tol}  {res}"
    elif key == "lsm":
        # latentnet: posterior mean of the intercept; nwlsm: intercept; no SE in the benchmark files: tolerance 1.0 on the log-odds scale
        d = abs(ea[0] - eb[0]); res = "PASS" if d <= 1.0 else "FAIL"
        lines.append(f"{label:18s} {progs:20s} {'intercept':14s} {ea[0]:12.4f} {eb[0]:12.4f} {'n/a':>10s} {ta:>7s} {tb:>7s}  |diff| {d:.2f} <= 1  {res}")
    elif key == "sbm":
        qa, qb = int(ea[0]), int(eb[0]); ia, ib = ea[1], eb[1]
        res = "PASS" if qa == qb and abs(ia - ib) <= 1.0 else "FAIL"
        lines.append(f"{label:18s} {progs:20s} {'blocks Q':14s} {qa:12d} {qb:12d} {'n/a':>10s} {ta:>7s} {tb:>7s}  Q equal  {res}")
        lines.append(f"{'':18s} {'':20s} {'ICL':14s} {ia:12.3f} {ib:12.3f} {'n/a':>10s} {'':>7s} {'':>7s}  |diff| {abs(ia-ib):.3f} <= 1")
    if res != "PASS": ok_all = False
print("\n".join(lines))
vers = []
for key, label, progs, tol in FAM:
    for ext in ("r", "stata"):
        v = rd(f"{D}/{key}.{ext}").get("version")
        if v: vers.append(f"{key}.{ext}: {' '.join(v)}")
print("\nversions: " + "; ".join(vers))
print("This is a setup check, not the benchmark: one repeat, one seed, loose tolerances (Monte Carlo and optimiser noise); the times are those of the fit call alone (after a warm-up fit), one repeat.")
print("QUICKCHECK " + ("PASS" if ok_all else "FAIL"))
sys.exit(0 if ok_all else 1)

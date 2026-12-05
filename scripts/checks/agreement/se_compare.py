# Standard errors of nwergm against ergm and of nwsaom against RSiena, from the raw benchmark files: for each parameter the ratio of the
# median standard error over the converged fits of each program (nwcommands / R). Parameters are matched by name (SAOM: with the
# mapping of scripts/benchmark/summarize.py).  usage: python3 -I scripts/checks/agreement/se_compare.py
import ast, csv, math, os, statistics as st
from collections import defaultdict
B = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
# only the name mapping of summarize.py, without running its file-level actions
tree = ast.parse(open(f"{B}/scripts/benchmark/summarize.py").read()); want = {"fl", "vec", "NAMES", "canon_nw", "EFF", "DEPS", "rate_map", "params", "agreement"}; body = []
for n in tree.body:
    names = [getattr(n, "name", None)] + [getattr(t, "id", None) for t in getattr(n, "targets", [])]
    if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Subscript): names = [n.targets[0].value.id]
    if isinstance(n, ast.Expr) and ast.unparse(n).startswith("EFF"): names = ["EFF"]
    if any(x in want for x in names): body.append(n)
ns = {"st": st, "math": math, "csv": csv}
exec(compile(ast.Module(body=body, type_ignores=[]), "summarize", "exec"), ns)
def load(files):
    g = defaultdict(lambda: defaultdict(list))
    for f in files:
        for r in csv.DictReader(open(f"{B}/timings/paper/{f}.csv")):
            if r["status"] == "ok" and r["converged"] == "1": g[r["cell"]][r["impl"]].append(r)
    return g
rows = []
for m, d in load(["ergm"]).items():
    if m.endswith("_noll"): continue
    A, C = d["ergm"], d["nwergm"]; n = len(A[0]["names"].split("\t"))
    for i in range(n):   # same term order in both programs
        a = st.median([float(r["ses"].split("\t")[i]) for r in A]); c = st.median([float(r["ses"].split("\t")[i]) for r in C])
        rows.append(("ERGM", m, A[0]["names"].split("\t")[i], C[0]["names"].split("\t")[i], a, c, len(A), len(C)))
for m, d in load(["saom_main", "saom_extra"]).items():
    a_, b_ = d.get("RSiena", []), d.get("nwsaom", [])
    if not a_ or not b_: print("no converged fit in one program:", m); continue
    A = [ns["params"](r) for r in a_]; C = [ns["params"](r) for r in b_]
    if m.startswith("X"): pairs = list({**ns["EFF"][m], **ns["rate_map"](m)}.items())
    else:
        nn = {ns["canon_nw"](k): k for k in C[0]}; pairs = [(k, nn[k]) for k in A[0] if k in nn]
    for x, y in pairs:
        if x in A[0] and y in C[0]:
            rows.append(("SAOM", m, x, y, st.median([p[x][1] for p in A]), st.median([p[y][1] for p in C]), len(A), len(C)))
with open(f"{B}/results/se_compare.csv", "w", newline="") as fh:
    w = csv.writer(fh); w.writerow("family model parameter_R parameter_nw se_R se_nw ratio fits_R fits_nw".split())
    for r in rows: w.writerow(list(r[:4]) + ["%.6g" % r[4], "%.6g" % r[5], "%.4f" % (r[5] / r[4]), r[6], r[7]])
for fam in ("ERGM", "SAOM"):
    q = sorted(r[5] / r[4] for r in rows if r[0] == fam)
    print(fam, "models", len({r[1] for r in rows if r[0] == fam}), "parameters", len(q), "median ratio %.3f range %.2f-%.2f" % (st.median(q), q[0], q[-1]),
          " ".join("within %d%%: %d" % (t, sum(abs(x - 1) <= t / 100 for x in q)) for t in (5, 10, 20)))

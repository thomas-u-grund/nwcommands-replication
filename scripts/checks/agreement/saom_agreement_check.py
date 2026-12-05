# Recomputes the "max diff (SE)" column of the SAOM table from the raw fits with scripts/benchmark/summarize.py's functions and
# compares it with the saved summary results/saom_agreement/.  usage: python3 -I scripts/checks/agreement/saom_agreement_check.py
import ast, csv, math, os, statistics as st
from collections import defaultdict
B = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
tree = ast.parse(open(f"{B}/scripts/benchmark/summarize.py").read()); want = {"fl", "vec", "NAMES", "canon_nw", "EFF", "DEPS", "rate_map", "params", "agreement"}; body = []
for n in tree.body:
    names = [getattr(n, "name", None)] + [getattr(t, "id", None) for t in getattr(n, "targets", [])]
    if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Subscript): names = [n.targets[0].value.id]
    if isinstance(n, ast.Expr) and ast.unparse(n).startswith("EFF"): names = ["EFF"]
    if any(x in want for x in names): body.append(n)
ns = {"st": st, "math": math, "csv": csv}
exec(compile(ast.Module(body=body, type_ignores=[]), "summarize", "exec"), ns)
saved = {r["model"]: r["max_diff_se"] for f in ("saom_main", "saom_extra") for r in csv.DictReader(open(f"{B}/results/saom_agreement/{f}.csv"))}
g = defaultdict(lambda: defaultdict(list))
for f in ("saom_main", "saom_extra"):
    for r in csv.DictReader(open(f"{B}/timings/paper/{f}.csv")): g[r["cell"]][r["impl"]].append(r)
bad = []; n = 0
for m, d in g.items():
    if m not in saved or not d.get("RSiena") or not d.get("nwsaom"): continue
    w, _ = ns["agreement"](m, d["RSiena"], d["nwsaom"]); n += 1
    if "%.2f" % w != "%.2f" % float(saved[m]): bad.append((m, "%.3f" % w, saved[m]))
print("models compared:", n, "| differences from the saved summary:", bad or "none")

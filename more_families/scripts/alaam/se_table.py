import csv, json, os, statistics as st, collections, sys
H = os.path.expanduser("~/nwtest/more"); sys.path.insert(0, H + "/scripts/alaam")
from common import MODELS
fish = json.load(open(H + "/results/alaamee_fisher_se.json"))
rows = collections.defaultdict(list)
for r in csv.DictReader(open(H + "/results/alaam_fits.csv")):
    if r["estimates"].split()[0] != "nan": rows[(r["model"], r["program"])].append([float(x) for x in r["std_errors"].split()])
def mean(L): return [st.mean(c) for c in zip(*L)]
out = ["| model | nwalaam-SA SE / ALAAMEE-SA SE (range over coefficients) | nwalaam-EE10 SE / ALAAMEE Fisher SE (range) | ALAAMEE R-script EE10 SE / ALAAMEE Fisher SE (range) |", "|---|---|---|---|"]
for m in ["K1", "L1", "G1", "S50", "S100", "S200", "S500"]:
    F = mean([fish[f"{m}_{s}"]["se"] for s in range(1, 6)])
    def rng(a, b):
        if not a or not b: return "n/a"
        r = [x / y for x, y in zip(mean(a), b)]; return f"{min(r):.2f} to {max(r):.2f}"
    out.append(f"| {m} | {rng(rows[(m,'nwalaam-SA')], mean(rows[(m,'ALAAMEE-SA')]) if rows[(m,'ALAAMEE-SA')] else None)} | {rng(rows[(m,'nwalaam-EE10')], F)} | {rng(rows[(m,'ALAAMEE-EE10')], F)} |")
open(H + "/results/alaam_se_table.md", "w").write("\n".join(out) + "\n"); print("\n".join(out))

"""Shared definitions for the nwalaam vs ALAAMEE comparison."""
import os, csv
H = os.environ.get("BENCH", os.path.expanduser("~/nwtest/one"))
D = H + "/data_alaam"
ALAAMEE_PY = H + "/scr/ALAAMEE/python"
# model -> data dir, directed, outcome column, effects (nwalaam spelling), binary covariates, continuous covariates (ALAAMEE files)
MODELS = {
  "K1":   dict(data="karate", directed=False, y="faction", effects=["density", "activity", "contagion"], nwnet="karate", bin=[], cont=[]),
  "K2":   dict(data="karate", directed=False, y="faction", effects=["density", "activity", "contagion", "triangle1", "ego(senior)"], nwnet="karate", bin=["senior"], cont=[]),
  "L1":   dict(data="lazega", directed=True, y="corporate", effects=["density", "contagion", "sender", "receiver", "ego(age_c)"], nwnet="lazega_fr", bin=[], cont=["age_c"]),
  "G1":   dict(data="glasgow", directed=True, y="smoker1", effects=["density", "contagion", "sender", "receiver", "ego(alc_c)"], nwnet="glasgow1", bin=[], cont=["alc_c"]),
}
MODELS["K3"] = dict(MODELS["K2"], effects=["density", "activity", "contagion", "ego(senior)"])
MODELS["K4"] = dict(MODELS["K2"], effects=["density", "activity", "contagion", "triangle1"], bin=[])
for n in (50, 100, 200, 500):
    MODELS[f"S{n}"] = dict(data=f"sim{n}", directed=False, y="y", effects=["density", "activity", "contagion", "triangle1", "ego(x)"], nwnet="simnet", bin=["x"], cont=[])
def read_nodes(data):
    r = list(csv.DictReader(open(f"{D}/{data}/nodes.csv"))); return r
def write_alaamee_files(data, directed, ycol, bincols, contcols):
    """edges.csv + nodes.csv -> Pajek net, outcome.txt, binattr.txt, contattr.txt in the same folder (ALAAMEE formats)."""
    nodes = read_nodes(data); n = len(nodes)
    edges = [(int(r["from"]), int(r["to"])) for r in csv.DictReader(open(f"{D}/{data}/edges.csv"))]
    with open(f"{D}/{data}/net.net", "w") as f:
        f.write(f"*Vertices {n}\n")
        if directed:
            f.write("*Arcs\n")
        else:
            for i in range(1, n + 1): f.write(f'{i} "{i}"\n')
            f.write("*Edges\n")
        for a, b in edges: f.write(f"{a} {b}\n")
    open(f"{D}/{data}/outcome.txt", "w").write(ycol + "\n" + "\n".join(r[ycol] for r in nodes) + "\n")
    if bincols: open(f"{D}/{data}/binattr.txt", "w").write("\t".join(bincols) + "\n" + "\n".join("\t".join(r[c] for c in bincols) for r in nodes) + "\n")
    if contcols: open(f"{D}/{data}/contattr.txt", "w").write("\t".join(contcols) + "\n" + "\n".join("\t".join(r[c] for c in contcols) for r in nodes) + "\n")

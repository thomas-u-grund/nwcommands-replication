"""Simulated networks (Watts-Strogatz ring, k=6, rewiring 0.1; no isolated nodes) with a binary covariate x ~ Bernoulli(.5) and an outcome y
simulated from a known ALAAM with ALAAMEE's own sampler: theta = (density, activity, contagion, triangle1, ego(x))."""
import os, sys, random, csv
import numpy as np
sys.path.insert(0, "/home/USER/nwtest/more/alaam/ALAAMEE/python"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from Graph import Graph
from changeStatisticsALAAM import *
from functools import partial
from simulateALAAM import simulateALAAM
THETA = np.array([-2.5, 0.10, 0.50, 0.05, 0.50])
def ws(n, k=6, p=0.1, rng=None):
    E = set()
    for i in range(n):
        for j in range(1, k // 2 + 1): E.add(tuple(sorted((i, (i + j) % n))))
    E = sorted(E); new = set(E)
    for (a, b) in E:
        if rng.random() < p:
            new.discard((a, b))
            while True:
                c = rng.randrange(n)
                e = tuple(sorted((a, c)))
                if c != a and e not in new: new.add(e); break
    return sorted(new)
for n in (50, 100, 200, 500):
    rng = random.Random(20261202 + n); np.random.seed(20261202 + n); random.seed(20261202 + n)
    d = f"{D}/sim{n}"; os.makedirs(d, exist_ok=True)
    E = ws(n, rng=rng); x = [1 if rng.random() < .5 else 0 for _ in range(n)]
    with open(d + "/edges.csv", "w") as f:
        f.write("from,to\n"); [f.write(f"{a+1},{b+1}\n") for a, b in E]
    # temporary files so that ALAAMEE's Graph reads the network and x
    with open(d + "/net.net", "w") as f:
        f.write(f"*Vertices {n}\n"); [f.write(f'{i} "{i}"\n') for i in range(1, n + 1)]; f.write("*Edges\n"); [f.write(f"{a+1} {b+1}\n") for a, b in E]
    open(d + "/binattr.txt", "w").write("x\n" + "\n".join(map(str, x)) + "\n")
    G = Graph(d + "/net.net", d + "/binattr.txt", None, None)
    funcs = [changeDensity, changeActivity, changeContagion, changeTriangleT1, partial(changeoOb, "x")]
    gen = simulateALAAM(G, funcs, THETA, numSamples=1, iterationInStep=10 * n, burnIn=50 * n)
    A, stats, acc, t = next(gen); A = [int(v) for v in A]
    deg = [0] * n
    for a, b in E: deg[a] += 1; deg[b] += 1
    print(n, "edges", len(E), "min degree", min(deg), "prevalence", sum(A) / n, "acceptance", acc, "stats", list(stats))
    with open(d + "/nodes.csv", "w") as f:
        f.write("id,y,x\n"); [f.write(f"{i+1},{A[i]},{x[i]}\n") for i in range(n)]
    write_alaamee_files(f"sim{n}", False, "y", ["x"], [])

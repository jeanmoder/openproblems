"""Smallest tree counterexamples (spectral reading): scan all trees of order n via networkx.nonisomorphic_trees."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import sys, warnings, json, time
import numpy as np, networkx as nx
warnings.filterwarnings('ignore')
nmin, nmax = int(sys.argv[1]), int(sys.argv[2])
res = {}
for n in range(nmin, nmax + 1):
    t0 = time.time()
    eye = np.eye(n)[None]; Jn = np.ones((n, n))[None] / n
    cnt = 0; v1 = 0; v2 = 0; ex = []
    buf = []
    def flush():
        global v1, v2
        A = np.array(buf, dtype=float); k = A.sum(axis=2); R = {}
        for alpha in (1, 0, -1):
            C = A * (k[:, :, None] / k[:, None, :]) ** alpha
            La = C.sum(axis=2)[:, :, None] * eye - C
            R[alpha] = n * (np.trace(np.linalg.inv(La + Jn), axis1=1, axis2=2) - 1.0)
        a = (R[0] - R[1]) / R[0] > 1e-9; b = (R[-1] - R[0]) / R[0] > 1e-9
        v1 += int(a.sum()); v2 += int(b.sum())
        for j in np.nonzero(a | b)[0]:
            if len(ex) < 50:
                G = nx.from_numpy_array(A[j])
                ex.append(dict(g6=nx.to_graph6_bytes(G, header=False).decode().strip(), R1=float(R[1][j]), R0=float(R[0][j]), Rm1=float(R[-1][j]), deg=sorted(int(x) for x in k[j])))
    for T in nx.nonisomorphic_trees(n):
        buf.append(nx.to_numpy_array(T, nodelist=range(n))); cnt += 1
        if len(buf) == 20000: flush(); buf = []
    if buf: flush(); buf = []
    res[n] = dict(trees=cnt, viol_first=v1, viol_second=v2, examples=ex[:5], seconds=round(time.time() - t0, 1))
    print(n, cnt, 'first-ineq violators', v1, 'second-ineq violators', v2, ex[:2], round(time.time() - t0, 1), flush=True)
json.dump(res, open(os.path.join(HERE, f'trees_{nmin}_{nmax}.json'), 'w'), indent=1)

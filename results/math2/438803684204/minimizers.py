"""For every (n,m): minimum adjacency spectral radius over connected graphs with n vertices and m edges,
separately over 'balanced' graphs (max degree - min degree <= 1, i.e. all degrees in {floor(2m/n), ceil(2m/n)})
and over the other ('unbalanced') connected graphs.   usage: minimizers.py n [start step]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import sys, json, time
import numpy as np
from g6util import *
n = int(sys.argv[1]); start = int(sys.argv[2]) if len(sys.argv) > 2 else 0; step = int(sys.argv[3]) if len(sys.argv) > 3 else 1
t0 = time.time()
M = n * (n - 1) // 2
INF = 1e9
best = {kind: np.full(M + 1, INF) for kind in ('bal', 'unbal')}
arg = {kind: [None] * (M + 1) for kind in ('bal', 'unbal')}
near = {kind: [[] for _ in range(M + 1)] for kind in ('bal', 'unbal')}   # graphs within 1e-7 of the running minimum
count = {kind: np.zeros(M + 1, dtype=np.int64) for kind in ('bal', 'unbal')}
nconn = 0
for lines, A8 in iter_blocks(n, block=50000, start=start, step=step):
    mask = connected_mask(A8); idx = np.flatnonzero(mask)
    if len(idx) == 0: continue
    A = A8[idx].astype(np.float64); nconn += len(idx)
    deg = A.sum(axis=2); m = (deg.sum(axis=1) / 2).astype(int)
    rho = np.linalg.eigvalsh(A)[:, -1]
    bal = (deg.max(axis=1) - deg.min(axis=1)) <= 1
    for kind, sel in (('bal', bal), ('unbal', ~bal)):
        ii = np.flatnonzero(sel)
        if len(ii) == 0: continue
        mm = m[ii]; rr = rho[ii]
        count[kind] += np.bincount(mm, minlength=M + 1)
        for e in np.unique(mm):
            jj = ii[mm == e]; r = rho[jj]
            rmin = r.min()
            if rmin < best[kind][e] - 1e-7:
                near[kind][e] = []
            if rmin < best[kind][e]:
                best[kind][e] = rmin; arg[kind][e] = lines[idx[jj[np.argmin(r)]]].decode()
            cur = best[kind][e]
            near[kind][e] = [(g, x) for (g, x) in near[kind][e] if x <= cur + 1e-7]
            for j in jj[r <= cur + 1e-7]:
                if len(near[kind][e]) < 3000:
                    near[kind][e].append((lines[idx[j]].decode(), float(rho[j])))
out = dict(n=n, connected=nconn, seconds=round(time.time() - t0, 1), per_m={})
for e in range(M + 1):
    if count['bal'][e] + count['unbal'][e] == 0: continue
    out['per_m'][e] = dict(n_bal=int(count['bal'][e]), n_unbal=int(count['unbal'][e]),
                           min_bal=None if best['bal'][e] >= INF else float(best['bal'][e]), arg_bal=arg['bal'][e],
                           min_unbal=None if best['unbal'][e] >= INF else float(best['unbal'][e]), arg_unbal=arg['unbal'][e],
                           near_bal=near['bal'][e], near_unbal=near['unbal'][e])
json.dump(out, open(os.path.join(HERE, f'min_n{n}_{start}.json'), 'w'))
print(n, 'connected', nconn, 'seconds', out['seconds'])

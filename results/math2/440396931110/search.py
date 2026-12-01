"""For every graph G on n=3..7 vertices find a cospectral pair (H1,H2) on N<=NMAX vertices with G induced in H1 and not in H2."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import sys, json, time, itertools
import numpy as np
from rs_common import *
NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 9
t0 = time.time()
tables = {}; cat = {}
for n in range(3, 8):
    lines, A, table = build_table(n)
    tables[n] = table; cat[n] = lines
    print('table', n, len(lines), round(time.time() - t0, 1), flush=True)
witness = {n: {} for n in range(3, 8)}          # n -> {class index: (N, g6 H1, g6 H2)}
classes_info = {}
for N in range(3, NMAX + 1):
    lines, A = load_all(N)
    T = power_traces(A)
    # group by exact trace vector
    order = np.lexsort(T.T[::-1])
    Ts = T[order]
    newgrp = np.ones(len(order), dtype=bool); newgrp[1:] = (Ts[1:] != Ts[:-1]).any(axis=1)
    gid = np.cumsum(newgrp) - 1
    sizes = np.bincount(gid)
    inbig = sizes[gid] >= 2
    hosts = order[inbig]; hg = gid[inbig]
    classes_info[N] = dict(graphs=len(lines), cospectral_classes_nontrivial=int((sizes >= 2).sum()), graphs_with_a_mate=int(inbig.sum()))
    print('N', N, classes_info[N], round(time.time() - t0, 1), flush=True)
    if len(hosts) == 0: continue
    Ah = A[hosts]
    starts = np.flatnonzero(np.r_[True, hg[1:] != hg[:-1]]); ends = np.r_[starts[1:], len(hg)]
    for n in range(3, min(N, 7) + 1):
        pres = induced_types(Ah, n, tables[n])
        uni = np.logical_or.reduceat(pres, starts, axis=0)
        inter = np.logical_and.reduceat(pres, starts, axis=0)
        sep = uni & ~inter
        newly = 0
        for c in np.flatnonzero(sep.any(axis=0)):
            if c in witness[n]: continue
            gi = int(np.flatnonzero(sep[:, c])[0])
            seg = slice(starts[gi], ends[gi])
            col = pres[seg, c]
            h1 = hosts[seg][np.flatnonzero(col)[0]]; h2 = hosts[seg][np.flatnonzero(~col)[0]]
            witness[n][int(c)] = (N, lines[h1], lines[h2]); newly += 1
        print('   n=%d: newly certified %d, total %d of %d' % (n, newly, len(witness[n]), len(cat[n])), round(time.time() - t0, 1), flush=True)
out = dict(NMAX=NMAX, classes_info=classes_info, summary={}, witnesses={}, uncertified={})
for n in range(3, 8):
    out['summary'][n] = dict(graphs=len(cat[n]), certified_not_RS=len(witness[n]), uncertified=len(cat[n]) - len(witness[n]))
    out['witnesses'][n] = {cat[n][c]: dict(N=w[0], H1=w[1], H2=w[2]) for c, w in sorted(witness[n].items())}
    out['uncertified'][n] = [cat[n][c] for c in range(len(cat[n])) if c not in witness[n]]
    print(n, out['summary'][n], out['uncertified'][n][:20])
json.dump(out, open(os.path.join(HERE, f'search_N{NMAX}.json'), 'w'))
print('done', round(time.time() - t0, 1))

"""Targets: all graphs G on 8 vertices. Hosts: cospectral classes on N = 8, 9 vertices (N=10 handled by search8_N10.py).
Uses a 2^28 lookup table (int16) from labelled 8-vertex graph codes to catalogue index."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import sys, json, time, itertools
import numpy as np
from rs_common import *
t0 = time.time()
n = 8
lines8, A8 = load_all(n)
pl = pair_list(n)
perms = np.array(list(itertools.permutations(range(n))), dtype=np.int64)
bmap = np.zeros((len(perms), len(pl)), dtype=np.int64)
for b, (i, j) in enumerate(pl):
    a = perms[:, i]; c = perms[:, j]
    lo = np.minimum(a, c); hi = np.maximum(a, c)
    bmap[:, b] = hi * (hi - 1) // 2 + lo
table = np.full(1 << len(pl), -1, dtype=np.int16)
base = codes_of(A8)
pw = (np.int64(1) << bmap)                      # (40320, 28)
for c, code in enumerate(base):
    bits = ((int(code) >> np.arange(len(pl))) & 1).astype(bool)
    imgs = pw[:, bits].sum(axis=1) if bits.any() else np.zeros(1, dtype=np.int64)
    table[imgs] = c
assert (table >= 0).all()
print('table built', round(time.time() - t0, 1), flush=True)

witness = {}
info = {}
for N in (8, 9):
    lines, A = load_all(N)
    T = power_traces(A)
    order = np.lexsort(T.T[::-1]); Ts = T[order]
    newgrp = np.ones(len(order), dtype=bool); newgrp[1:] = (Ts[1:] != Ts[:-1]).any(axis=1)
    gid = np.cumsum(newgrp) - 1; sizes = np.bincount(gid); inbig = sizes[gid] >= 2
    hosts = order[inbig]; hg = gid[inbig]
    Ah = A[hosts]
    starts = np.flatnonzero(np.r_[True, hg[1:] != hg[:-1]]); ends = np.r_[starts[1:], len(hg)]
    # chunk over classes to bound memory
    newly = 0
    ci = 0
    while ci < len(starts):
        cj = ci
        while cj < len(starts) and ends[cj] - starts[ci] <= 20000: cj += 1
        cj = max(cj, ci + 1)
        lo, hi = starts[ci], ends[cj - 1]
        pres = induced_types(Ah[lo:hi], n, table)
        st = starts[ci:cj] - lo
        uni = np.logical_or.reduceat(pres, st, axis=0); inter = np.logical_and.reduceat(pres, st, axis=0)
        sep = uni & ~inter
        for c in np.flatnonzero(sep.any(axis=0)):
            if c in witness: continue
            gi = int(np.flatnonzero(sep[:, c])[0])
            seg = slice(st[gi], (ends[ci + gi] - lo))
            col = pres[seg, c]
            hseg = hosts[lo:hi][seg]
            witness[int(c)] = (N, lines[hseg[np.flatnonzero(col)[0]]], lines[hseg[np.flatnonzero(~col)[0]]]); newly += 1
        ci = cj
    info[N] = dict(hosts=int(len(hosts)), classes=int(len(starts)), newly_certified=newly, total_certified=len(witness))
    print('N', N, info[N], round(time.time() - t0, 1), flush=True)
unc = [lines8[c] for c in range(len(lines8)) if c not in witness]
json.dump(dict(info=info, witnesses={lines8[c]: dict(N=w[0], H1=w[1], H2=w[2]) for c, w in sorted(witness.items())}, uncertified=unc), open(os.path.join(HERE, 'search8_N9.json'), 'w'))
print('8-vertex graphs:', len(lines8), 'certified:', len(witness), 'uncertified:', len(unc), unc[:30], round(time.time() - t0, 1))

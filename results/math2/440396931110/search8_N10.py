"""Targets: the 8-vertex graphs not yet certified with hosts on <=9 vertices. Hosts: cospectral classes on 10 vertices."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import sys, json, time, itertools
import numpy as np
from rs_common import *
t0 = time.time()
n = 8; N = 10
prev = json.load(open(os.path.join(HERE, 'search8_N9.json')))
targets = prev['uncertified']
lines8, A8 = load_all(n)
idx8 = {l: i for i, l in enumerate(lines8)}
tgt_idx = np.array([idx8[t] for t in targets])
# lookup table for 8-vertex labelled graphs (as in search8.py)
pl = pair_list(n)
perms = np.array(list(itertools.permutations(range(n))), dtype=np.int64)
bmap = np.zeros((len(perms), len(pl)), dtype=np.int64)
for b, (i, j) in enumerate(pl):
    a = perms[:, i]; c = perms[:, j]
    lo = np.minimum(a, c); hi = np.maximum(a, c)
    bmap[:, b] = hi * (hi - 1) // 2 + lo
table = np.full(1 << len(pl), -1, dtype=np.int16)
base = codes_of(A8); pw = (np.int64(1) << bmap)
for c, code in enumerate(base):
    bits = ((int(code) >> np.arange(len(pl))) & 1).astype(bool)
    imgs = pw[:, bits].sum(axis=1) if bits.any() else np.zeros(1, dtype=np.int64)
    table[imgs] = c
assert (table >= 0).all()
tmap = np.full(len(lines8), -1, dtype=np.int16); tmap[tgt_idx] = np.arange(len(targets))
print('table built', round(time.time() - t0, 1), flush=True)

# pass 1: hashes of trace vectors and codes for all 10-vertex graphs
rng = np.random.default_rng(12345)
mult = rng.integers(1, 2 ** 62, size=N - 1, dtype=np.int64) | 1
hs = []; cs = []
for lines, A in iter_blocks(N, block=100000):
    T = power_traces(A)
    with np.errstate(over='ignore'):
        h = (T * mult[None, :]).sum(axis=1)
    hs.append(h); cs.append(codes_of(A))
h = np.concatenate(hs); codes = np.concatenate(cs); del hs, cs
print('pass 1 done', len(h), round(time.time() - t0, 1), flush=True)
order = np.argsort(h, kind='stable'); hsorted = h[order]
dup = np.zeros(len(h), dtype=bool)
same = hsorted[1:] == hsorted[:-1]
dup[order[1:][same]] = True; dup[order[:-1][same]] = True
hosts = np.flatnonzero(dup)
print('graphs with a hash-mate:', len(hosts), round(time.time() - t0, 1), flush=True)
hc = codes[hosts]; del codes, h, order, hsorted
I, J = tri_index(N)
def decode(cc):
    bits = ((cc[:, None] >> np.arange(len(I))[None, :]) & 1).astype(np.uint8)
    A = np.zeros((len(cc), N, N), dtype=np.uint8); A[:, I, J] = bits; A[:, J, I] = bits
    return A
# exact traces for the candidate hosts, exact grouping
Ts = []
for s in range(0, len(hc), 200000):
    Ts.append(power_traces(decode(hc[s:s + 200000])))
T = np.concatenate(Ts); del Ts
order = np.lexsort(T.T[::-1]); Tsrt = T[order]
newgrp = np.ones(len(order), dtype=bool); newgrp[1:] = (Tsrt[1:] != Tsrt[:-1]).any(axis=1)
gid = np.cumsum(newgrp) - 1; sizes = np.bincount(gid); inbig = sizes[gid] >= 2
ho = order[inbig]; hg = gid[inbig]
hcodes = hc[ho]
starts = np.flatnonzero(np.r_[True, hg[1:] != hg[:-1]]); ends = np.r_[starts[1:], len(hg)]
print('exact: graphs on 10 vertices with a cospectral mate:', len(ho), 'classes:', len(starts), round(time.time() - t0, 1), flush=True)
witness = {}
ci = 0
subsets = list(itertools.combinations(range(N), n))
while ci < len(starts):
    cj = ci
    while cj < len(starts) and ends[cj] - starts[ci] <= 200000: cj += 1
    cj = max(cj, ci + 1)
    lo, hi = starts[ci], ends[cj - 1]
    A = decode(hcodes[lo:hi]); M = len(A)
    pres = np.zeros((M, len(targets)), dtype=bool); rows = np.arange(M)
    for S in subsets:
        code = np.zeros(M, dtype=np.int64)
        for b, (i, j) in enumerate(pl):
            code |= A[:, S[i], S[j]].astype(np.int64) << b
        t = tmap[table[code]]
        ok = t >= 0
        pres[rows[ok], t[ok]] = True
    st = starts[ci:cj] - lo
    uni = np.logical_or.reduceat(pres, st, axis=0); inter = np.logical_and.reduceat(pres, st, axis=0)
    sep = uni & ~inter
    for c in np.flatnonzero(sep.any(axis=0)):
        if int(c) in witness: continue
        gi = int(np.flatnonzero(sep[:, c])[0])
        seg = slice(st[gi], ends[ci + gi] - lo)
        col = pres[seg, c]
        cseg = hcodes[lo:hi][seg]
        witness[int(c)] = (int(cseg[np.flatnonzero(col)[0]]), int(cseg[np.flatnonzero(~col)[0]]))
    print('  classes', ci, '-', cj, 'of', len(starts), 'certified so far', len(witness), 'of', len(targets), round(time.time() - t0, 1), flush=True)
    ci = cj
import networkx as nx
def code_to_g6(c):
    G = nx.Graph(); G.add_nodes_from(range(N))
    for b, (i, j) in enumerate(zip(I, J)):
        if (c >> b) & 1: G.add_edge(int(i), int(j))
    return nx.to_graph6_bytes(G, header=False).decode().strip()
out = dict(hosts_with_mate_N10=int(len(ho)), classes_N10=int(len(starts)),
           witnesses={targets[c]: dict(N=10, H1=code_to_g6(w[0]), H2=code_to_g6(w[1])) for c, w in sorted(witness.items())},
           uncertified=[targets[c] for c in range(len(targets)) if c not in witness])
json.dump(out, open(os.path.join(HERE, 'search8_N10.json'), 'w'))
print('targets', len(targets), 'certified with N=10:', len(witness), 'still uncertified:', out['uncertified'], round(time.time() - t0, 1))

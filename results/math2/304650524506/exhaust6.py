"""All digraphs on 6 vertices, up to isomorphism (with repetitions): every 6-vertex digraph D has D - v isomorphic
to one of the canonical 5-vertex digraphs; so (canonical 5-vertex digraph) + (new vertex with any of the 2^10
in/out arc patterns) covers every isomorphism class. Checks H <= H(DC_6) and exact coefficient domination."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import sys, json, itertools, time
import numpy as np
from math import comb, factorial
from vn import *

n5 = 5
pairs = [(i, j) for i in range(n5) for j in range(n5) if i != j]
pidx = {p: b for b, p in enumerate(pairs)}
m = len(pairs)
perms = list(itertools.permutations(range(n5)))
# bit map: for perm pi, bit b=(i,j) goes to bit (pi[i],pi[j])
bmap = np.array([[pidx[(pi[i], pi[j])] for (i, j) in pairs] for pi in perms], dtype=np.int64)  # (120,20)
marked = np.zeros(1 << m, dtype=bool)
reps = []
pos = 0
t0 = time.time()
while True:
    rest = np.flatnonzero(~marked[pos:])
    if len(rest) == 0: break
    c = pos + int(rest[0])
    reps.append(c)
    bits = (c >> np.arange(m)) & 1
    imgs = (bits[None, :] << bmap).sum(axis=1)
    marked[imgs] = True
    pos = c + 1
print('canonical 5-vertex digraphs (incl. empty):', len(reps), 'time', round(time.time() - t0, 1), flush=True)
assert len(reps) == 9608   # OEIS A000273(5)

reps = np.array(reps, dtype=np.int64)
n = 6
Hc = float(H_eig(dicycle(n)[None])[0])
I5 = np.array([p[0] for p in pairs]); J5 = np.array([p[1] for p in pairs])
ext = np.arange(1 << 10, dtype=np.int64)
outb = (ext[:, None] >> np.arange(5)[None, :]) & 1          # arcs 5 -> i
inb = (ext[:, None] >> (5 + np.arange(5))[None, :]) & 1      # arcs i -> 5
stats = dict(n=6, digraphs_tested=0, violations=0, maximisers_found=0, second_best_H=-1.0, dom_viol=0, eq_all=0)
maxH = -1
for start in range(0, len(reps), 400):
    rc = reps[start:start + 400]
    bits = (rc[:, None] >> np.arange(m)[None, :]) & 1
    A5 = np.zeros((len(rc), 5, 5), dtype=np.int64); A5[:, I5, J5] = bits
    A = np.zeros((len(rc), 1024, 6, 6), dtype=np.int64)
    A[:, :, :5, :5] = A5[:, None]
    A[:, :, 5, :5] = outb[None]
    A[:, :, :5, 5] = inb[None]
    A = A.reshape(-1, 6, 6)
    g = A.sum(axis=(1, 2))
    A = A[g > 0]; g = g[g > 0]
    stats['digraphs_tested'] += len(A)
    H = H_eig(A)
    stats['violations'] += int((H > Hc + 1e-9).sum())
    ismax = np.abs(H - Hc) <= 1e-9
    stats['maximisers_found'] += int(ismax.sum())
    if (~ismax).any(): stats['second_best_H'] = max(stats['second_best_H'], float(H[~ismax].max()))
    maxH = max(maxH, float(H.max()))
    f = forest_coeffs(A)
    assert (f[:, 0] == 0).all() and (f >= 0).all()
    alleq = np.ones(len(A), dtype=bool)
    for k in range(1, n + 1):
        lhs = f[:, k] * n ** (n - k); rhs = comb(n, k) * g ** (n - k)
        stats['dom_viol'] += int((lhs > rhs).sum()); alleq &= (lhs == rhs)
    stats['eq_all'] += int(alleq.sum())
    assert (alleq == ismax).all()
    # maximisers must be directed 6-cycles: all out-degrees 1, 6 arcs, strongly connected single cycle
    for a in A[ismax]:
        assert a.sum() == 6 and (a.sum(axis=1) == 1).all() and (a.sum(axis=0) == 1).all()
        v = 0; seen = set()
        while v not in seen:
            seen.add(v); v = int(np.argmax(a[v]))
        assert len(seen) == 6
stats.update(H_DC6_bits=Hc, two_pow_H_DC6=2 ** Hc, max_H=maxH, gap_bits=Hc - stats['second_best_H'], seconds=round(time.time() - t0, 1))
print(stats)
json.dump(stats, open(os.path.join(HERE, 'exhaust6.json'), 'w'), indent=1)

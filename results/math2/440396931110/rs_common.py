"""Common tools for the RS (recognizable-by-spectrum) search."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import sys, itertools
import numpy as np
from g6util import *

def load_all(n):
    lines = []; As = []
    for ls, A in iter_blocks(n, block=100000):
        lines += [l.decode() for l in ls]; As.append(A)
    return lines, np.concatenate(As)

def pair_list(n):
    return [(i, j) for j in range(1, n) for i in range(j)]

def codes_of(A):
    """A: (N,n,n) 0/1 -> integer code of the upper triangle (pair order = graph6 order)."""
    n = A.shape[1]
    code = np.zeros(A.shape[0], dtype=np.int64)
    for b, (i, j) in enumerate(pair_list(n)):
        code |= A[:, i, j].astype(np.int64) << b
    return code

def build_table(n):
    """table[code] = index of the isomorphism class (position in the catalogue graph{n}.g6) for every labelled graph on n vertices (n<=7)."""
    lines, A = load_all(n)
    pl = pair_list(n); pidx = {p: b for b, p in enumerate(pl)}
    perms = np.array(list(itertools.permutations(range(n))), dtype=np.int64)       # (n!, n)
    # bit b=(i,j) is sent to bit of (min,max) of (pi[i],pi[j])
    bmap = np.zeros((len(perms), len(pl)), dtype=np.int64)
    for b, (i, j) in enumerate(pl):
        a = perms[:, i]; c = perms[:, j]
        lo = np.minimum(a, c); hi = np.maximum(a, c)
        bmap[:, b] = hi * (hi - 1) // 2 + lo          # index of pair (lo,hi) in graph6 order
    table = np.full(1 << len(pl), -1, dtype=np.int32)
    base = codes_of(A)
    for c, code in enumerate(base):
        bits = (int(code) >> np.arange(len(pl))) & 1
        imgs = (bits[None, :] << bmap).sum(axis=1)
        table[imgs] = c
    assert (table >= 0).all()
    return lines, A, table

def power_traces(A):
    """exact traces tr(A^k), k=2..N as int64 (float64 matmul is exact here: all entries < 2^53)."""
    N = A.shape[1]
    Af = A.astype(np.float64); P = Af.copy(); out = []
    for k in range(2, N + 1):
        P = np.matmul(P, Af)
        out.append(np.trace(P, axis1=1, axis2=2))
    T = np.stack(out, axis=1)
    assert T.max() < 2 ** 52
    return np.rint(T).astype(np.int64)

def induced_types(A, n, table):
    """A: (M,N,N) hosts. Returns bool array (M, n_classes): which isomorphism types of order n occur as induced subgraphs,
    plus for each (host,type) nothing else (witness subsets are recomputed later)."""
    M, N, _ = A.shape
    ncls = int(table.max()) + 1
    present = np.zeros((M, ncls), dtype=bool)
    pl = pair_list(n)
    rows = np.arange(M)
    for S in itertools.combinations(range(N), n):
        code = np.zeros(M, dtype=np.int64)
        for b, (i, j) in enumerate(pl):
            code |= A[:, S[i], S[j]].astype(np.int64) << b
        present[rows, table[code]] = True
    return present

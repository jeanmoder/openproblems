#!/usr/bin/env python3
"""verify.py  --  problem 313911607903
Cioaba, Guo, Haemers, Conjecture 1.2: except for the Petersen graph, every connected strongly regular graph (SRG) of
even order is class 1 (chromatic index = degree, i.e. it has a 1-factorization).   STATUS: open.

What is verified here (evidence, not a proof of the conjecture):
 1. Ten SRGs of even order with degree > 18 (outside the range 'k <= 18 and complements' tested in the paper) are
    rebuilt from their definitions; their parameters (n,k,lambda,mu) are recomputed; each is connected.
 2. For each of them the stored edge-colouring (one_factorizations.json) is checked exactly to be a proper
    edge-colouring with k colours: every vertex sees each colour exactly once.  Hence all ten are class 1.
 3. Controls: the Petersen graph has no proper 3-edge-colouring (exhaustive search) and the checker rejects a
    corrupted certificate.
 4. Strongly regular Cayley graphs on Z_2^(2m): the affine polar graphs VO-(4,2) = Clebsch (16,5,0,2),
    VO-(6,2) (64,27,10,12) and VO+(6,2) (64,35,18,20) are class 1 because 'edge {x,x+s} gets colour s' is a
    1-factorization -- an instance of the general fact that connected Cayley graphs on nilpotent groups of even order
    are 1-factorizable (Stong 1985; Abdollahi, arXiv:0705.0193).
Exit status 0 iff everything holds.  Runtime about 15 s.
"""
import os, sys, json, base64, zlib, itertools, time
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from srg import catalogue, srg_params
T0 = time.time()
FAIL = []
def check(cond, msg):
    if not cond:
        FAIL.append(msg); print('FAIL:', msg)

def is_one_factorization(A, C):
    """exact test, written independently of color.py"""
    n = len(A); k = int(A[0].sum())
    for u in range(n):
        seen = set()
        for v in range(n):
            if A[u][v]:
                c = int(C[u][v])
                if not (0 <= c < k) or C[v][u] != c or c in seen: return False
                seen.add(c)
            elif C[u][v] != -1: return False
        if len(seen) != k: return False
    return True

def connected(A):
    n = len(A); seen = {0}; st = [0]
    while st:
        v = st.pop()
        for w in np.flatnonzero(A[v]):
            if int(w) not in seen: seen.add(int(w)); st.append(int(w))
    return len(seen) == n

EXPECTED = {'GQ(5,3) collinearity graph': (96, 20, 4, 4), 'complement of GQ(5,3) graph': (96, 75, 58, 60),
            'Sp(4,5) polar graph': (156, 30, 4, 6), 'complement of Sp(4,5) graph': (156, 125, 100, 100),
            'block graph of the Bose STS(21)': (70, 27, 12, 9), 'complement of the STS(21) block graph': (70, 42, 23, 28),
            'NO+(8,2), orthogonal': (120, 63, 30, 36), 'NO+(8,2), non-orthogonal': (120, 56, 28, 24),
            'NO-(8,2), orthogonal': (136, 63, 30, 28), 'NO-(8,2), non-orthogonal': (136, 72, 36, 40)}
graphs = catalogue()
cert = json.load(open(os.path.join(HERE, 'one_factorizations.json')))
check(set(graphs) == set(EXPECTED) == set(cert), 'graph lists differ')
print('1./2. SRGs rebuilt from their definitions, certificates checked')
first = None
for name, A in graphs.items():
    p = srg_params(A)
    check(p == EXPECTED[name], f'{name}: parameters {p} != {EXPECTED[name]}')
    n, k = p[0], p[1]
    check(n % 2 == 0 and k > 18 and connected(A), f'{name}: not an even-order connected SRG with k > 18')
    raw = np.frombuffer(zlib.decompress(base64.b64decode(cert[name]['upper_triangle_colour_plus_1_zlib_b64'])), dtype=np.uint8).astype(np.int16) - 1
    C = -np.ones((n, n), dtype=np.int16); iu = np.triu_indices(n, 1)
    check(len(raw) == len(iu[0]), f'{name}: certificate has wrong length')
    C[iu] = raw; C.T[iu] = raw
    ok = is_one_factorization(A, C)
    check(ok, f'{name}: stored colouring is not a 1-factorization')
    print(f'   {name:42s} SRG{p}: {n * k // 2} edges, {k} perfect matchings: {"ok" if ok else "FAILED"}')
    if first is None: first = (A, C)

print('3. controls')
A, C = first
C2 = C.copy(); u = 0; v = int(np.flatnonzero(A[0])[0]); w = int(np.flatnonzero(A[0])[1])
C2[u, v], C2[v, u] = C[u, w], C[u, w]                       # two edges at u with the same colour
check(not is_one_factorization(A, C2), 'checker accepted a corrupted certificate')
# Petersen: exhaustive search for a proper 3-edge-colouring
pet = [(i, (i + 1) % 5) for i in range(5)] + [(i, i + 5) for i in range(5)] + [(5 + i, 5 + (i + 2) % 5) for i in range(5)]
def colourable(edges, k):
    col = {}
    def rec(i):
        if i == len(edges): return True
        u, v = edges[i]
        used = {c for (a, b), c in col.items() if a in (u, v) or b in (u, v)}
        for c in range(k):
            if c not in used:
                col[edges[i]] = c
                if rec(i + 1): return True
                del col[edges[i]]
        return False
    return rec(0)
check(not colourable(pet, 3) and colourable(pet, 4), 'Petersen graph: expected chromatic index 4')
print('   Petersen graph: no 3-edge-colouring, a 4-edge-colouring exists; corrupted certificate rejected')

print('4. strongly regular Cayley graphs on elementary abelian 2-groups')
def affine_polar(m, elliptic):
    d = 2 * m
    def Q(x):
        s = 0
        for i in range(m): s ^= x[2 * i] & x[2 * i + 1]
        if elliptic: s ^= x[d - 2] ^ x[d - 1]
        return s
    V = list(itertools.product((0, 1), repeat=d)); idx = {x: i for i, x in enumerate(V)}
    S = [x for x in V if any(x) and Q(x) == 0]
    n = len(V); A = np.zeros((n, n), dtype=np.int64); C = -np.ones((n, n), dtype=np.int64)
    for i, x in enumerate(V):
        for c, s in enumerate(S):
            j = idx[tuple(a ^ b for a, b in zip(x, s))]
            A[i, j] = 1; C[i, j] = c
    return A, C
for m, ell, exp in ((2, True, (16, 5, 0, 2)), (3, True, (64, 27, 10, 12)), (3, False, (64, 35, 18, 20))):
    A, C = affine_polar(m, ell)
    check(srg_params(A) == exp, f'affine polar graph: parameters {srg_params(A)} != {exp}')
    check(is_one_factorization(A, C), 'translation colouring is not a 1-factorization')
    print(f'   VO{"-" if ell else "+"}({2 * m},2): SRG{exp}, colouring by the connection set is a 1-factorization')

print()
if FAIL:
    print('VERIFICATION FAILED:', len(FAIL), 'problem(s)'); sys.exit(1)
print('ALL CHECKS PASSED  (%.0f s)' % (time.time() - T0))

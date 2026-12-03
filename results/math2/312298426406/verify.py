#!/usr/bin/env python3
"""verify.py  --  problem 312298426406
Estrada & Mugnolo, Conjecture 4.13:  R_{alpha=1}(G) >= R_{alpha=0}(G) >= R_{alpha=-1}(G), equality iff G regular.

Headline claim verified here: the conjecture is FALSE.
 1. Ten explicit connected graphs on 9 vertices violate it; recomputed from the definitions by three independent
    routes: exact rational characteristic polynomial, exact rational inverse of L_alpha + J/n, floating-point eigenvalues.
    Both readings of R_alpha are evaluated (Lemma 4.6 spectral formula; literal Moore-Penrose pseudoinverse).
 2. Minimality: all connected graphs on 3..9 vertices are rescanned (needs McKay's catalogue, see g6util.py):
    no violation of the spectral reading for n <= 8, exactly the ten listed graphs for n = 9.
 3. The identity  R_alpha = n/(sum_l k_l^(-2 alpha)) * sum_{v<w} (k_v k_w)^(-2 alpha) * Omega^(alpha)_{vw}
    (Omega^(alpha) = effective resistance with edge resistances (k_v k_w)^alpha) on all connected graphs with n <= 7.
 4. The barbell family B(a,2): exact values for a = 4..10, and the inequalities used in the proof that
    R_{-1}/R_0 -> infinity and R_1/R_0 -> 0, for a = 4..60.
 5. All 130 rows of counterexamples_n9_n10.csv are recomputed exactly; one 19-vertex tree counterexample is
    recomputed exactly; no tree on <= 15 vertices violates the conjecture.
Exit status 0 iff everything holds.  Runtime about one minute.   Use --no-catalogue to skip step 2 and part of 3.
"""
import os, sys, csv, time, itertools, warnings
from fractions import Fraction as F
warnings.filterwarnings('ignore', message='.*encountered in matmul')     # spurious numpy/Accelerate warnings on macOS
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
T0 = time.time()
FAIL = []
def check(cond, msg):
    if not cond:
        FAIL.append(msg); print('FAIL:', msg)

# ----------------------------------------------------------------------------- definitions (exact)
def g6_to_adj(s):
    data = [ord(c) - 63 for c in s.strip()]; n = data[0]
    bits = []
    for x in data[1:]: bits += [(x >> k) & 1 for k in range(5, -1, -1)]
    A = [[0] * n for _ in range(n)]; t = 0
    for j in range(1, n):
        for i in range(j):
            A[i][j] = A[j][i] = bits[t]; t += 1
    return A

def L_alpha(A, alpha):
    """hubs-biased Laplacian (paper eq. (3.6)): off-diagonal -(k_v/k_w)^alpha on edges, diagonal = row sum of the conductances."""
    n = len(A); k = [sum(r) for r in A]
    L = [[F(0)] * n for _ in range(n)]
    for v in range(n):
        for w in range(n):
            if A[v][w]:
                c = F(k[v], k[w]) ** alpha
                L[v][w] = -c; L[v][v] += c
    return L

def matmul(X, Y):
    return [[sum(X[i][k] * Y[k][j] for k in range(len(Y))) for j in range(len(Y[0]))] for i in range(len(X))]

def inverse(M):
    n = len(M)
    a = [row[:] + [F(int(i == j)) for j in range(n)] for i, row in enumerate(M)]
    for col in range(n):
        piv = next(r for r in range(col, n) if a[r][col] != 0)
        a[col], a[piv] = a[piv], a[col]
        pv = a[col][col]; a[col] = [x / pv for x in a[col]]
        for r in range(n):
            if r != col and a[r][col] != 0:
                f = a[r][col]; a[r] = [x - f * y for x, y in zip(a[r], a[col])]
    return [row[n:] for row in a]

def charpoly(M):
    n = len(M); c = [F(0)] * (n + 1); c[n] = F(1)
    I = [[F(int(i == j)) for j in range(n)] for i in range(n)]; Mk = [r[:] for r in I]
    for k in range(1, n + 1):
        AM = matmul(M, Mk); ck = -sum(AM[i][i] for i in range(n)) / k
        c[n - k] = ck; Mk = [[AM[i][j] + ck * I[i][j] for j in range(n)] for i in range(n)]
    return c

def R_spec_charpoly(A, alpha):
    """Lemma 4.6: R_alpha = n * sum_{k>=2} 1/rho_k = -n a_2/a_1 from the characteristic polynomial of L_alpha."""
    c = charpoly(L_alpha(A, alpha)); assert c[0] == 0 and c[1] != 0
    return -len(A) * c[2] / c[1]

def R_spec_inverse(A, alpha):
    """same quantity by another route: sum_{k>=2} 1/rho_k = tr((L_alpha + J/n)^(-1)) - 1,
    and at the same time sum_{v<w} of X_vv + X_ww - X_vw - X_wv for the generalised inverse X = (L+J/n)^(-1) - J/n."""
    n = len(A); L = L_alpha(A, alpha)
    X = inverse([[L[i][j] + F(1, n) for j in range(n)] for i in range(n)])
    X = [[X[i][j] - F(1, n) for j in range(n)] for i in range(n)]
    assert matmul(matmul(L, X), L) == L                       # X is a generalised inverse of L_alpha
    kirchhoff = sum(X[v][v] + X[w][w] - X[v][w] - X[w][v] for v in range(n) for w in range(v + 1, n))
    assert kirchhoff == n * sum(X[i][i] for i in range(n))
    return kirchhoff

def R_mp(A, alpha):
    """literal reading of Lemma 4.2 / Definition 4.5 with the Moore-Penrose pseudoinverse of the non-symmetric L_alpha."""
    n = len(A); L = L_alpha(A, alpha); Lt = [[L[j][i] for j in range(n)] for i in range(n)]
    G = matmul(Lt, L); G = [[G[i][j] + F(1, n) for j in range(n)] for i in range(n)]
    P = matmul(inverse(G), Lt)
    LP = matmul(L, P); PL = matmul(P, L)                      # the four Penrose conditions, exactly
    assert matmul(LP, L) == L and matmul(PL, P) == P
    assert all(LP[i][j] == LP[j][i] and PL[i][j] == PL[j][i] for i in range(n) for j in range(n))
    return sum(P[v][v] + P[w][w] - P[v][w] - P[w][v] for v in range(n) for w in range(v + 1, n))

def R_float(A, alpha):
    A = np.array(A, dtype=float); k = A.sum(axis=1)
    C = A * (k[:, None] / k[None, :]) ** alpha
    ev = np.sort(np.linalg.eigvals(np.diag(C.sum(axis=1)) - C).real)       # eigenvalues of the non-symmetric L_alpha itself
    return len(A) * np.sum(1.0 / ev[1:])

def barbell(a, b):
    n = 2 * a + b; A = [[0] * n for _ in range(n)]
    def e(i, j): A[i][j] = A[j][i] = 1
    for i in range(a):
        for j in range(i): e(i, j); e(a + b + i, a + b + j)
    for i in range(a - 1, a + b): e(i, i + 1)
    return A

# ----------------------------------------------------------------------------- 1. the ten 9-vertex counterexamples
print('1. ten counterexamples on 9 vertices (exact, three routes)')
TEN = {  # graph6: (first inequality R_1 >= R_0 fails, second inequality R_0 >= R_-1 fails)   [spectral reading]
    'H?`@dPS': (False, True), 'H?qa`hI': (False, True), 'HCOcbQS': (False, True), 'HCOcbQU': (False, True),
    'HCQQT`g': (False, True), 'HCQQT`i': (False, True), 'HCQQThi': (False, True), 'HCQbQpi': (True, False),
    'HCQbQqc': (True, True), 'HCQbQqs': (False, True)}
for g6, (f1, f2) in TEN.items():
    A = g6_to_adj(g6)
    # connected, simple, 9 vertices
    n = len(A); seen = {0}; stack = [0]
    while stack:
        v = stack.pop()
        for w in range(n):
            if A[v][w] and w not in seen: seen.add(w); stack.append(w)
    check(n == 9 and len(seen) == 9, g6 + ' not a connected 9-vertex graph')
    r = {a: R_spec_charpoly(A, a) for a in (1, 0, -1)}
    for a in (1, 0, -1):
        check(r[a] == R_spec_inverse(A, a), g6 + ': two exact routes disagree')
        check(abs(float(r[a]) - R_float(A, a)) < 1e-8, g6 + ': float eigenvalue route disagrees')
    check((r[1] < r[0]) == f1 and (r[-1] > r[0]) == f2 and (f1 or f2), g6 + ': not the claimed violation')
    m1, mm = R_mp(A, 1), R_mp(A, -1)
    print(f'   {g6}  R_1={float(r[1]):.6f}  R_0={float(r[0]):.6f}  R_-1={float(r[-1]):.6f}   '
          f'[{"R_1<R_0 " if f1 else ""}{"R_-1>R_0" if f2 else ""}]   Moore-Penrose reading: R_1={float(m1):.6f} R_-1={float(mm):.6f}'
          f'{"  (also violates)" if (m1 < r[0] or mm > r[0]) else "  (no violation in this reading)"}')
A = g6_to_adj('HCQbQqc'); r1, r0, rm = (R_spec_charpoly(A, a) for a in (1, 0, -1))
check((r1, r0, rm) == (F(38691, 1066), F(363, 10), F(1413, 38)), 'HCQbQqc exact values changed')
A = barbell(3, 3); r1, r0, rm = (R_spec_charpoly(A, a) for a in (1, 0, -1))
check((r1, r0, rm) == (F(30497, 284), F(96), F(63477, 644)), 'barbell(3,3) exact values changed')
# literal Moore-Penrose reading fails already at n = 5 (K_4 with a pendant vertex); the exact values agree with those
# published independently by T. Newton (Zenodo 10.5281/zenodo.24341548, Theorem 1):
A = g6_to_adj('DT{'); check(sorted(map(sum, A)) == [1, 3, 3, 3, 4], 'DT{ is not K4 plus a leaf')
check((R_mp(A, 1), R_spec_charpoly(A, 0), R_mp(A, -1)) == (F(33856, 4317), F(17, 2), F(62227, 13000)) and R_mp(A, 1) < F(17, 2), 'n=5 Moore-Penrose example')
check((R_spec_charpoly(A, 1), R_spec_charpoly(A, -1)) == (F(2696, 201), F(5695, 1144)), 'n=5 spectral values')
# the nine-vertex counterexample posted earlier on GitHub (open-math-agents PR #7171): two K_4 joined through one vertex
A = barbell(4, 1)
check((R_mp(A, -1), R_spec_charpoly(A, 0), R_mp(A, 1)) == (F(92065, 1352), F(61), F(300719, 4990)), 'GitHub PR values (Moore-Penrose) differ')
check(R_spec_charpoly(A, -1) == F(35507, 520) and R_spec_charpoly(A, 1) == F(3063, 50), 'GitHub PR value (group inverse) differs')
check(R_spec_charpoly(A, 1) > R_spec_charpoly(A, 0), 'in B(4,1) the first inequality should hold in the spectral form')
# two more published exact values of the spectral index (Newton, Zenodo 10.5281/zenodo.24342428, Table 1): K_{3,2} and K_2 v 3K_1
def join_complete_multi(parts, clique_first=False):
    n = sum(parts); lab = [i for i, p in enumerate(parts) for _ in range(p)]
    A = [[int(lab[i] != lab[j]) for j in range(n)] for i in range(n)]
    if clique_first:
        for i in range(parts[0]):
            for j in range(parts[0]):
                if i != j: A[i][j] = 1
    return A
K32 = join_complete_multi([3, 2]); K2v3K1 = join_complete_multi([2, 3], clique_first=True)
check(tuple(R_spec_charpoly(K32, a) for a in (-1, 0, 1)) == (F(41, 6), F(23, 3), F(1193, 126)), 'K_{3,2} values differ from the published ones')
check(tuple(R_spec_charpoly(K2v3K1, a) for a in (-1, 0, 1)) == (F(745, 154), F(7), F(635, 56)), 'K_2 v 3K_1 values differ from the published ones')
print('   done', round(time.time() - T0, 1), 's')

# ----------------------------------------------------------------------------- 2./3. catalogue scans
if '--no-catalogue' not in sys.argv:
    from g6util import iter_blocks, connected_mask
    print('2. all connected graphs on 3..9 vertices (spectral reading; tolerance 1e-7 relative)')
    found9 = set(); total58 = 0
    for n in range(3, 10):
        eye = np.eye(n)[None]; Jn = np.ones((n, n))[None] / n
        nconn = nv = 0; minmargin = 1e9; mpv = 0
        for lines, A8 in iter_blocks(n, block=50000):
            mask = connected_mask(A8); idx = np.flatnonzero(mask)
            if len(idx) == 0: continue
            A = A8[idx].astype(float); k = A.sum(axis=2); nconn += len(idx); R = {}; RM = {}
            for alpha in (1, 0, -1):
                C = A * (k[:, :, None] / k[:, None, :]) ** alpha
                La = C.sum(axis=2)[:, :, None] * eye - C
                R[alpha] = n * (np.trace(np.linalg.inv(La + Jn), axis1=1, axis2=2) - 1.0)
                if n <= 8 and alpha != 0:
                    P = np.linalg.pinv(La, rcond=1e-10); RM[alpha] = n * np.trace(P, axis1=1, axis2=2) - P.sum(axis=(1, 2))
            rel1 = (R[0] - R[1]) / R[0]; rel2 = (R[-1] - R[0]) / R[0]
            v = (rel1 > 1e-7) | (rel2 > 1e-7); nv += int(v.sum())
            nonreg = k.max(axis=1) != k.min(axis=1)
            if nonreg.any(): minmargin = min(minmargin, float(np.minimum(abs(rel1[nonreg]), abs(rel2[nonreg])).min()))
            if n == 9: found9 |= {lines[idx[j]].decode() for j in np.flatnonzero(v)}
            if n <= 8: mpv += int((((R[0] - RM[1]) / R[0] > 1e-7) | ((RM[-1] - R[0]) / R[0] > 1e-7)).sum())
        if 5 <= n <= 8: total58 += nconn
        print(f'   n={n}: {nconn} connected graphs, violations {nv}, smallest |relative margin| over non-regular graphs {minmargin:.3g}'
              + (f', Moore-Penrose-reading violations {mpv}' if n <= 8 else ''))
        if n <= 8: check(nv == 0, f'unexpected violation at n={n}')
        check(minmargin > 1e-5, f'near-tie at n={n}: margin {minmargin}')
        if n in (5, 6, 7, 8): check(mpv == {5: 2, 6: 10, 7: 56, 8: 545}[n], f'Moore-Penrose count changed at n={n}')
    check(total58 == 12103, 'number of connected graphs with 5<=n<=8 is not 12103')
    check(found9 == set(TEN), 'the set of 9-vertex violators is not the ten listed graphs')
    print('   done', round(time.time() - T0, 1), 's')

    print('3. identity R_alpha = n/(sum k^(-2a)) * sum_{v<w} (k_v k_w)^(-2a) Omega^(a)_vw  on all connected graphs, n <= 7')
    worst = 0.0
    for n in range(3, 8):
        eye = np.eye(n)[None]; Jn = np.ones((n, n))[None] / n
        for lines, A8 in iter_blocks(n, block=50000):
            A = A8[connected_mask(A8)].astype(float); k = A.sum(axis=2)
            for alpha in (1, -1):
                C = A * (k[:, :, None] / k[:, None, :]) ** alpha
                La = C.sum(axis=2)[:, :, None] * eye - C
                R = n * (np.trace(np.linalg.inv(La + Jn), axis1=1, axis2=2) - 1.0)
                W = A * (k[:, :, None] * k[:, None, :]) ** (-float(alpha))                 # conductances (k_v k_w)^(-alpha)
                Lw = W.sum(axis=2)[:, :, None] * eye - W
                G = np.linalg.inv(Lw + Jn) - Jn                                             # pseudoinverse of the symmetric weighted Laplacian
                d = np.diagonal(G, axis1=1, axis2=2)
                Om = d[:, :, None] + d[:, None, :] - 2 * G
                wt = k ** (-2.0 * alpha)
                rhs = n / wt.sum(axis=1) * 0.5 * (wt[:, :, None] * wt[:, None, :] * Om).sum(axis=(1, 2))
                worst = max(worst, float(np.abs(R / rhs - 1).max()))
    check(worst < 1e-9, f'identity fails, relative error {worst}')
    print('   largest relative error', worst, ';', round(time.time() - T0, 1), 's')
else:
    print('2./3. skipped (--no-catalogue)')

# ----------------------------------------------------------------------------- 4. barbell family B(a,2)
print('4. barbell graphs B(a,2): two K_a joined by a path with two interior vertices')
exact_expected = {4: (F(32473, 372), F(97), F(83705, 611)), 8: (F(1022475, 6832), F(290), F(29819205, 20824))}
for a in range(4, 11):
    A = barbell(a, 2); r1, r0, rm = (R_spec_charpoly(A, x) for x in (1, 0, -1))
    check(r1 < r0 < rm, f'B({a},2) does not reverse both inequalities')
    if a in exact_expected: check((r1, r0, rm) == exact_expected[a], f'B({a},2) exact values changed')
    print(f'   a={a:2d} n={2*a+2:3d}: R_1={float(r1):10.4f} < R_0={float(r0):10.4f} < R_-1={float(rm):11.4f}')
for a in range(4, 61):
    A = barbell(a, 2); n = 2 * a + 2
    R1, R0, Rm = (R_float(A, x) for x in (1, 0, -1))
    lb_m = n * a * a * (a - 1) ** 4 / (4.0 * (2 * (a - 1) ** 3 + 2 * a * a + 8))          # lower bound for R_-1
    ub_0 = 5.0 * (a + 1) * (2 * a + 1)                                                    # upper bound for R_0
    br = 2 * a / (a - 1) ** 2 + 8 * a ** 3 / (a - 1) ** 4 + a * (4 * a + 2) / (a - 1) ** 2 + 0.25
    ub_1 = 2.0 * n * br                                                                   # upper bound for R_1
    check(Rm >= lb_m * (1 - 1e-9), f'a={a}: lower bound for R_-1 fails')
    check(3 * a * a <= R0 * (1 + 1e-9) and R0 <= ub_0 * (1 + 1e-9), f'a={a}: bounds for R_0 fail')
    check(R1 <= ub_1 * (1 + 1e-9), f'a={a}: upper bound for R_1 fails')
    if a >= 8: check(lb_m > ub_0, f'a={a}: proof inequality (second) fails')
    if a >= 11: check(ub_1 < 3 * a * a, f'a={a}: proof inequality (first) fails')
    check(R1 < R0 < Rm, f'a={a}: B(a,2) is not a double violation')
print('   bounds hold for a = 4..60;', round(time.time() - T0, 1), 's')

# ----------------------------------------------------------------------------- 5. CSV rows, a tree, small trees
print('5. recompute all rows of counterexamples_n9_n10.csv exactly; trees')
rows = list(csv.DictReader(open(os.path.join(HERE, 'counterexamples_n9_n10.csv'))))
check(len(rows) == 130 and sum(r['n'] == '9' for r in rows) == 10, 'CSV does not have 10 + 120 rows')
cnt = {('9', 1): 0, ('9', 2): 0, ('10', 1): 0, ('10', 2): 0, ('9', 'b'): 0, ('10', 'b'): 0}
for r in rows:
    A = g6_to_adj(r['graph6'])
    check(r['n'] == str(len(A)), f"{r['graph6']}: CSV order {r['n']} does not match graph order {len(A)}")
    r1, r0, rm = (R_spec_charpoly(A, x) for x in (1, 0, -1))
    check(str(r1) == r['R_plus1'] and str(r0) == r['R_0'] and str(rm) == r['R_minus1'], r['graph6'] + ': CSV value mismatch')
    f1, f2 = r1 < r0, rm > r0
    check((f1 or f2) and int(f1) == int(r['first_ineq_fails']) and int(f2) == int(r['second_ineq_fails']), r['graph6'] + ': flags')
    cnt[(r['n'], 1)] += f1; cnt[(r['n'], 2)] += f2; cnt[(r['n'], 'b')] += (f1 and f2)
check(cnt == {('9', 1): 2, ('9', 2): 9, ('9', 'b'): 1, ('10', 1): 33, ('10', 2): 111, ('10', 'b'): 24}, f'counts changed: {cnt}')
check(len({r['graph6'] for r in rows}) == 130, 'duplicate rows')
T19 = 'RhCGGGC@C??@?@??_?G?@??G??_?@?'          # a tree on 19 vertices (two degree-5 hubs joined by a long path)
A = g6_to_adj(T19); n = len(A); m = sum(map(sum, A)) // 2
r0, rm = R_spec_charpoly(A, 0), R_spec_charpoly(A, -1)
check(n == 19 and m == 18 and rm > r0, 'tree counterexample fails')
print(f'   tree on 19 vertices: R_0 = {r0} = {float(r0):.4f} < R_-1 = {float(rm):.4f}')
try:
    import networkx as nx
    bad = 0; ntrees = 0
    for n in range(4, 16):
        eye = np.eye(n); Jn = np.ones((n, n)) / n
        for T in nx.nonisomorphic_trees(n):
            A = nx.to_numpy_array(T, nodelist=range(n)); k = A.sum(axis=1); R = {}; ntrees += 1
            for alpha in (1, 0, -1):
                C = A * (k[:, None] / k[None, :]) ** alpha
                R[alpha] = n * (np.trace(np.linalg.inv(np.diag(C.sum(axis=1)) - C + Jn)) - 1.0)
            bad += (R[1] < R[0] * (1 - 1e-9)) or (R[-1] > R[0] * (1 + 1e-9))
    check(bad == 0, 'a tree on <= 15 vertices violates the conjecture')
    print(f'   {ntrees} trees on 4..15 vertices: {bad} violations')
except ImportError:
    print('   networkx missing: tree scan skipped')

print()
if FAIL:
    print('VERIFICATION FAILED:', len(FAIL), 'problem(s)'); sys.exit(1)
print('ALL CHECKS PASSED  (%.0f s)' % (time.time() - T0))

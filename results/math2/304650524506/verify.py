#!/usr/bin/env python3
"""verify.py  --  problem 304650524506
Frederickson's Conjecture 1: the directed cycle DC_n has the highest von Neumann entropy of any directed graph on n vertices.

Claim verified here (headline): for every loopless digraph Gamma on n vertices with at least one arc,
        H(Gamma) <= H(DC_n),   with equality (n >= 3) only for directed Hamilton cycles,
and every step of the written proof (RESULT.md) is tested on all small cases:

 A. the definition: thesis series  (1/ln2)(tr M - sum_{j>=2} tr(M^j)/(j(j-1)))  ==  sum_lambda -lambda*log2(lambda);
    the thesis' own numbers (table of 2^H(DC_n), K_9, K_4+path) are reproduced;
 B. Lemma 3 (matrix-forest): det L[S] = number of cycle-free out-arc choice maps on S   (all digraphs, n <= 4, exact);
 C. coefficient domination  f_k(Gamma) * n^(n-k) <= C(n,k) * g^(n-k)  (exact integers) and the entropy inequality
    (floating point, tolerance 1e-9) for ALL labelled digraphs with n <= 5; equality exactly for the (n-1)! Hamilton cycles;
 D. the comparison formula  H(G1)-H(G2) = (1/ln2) * int_0^oo ln(Q_G1(s)/Q_G2(s)) ds  (mpmath quadrature, 40 digits);
 E. closed form  H(DC_n) = log2 n - (1/ln2) sum_{k>=1} 1/(kn(kn-1));
 F. random and structured digraphs on 6..12 vertices.
Exit status 0 iff everything holds.  Runtime: about one minute.
"""
import itertools, math, sys, time, warnings
# numpy+Accelerate on macOS raises spurious floating-point warnings inside matmul; the results are checked explicitly below
warnings.filterwarnings("ignore", message=".*encountered in matmul")
import numpy as np
import mpmath as mp

T0 = time.time()
FAIL = []
def check(cond, msg):
    if not cond:
        FAIL.append(msg); print('FAIL:', msg)

# ---------------------------------------------------------------- definitions
def lbar(A):
    A = np.asarray(A, dtype=float)
    d = A.sum(axis=-1); g = d.sum(axis=-1); n = A.shape[-1]
    return (d[..., :, None] * np.eye(n) - A) / g[..., None, None]

def H_eig(A):
    lam = np.linalg.eigvals(lbar(A)).astype(complex)
    mag = np.abs(lam)
    safe = np.where(mag > 1e-13, lam, 1.0)
    return np.where(mag > 1e-13, -safe * np.log(safe), 0.0).sum(axis=-1).real / math.log(2)

def H_series_bracket(A, J=3000):
    """thesis definition, series truncated after J terms; 0 <= tr(M^j) <= n gives the bracket."""
    Lb = lbar(A); n = Lb.shape[-1]
    M = (np.eye(n) - Lb).T
    P = M.copy(); s = 0.0
    for j in range(2, J + 1):
        P = P @ M; s += np.trace(P) / (j * (j - 1))
    up = (np.trace(M) - s) / math.log(2)
    return up - n / J / math.log(2), up

def dicycle(n):
    A = np.zeros((n, n), dtype=np.int64)
    for i in range(n): A[i, (i + 1) % n] = 1
    return A

def forest_coeffs(A):
    """exact integer coefficients f_0..f_n of det(sI + L) (Faddeev-LeVerrier on -L, int64)."""
    A = np.asarray(A, dtype=np.int64); n = A.shape[-1]
    I = np.eye(n, dtype=np.int64)
    B = A - A.sum(axis=-1)[..., :, None] * I
    c = np.zeros(A.shape[:-2] + (n + 1,), dtype=np.int64); c[..., n] = 1
    Mk = np.broadcast_to(I, A.shape).copy()
    for k in range(1, n + 1):
        BM = np.matmul(B, Mk); tr = np.trace(BM, axis1=-2, axis2=-1)
        ck = -tr // k
        assert np.all(ck * k == -tr)
        c[..., n - k] = ck; Mk = BM + ck[..., None, None] * I
    return c

def int_det(M):
    """exact determinant of a small integer matrix (fraction-free Bareiss)."""
    M = [list(map(int, r)) for r in M]; n = len(M)
    if n == 0: return 1
    sign = 1; prev = 1
    for k in range(n - 1):
        if M[k][k] == 0:
            sw = next((r for r in range(k + 1, n) if M[r][k] != 0), None)
            if sw is None: return 0
            M[k], M[sw] = M[sw], M[k]; sign = -sign
        for i in range(k + 1, n):
            for j in range(k + 1, n):
                M[i][j] = (M[i][j] * M[k][k] - M[i][k] * M[k][j]) // prev
        prev = M[k][k]
    return sign * M[n - 1][n - 1]

def all_digraphs(n, chunk=1 << 18):
    pairs = [(i, j) for i in range(n) for j in range(n) if i != j]; m = len(pairs)
    I = np.array([p[0] for p in pairs]); J = np.array([p[1] for p in pairs])
    for start in range(1, 1 << m, chunk):
        codes = np.arange(start, min(start + chunk, 1 << m), dtype=np.int64)
        bits = (codes[:, None] >> np.arange(m)[None, :]) & 1
        A = np.zeros((len(codes), n, n), dtype=np.int64); A[:, I, J] = bits
        yield A

# ---------------------------------------------------------------- A. definition and the thesis' numbers
print('A. definition / thesis numbers')
thesis_table = {3: 2.343, 4: 3.522, 5: 4.627, 6: 5.695, 7: 6.742, 8: 7.776}      # thesis p.19, column DC_n
thesis_list = {9: 8.80, 10: 9.82, 20: 19.91, 50: 49.97, 100: 99.98}              # thesis p.19, "log2 x"
for n, v in thesis_table.items():
    check(abs(2 ** H_eig(dicycle(n)) - v) < 6e-4, f'2^H(DC_{n}) does not match the thesis value {v}')
for n, v in thesis_list.items():
    check(abs(2 ** H_eig(dicycle(n)) - v) < 6e-3, f'2^H(DC_{n}) does not match the thesis value {v}')
K9 = np.ones((9, 9)) - np.eye(9)
check(abs(H_eig(K9) - 3.0) < 1e-9, 'H(K_9) != 3 (thesis introduction)')
G2 = np.zeros((9, 9))
for i in range(4):
    for j in range(4):
        if i != j: G2[i, j] = 1
for i in range(3, 8): G2[i, i + 1] = G2[i + 1, i] = 1                              # K_4 with a path of 5 further rooms
check(abs(H_eig(G2) - 2.68) < 6e-3, 'H(K_4 + pendant path) != 2.68 (thesis introduction)')
fig3 = np.array([[0, 1, 1, 1, 0], [0, 0, 0, 1, 1], [0, 0, 0, 1, 1], [0, 0, 0, 0, 1], [1, 0, 0, 0, 0]])   # thesis Figure 3
rng = np.random.default_rng(1)
tests = [fig3, dicycle(3), dicycle(7), G2] + [(rng.random((n, n)) < p).astype(int) * (1 - np.eye(n, dtype=int))
                                              for n in (4, 5, 6, 8) for p in (0.2, 0.5, 0.8)]
for A in tests:
    if A.sum() == 0: continue
    lo, up = H_series_bracket(A)
    h = float(H_eig(A))
    check(lo - 1e-9 <= h <= up + 1e-9, 'series definition and eigenvalue formula disagree')
print('   ok' if not FAIL else '   problems', round(time.time() - T0, 1), 's')

# ---------------------------------------------------------------- B. Lemma 3 by brute force (n <= 4)
print('B. Lemma 3: det L[S] = number of cycle-free out-arc choice maps (all digraphs with n <= 4)')
def acyclic_choice_maps(A, S):
    S = list(S); outs = [[w for w in range(len(A)) if A[v][w]] for v in S]
    cnt = 0; pos = {v: i for i, v in enumerate(S)}
    for phi in itertools.product(*outs):
        ok = True
        for i in range(len(S)):
            v = S[i]; steps = 0
            while v in pos and steps <= len(S):
                v = phi[pos[v]]; steps += 1
            if v in pos: ok = False; break
        cnt += ok
    return cnt
nb = 0
for n in (2, 3, 4):
    for Ab in all_digraphs(n):
        for A in Ab:
            d = A.sum(axis=1); L = np.diag(d) - A
            for r in range(0, n + 1):
                for S in itertools.combinations(range(n), r):
                    det = int_det(L[np.ix_(S, S)])
                    cnt = acyclic_choice_maps(A.tolist(), S)
                    prod = int(np.prod(d[list(S)])) if S else 1
                    nb += 1
                    if det != cnt or not (0 <= det <= prod): check(False, f'Lemma 3 fails n={n}'); break
                    # equality det = prod  iff  Gamma[S] acyclic (checked through: Gamma[S] acyclic <=> every map is cycle-free)
print('   checked', nb, 'pairs (digraph, S);', 'ok' if not FAIL else 'problems', round(time.time() - T0, 1), 's')

# ---------------------------------------------------------------- C. exhaustive n <= 5
print('C. all labelled digraphs with n <= 5: coefficient domination (exact) and entropy inequality')
for n in (2, 3, 4, 5):
    Hc = float(H_eig(dicycle(n)))
    fc = forest_coeffs(dicycle(n))
    check(all(int(fc[k]) == (math.comb(n, k) if k >= 1 else 0) for k in range(n + 1)), 'Q_DCn coefficients wrong')
    tot = viol = nmax = dom = 0; second = -1.0
    for A in all_digraphs(n):
        tot += len(A)
        H = H_eig(A)
        viol += int((H > Hc + 1e-9).sum())
        ismax = np.abs(H - Hc) <= 1e-9
        nmax += int(ismax.sum())
        if (~ismax).any(): second = max(second, float(H[~ismax].max()))
        f = forest_coeffs(A); g = A.sum(axis=(1, 2))
        if not ((f[:, 0] == 0).all() and (f >= 0).all()): check(False, 'f_0 != 0 or negative coefficient')
        alleq = np.ones(len(A), dtype=bool)
        for k in range(1, n + 1):
            lhs = f[:, k] * n ** (n - k); rhs = math.comb(n, k) * g ** (n - k)
            dom += int((lhs > rhs).sum()); alleq &= (lhs == rhs)
        if n >= 3:
            # maximisers == digraphs with equality in every coefficient == directed Hamilton cycles
            ham = (A.sum(axis=(1, 2)) == n) & (A.sum(axis=1) == 1).all(axis=1) & (A.sum(axis=2) == 1).all(axis=1)
            if ham.any():
                idx = np.flatnonzero(ham)
                P = A[idx].astype(np.int64); Q = P.copy(); single = np.ones(len(idx), dtype=bool)
                for k in range(1, n):                      # a permutation digraph is one n-cycle iff tr(P^k)=0 for k<n
                    single &= (np.trace(Q, axis1=1, axis2=2) == 0); Q = Q @ P
                ham[idx] = single
            if not ((alleq == ismax).all() and (ismax == ham).all()): check(False, f'equality characterisation fails, n={n}')
    expected = math.factorial(n - 1) if n >= 3 else tot
    check(viol == 0, f'n={n}: {viol} digraphs beat the directed cycle')
    check(dom == 0, f'n={n}: coefficient domination violated {dom} times')
    check(nmax == expected, f'n={n}: {nmax} maximisers, expected {expected}')
    print(f'   n={n}: {tot} digraphs, violations {viol}, domination violations {dom}, maximisers {nmax} (expected {expected}), '
          f'H(DC_n)={Hc:.12f}, runner-up {second:.12f}', round(time.time() - T0, 1), 's')

# ---------------------------------------------------------------- D. comparison formula
print('D. H(G1)-H(G2) = (1/ln 2) int_0^oo ln(Q_G1/Q_G2) ds')
mp.mp.dps = 40
def Qpoly(A):
    f = forest_coeffs(A); g = int(np.asarray(A).sum()); n = len(A)
    return [mp.mpf(int(f[k])) / mp.mpf(g) ** (n - k) for k in range(n + 1)]
def H_mp(A):
    n = len(A); g = int(np.asarray(A).sum()); d = np.asarray(A).sum(axis=1)
    L = mp.matrix(n, n)
    for i in range(n):
        for j in range(n):
            L[i, j] = mp.mpf(int(d[i]) if i == j else -int(A[i][j])) / g
    ev = mp.eig(L, left=False, right=False)
    return sum((-(e) * mp.log(e) if abs(e) > mp.mpf(10) ** -25 else 0) for e in ev).real / mp.log(2)
pairs = [(fig3, dicycle(5)), (dicycle(4), np.ones((4, 4), dtype=int) - np.eye(4, dtype=int)),
         ((rng.random((6, 6)) < 0.4).astype(int) * (1 - np.eye(6, dtype=int)), dicycle(6)),
         ((rng.random((7, 7)) < 0.3).astype(int) * (1 - np.eye(7, dtype=int)), (rng.random((7, 7)) < 0.6).astype(int) * (1 - np.eye(7, dtype=int)))]
for A1, A2 in pairs:
    q1, q2 = Qpoly(A1), Qpoly(A2)
    F = lambda s: mp.log(mp.polyval(q1[::-1], s) / mp.polyval(q2[::-1], s))
    integral = mp.quad(F, [0, mp.mpf(1) / 100, mp.mpf(1) / 10, 1, 10, 100, 10 ** 4, mp.inf]) / mp.log(2)
    diff = H_mp(A1) - H_mp(A2)
    check(abs(integral - diff) < mp.mpf(10) ** -8, f'comparison formula off by {mp.nstr(abs(integral - diff), 5)}')
    print('   H1-H2 =', mp.nstr(diff, 15), ' integral =', mp.nstr(integral, 15))

# ---------------------------------------------------------------- E. closed form for the cycle
print('E. H(DC_n) = log2 n - (1/ln 2) sum_k 1/(kn(kn-1))')
for n in (3, 4, 5, 6, 10, 25):
    s = mp.nsum(lambda k: 1 / (k * n * (k * n - 1)), [1, mp.inf])
    check(abs(float(mp.log(n, 2) - s / mp.log(2)) - float(H_eig(dicycle(n)))) < 1e-10, f'closed form fails n={n}')
print('   ok' if not FAIL else '   problems', round(time.time() - T0, 1), 's')

# ---------------------------------------------------------------- F. random / structured digraphs, n = 6..12
print('F. random and structured digraphs, n = 6..12')
nt = 0
for n in range(6, 13):
    Hc = float(H_eig(dicycle(n)))
    batch = []
    for p in (0.05, 0.1, 0.2, 0.35, 0.5, 0.8):
        batch.append((rng.random((1500, n, n)) < p).astype(np.int64))
    # out-regular random digraphs (the family tested in the thesis)
    for d in range(1, n):
        R = np.zeros((300, n, n), dtype=np.int64)
        for t in range(300):
            for v in range(n):
                R[t, v, rng.choice([w for w in range(n) if w != v], size=d, replace=False)] = 1
        batch.append(R)
    # the cycle plus / minus / rerouting one arc, and all circulant digraphs
    C = dicycle(n); near = []
    for i in range(n):
        for j in range(n):
            if i != j and not C[i, j]:
                B = C.copy(); B[i, j] = 1; near.append(B)
                B2 = C.copy(); B2[i, (i + 1) % n] = 0; B2[i, j] = 1; near.append(B2)
    for S in itertools.chain.from_iterable(itertools.combinations(range(1, n), r) for r in range(1, min(n, 4))):
        B = np.zeros((n, n), dtype=np.int64)
        for i in range(n):
            for s in S: B[i, (i + s) % n] = 1
        near.append(B)
    batch.append(np.array(near))
    A = np.concatenate(batch)
    A[:, np.arange(n), np.arange(n)] = 0
    A = A[A.sum(axis=(1, 2)) > 0]
    H = H_eig(A); nt += len(A)
    # digraphs tying with DC_n must be directed Hamilton cycles
    tie = np.abs(H - Hc) <= 1e-9
    isham = (A.sum(axis=(1, 2)) == n) & (A.sum(axis=1) == 1).all(axis=1) & (A.sum(axis=2) == 1).all(axis=1)
    check(int((H > Hc + 1e-9).sum()) == 0, f'n={n}: a sampled digraph beats DC_n')
    check(bool((~tie | isham).all()), f'n={n}: a non-Hamiltonian-cycle digraph ties with DC_n')
    f = forest_coeffs(A); g = A.sum(axis=(1, 2)).astype(object); fo = f.astype(object)
    for k in range(1, n + 1):
        check(bool(np.all(fo[:, k] * n ** (n - k) <= math.comb(n, k) * g ** (n - k))), f'n={n}: coefficient domination fails')
print('   sampled', nt, 'digraphs;', 'ok' if not FAIL else 'problems', round(time.time() - T0, 1), 's')

print()
if FAIL:
    print('VERIFICATION FAILED:', len(FAIL), 'problem(s)'); sys.exit(1)
print('ALL CHECKS PASSED  (%.0f s)' % (time.time() - T0))

"""Exact rational arithmetic for hubs-biased Kirchhoff indices.
R_spec(alpha) = n * sum_{k>=2} 1/rho_k = n * (-a_2/a_1), where x^n + ... + a_2 x^2 + a_1 x (+ a_0 = 0) is the
characteristic polynomial of L_alpha (rational matrix, Faddeev-LeVerrier in Fractions).
R_mp(alpha)   = sum_{v<w} (P_vv + P_ww - P_vw - P_wv), P = Moore-Penrose pseudoinverse of L_alpha,
               P = (L^T L + J/n)^(-1) L^T  (valid because the null space of L_alpha is spanned by the all-ones vector).
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

from fractions import Fraction as F

def g6_to_adj(s):
    data = [ord(c) - 63 for c in s.strip()]
    n = data[0]; assert n < 63
    bits = []
    for x in data[1:]:
        bits += [(x >> k) & 1 for k in range(5, -1, -1)]
    A = [[0] * n for _ in range(n)]
    t = 0
    for j in range(1, n):
        for i in range(j):
            A[i][j] = A[j][i] = bits[t]; t += 1
    return A

def matmul(X, Y):
    n, m, p = len(X), len(Y), len(Y[0])
    return [[sum(X[i][k] * Y[k][j] for k in range(m)) for j in range(p)] for i in range(n)]

def L_alpha(A, alpha):
    n = len(A); k = [sum(r) for r in A]
    L = [[F(0)] * n for _ in range(n)]
    for v in range(n):
        for w in range(n):
            if A[v][w]:
                c = F(k[v], k[w]) if alpha == 1 else (F(k[w], k[v]) if alpha == -1 else F(1))
                L[v][w] = -c; L[v][v] += c
    return L

def charpoly(M):
    """coefficients c[0..n] with det(xI-M) = sum c[i] x^i (Faddeev-LeVerrier, exact)."""
    n = len(M)
    c = [F(0)] * (n + 1); c[n] = F(1)
    I = [[F(int(i == j)) for j in range(n)] for i in range(n)]
    Mk = [row[:] for row in I]
    for k in range(1, n + 1):
        AM = matmul(M, Mk)
        ck = -sum(AM[i][i] for i in range(n)) / k
        c[n - k] = ck
        Mk = [[AM[i][j] + ck * I[i][j] for j in range(n)] for i in range(n)]
    return c

def R_spec(A, alpha):
    n = len(A)
    c = charpoly(L_alpha(A, alpha))
    assert c[0] == 0 and c[1] != 0          # connected: zero is a simple eigenvalue
    return -n * c[2] / c[1]

def inverse(M):
    n = len(M)
    a = [row[:] + [F(int(i == j)) for j in range(n)] for i, row in enumerate(M)]
    for col in range(n):
        piv = next(r for r in range(col, n) if a[r][col] != 0)
        a[col], a[piv] = a[piv], a[col]
        pv = a[col][col]
        a[col] = [x / pv for x in a[col]]
        for r in range(n):
            if r != col and a[r][col] != 0:
                f = a[r][col]
                a[r] = [x - f * y for x, y in zip(a[r], a[col])]
    return [row[n:] for row in a]

def pinv_laplacian(L):
    n = len(L)
    Lt = [[L[j][i] for j in range(n)] for i in range(n)]
    G = matmul(Lt, L)
    G = [[G[i][j] + F(1, n) for j in range(n)] for i in range(n)]
    P = matmul(inverse(G), Lt)
    # Penrose conditions, exactly
    LP = matmul(L, P); PL = matmul(P, L)
    assert matmul(LP, L) == L and matmul(PL, P) == P
    assert all(LP[i][j] == LP[j][i] and PL[i][j] == PL[j][i] for i in range(n) for j in range(n))
    return P

def R_mp(A, alpha):
    n = len(A)
    P = pinv_laplacian(L_alpha(A, alpha))
    return sum(P[v][v] + P[w][w] - P[v][w] - P[w][v] for v in range(n) for w in range(v + 1, n))

def barbell(a, b):
    """two K_a joined by a path with b interior vertices (networkx.barbell_graph(a,b)); n = 2a+b."""
    n = 2 * a + b
    A = [[0] * n for _ in range(n)]
    def e(i, j): A[i][j] = A[j][i] = 1
    for i in range(a):
        for j in range(i):
            e(i, j); e(a + b + i, a + b + j)
    for i in range(a - 1, a + b):
        e(i, i + 1)
    return A

if __name__ == '__main__':
    import json, csv
    d = json.load(open(os.path.join(HERE, 'out_n9_0.json')))
    tol = 1e-7
    rows = []
    for ex in d['examples']:
        if ex['R1'] < ex['R0'] * (1 - tol) or ex['Rm1'] > ex['R0'] * (1 + tol):
            A = g6_to_adj(ex['g6'])
            r1, r0, rm = R_spec(A, 1), R_spec(A, 0), R_spec(A, -1)
            m1, mm = R_mp(A, 1), R_mp(A, -1)
            assert abs(float(r1) - ex['R1']) < 1e-8 and abs(float(rm) - ex['Rm1']) < 1e-8 and abs(float(r0) - ex['R0']) < 1e-8
            assert abs(float(m1) - ex['R1mp']) < 1e-8 and abs(float(mm) - ex['Rm1mp']) < 1e-8
            deg = sorted(sum(r) for r in A)
            rows.append(dict(graph6=ex['g6'], n=len(A), m=sum(deg) // 2, degrees=' '.join(map(str, deg)),
                             R_plus1=str(r1), R_0=str(r0), R_minus1=str(rm),
                             R_plus1_float=float(r1), R_0_float=float(r0), R_minus1_float=float(rm),
                             first_ineq_fails=r1 < r0, second_ineq_fails=rm > r0,
                             MP_R_plus1=str(m1), MP_R_minus1=str(mm), MP_first_fails=m1 < r0, MP_second_fails=mm > r0))
            print(ex['g6'], 'R1 =', r1, '=', float(r1), '| R0 =', r0, '=', float(r0), '| R-1 =', rm, '=', float(rm),
                  '| 1st fails:', r1 < r0, '| 2nd fails:', rm > r0, '| MP: 1st fails', m1 < r0, '2nd fails', mm > r0)
    with open(os.path.join(HERE, 'counterexamples_n9.csv'), 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
    print(len(rows), 'counterexamples on 9 vertices verified exactly')

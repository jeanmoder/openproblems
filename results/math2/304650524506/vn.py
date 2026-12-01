"""von Neumann entropy of a loopless digraph, as defined in B. Frederickson's 2020 USU honors thesis.
A[i,j]=1 iff v_i -> v_j.  L = D_out - A,  Lbar = L / tr(L),  M = (I - Lbar)^T,
H = (1/ln 2) * ( tr(M) - sum_{j>=2} tr(M^j)/(j(j-1)) )  =  sum over eigenvalues lam of Lbar of  -lam*log2(lam).
"""
import numpy as np
from math import comb, log

def Lbar(A):
    A = np.asarray(A, dtype=float)
    d = A.sum(axis=-1)
    g = d.sum(axis=-1)
    n = A.shape[-1]
    L = d[..., :, None] * np.eye(n) - A
    return L / g[..., None, None]

def H_eig(A):
    """Batch entropy via eigenvalues (principal branch), in bits."""
    lam = np.linalg.eigvals(Lbar(A))
    lam = lam.astype(complex)
    mag = np.abs(lam)
    safe = np.where(mag > 1e-13, lam, 1.0)
    terms = np.where(mag > 1e-13, -safe * np.log(safe), 0.0)
    return terms.sum(axis=-1).real / log(2)

def H_series(A, J=4000):
    """Thesis definition with the series truncated at J; returns (lower, upper) bounds in bits.
    0 <= tr(M^j) <= n, so the neglected tail lies in [0, n/J]."""
    Lb = Lbar(A)
    n = Lb.shape[-1]
    M = (np.eye(n) - Lb).T
    P = M.copy(); s = 0.0
    for j in range(2, J + 1):
        P = P @ M
        s += np.trace(P) / (j * (j - 1))
    up = (np.trace(M) - s) / log(2)
    return up - n / J / log(2), up

def dicycle(n):
    A = np.zeros((n, n), dtype=np.int64)
    for i in range(n):
        A[i, (i + 1) % n] = 1
    return A

def H_dicycle_exact_series(n, terms=200000):
    """ln2*(log2 n - H(DC_n)) = sum_{k>=1} 1/(kn(kn-1)); returns H(DC_n) in bits."""
    import mpmath as mp
    s = mp.nsum(lambda k: 1 / (k * n * (k * n - 1)), [1, mp.inf])
    return float(mp.log(n, 2) - s / mp.log(2))

def forest_coeffs(A):
    """Integer coefficients f_k (k=0..n) of det(sI + L) = sum_k f_k s^k for integer adjacency batch A (...,n,n).
    Faddeev-LeVerrier in exact int64 arithmetic applied to B = -L (charpoly of B at s is det(sI - B) = det(sI + L))."""
    A = np.asarray(A, dtype=np.int64)
    n = A.shape[-1]
    d = A.sum(axis=-1)
    I = np.eye(n, dtype=np.int64)
    B = A - d[..., :, None] * I            # B = -L
    shape = A.shape[:-2]
    c = np.zeros(shape + (n + 1,), dtype=np.int64)
    c[..., n] = 1
    Mk = np.broadcast_to(I, A.shape).copy()
    for k in range(1, n + 1):
        BM = np.matmul(B, Mk)
        tr = np.trace(BM, axis1=-2, axis2=-1)
        ck = -tr // k
        assert np.all(ck * k == -tr)
        c[..., n - k] = ck
        Mk = BM + ck[..., None, None] * I
    return c

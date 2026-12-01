"""Quotients of q-binomial coefficients (Gatzweiler & Krattenthaler, arXiv:2502.06032).

For 1 <= l < k <= n/2:
   Q_{n,k,l}(q) = [n choose k]_q / [n choose l]_q
               = prod_{i=n-k+1}^{n-l} (1-q^i) / prod_{j=l+1}^{k} (1-q^j).
Conjecture 1: if Q is a polynomial then all its coefficients are >= 0.

Polynomiality.  1-q^m = prod_{d|m} Phi_d(q), the Phi_d are irreducible and
pairwise coprime, so Q is a polynomial iff for every d >= 2
   #{i in (n-k, n-l] : d | i}  >=  #{j in (l, k] : d | j}.           (*)
(d = 1 cancels: both intervals have k-l elements.)  Only d <= k matter.
"""
import numpy as np


def polynomial_ls(n, k):
    """All l in [1, k-1] such that Q_{n,k,l} is a polynomial (numpy, exact)."""
    if k < 2:
        return np.zeros(0, dtype=np.int64)
    l = np.arange(1, k, dtype=np.int64)[None, :]
    d = np.arange(2, k + 1, dtype=np.int64)[:, None]
    num = (n - l) // d - (n - k) // d
    den = k // d - l // d
    ok = (num >= den).all(axis=0)
    return np.flatnonzero(ok) + 1


def is_polynomial(n, k, l):
    """Scalar version of (*), pure Python (used as an independent check)."""
    for d in range(2, k + 1):
        if (n - l) // d - (n - k) // d < k // d - l // d:
            return False
    return True


def quotient_half(n, k, l):
    """Coefficients c_0..c_H (H = floor(D/2), D = (k-l)(n-k-l) = deg Q) of the
    power series prod(1-q^i)/prod(1-q^j), as a numpy object array of Python
    ints.  If Q is a polynomial these are its coefficients of degree <= D/2;
    Q is then palindromic (a product of cyclotomic polynomials Phi_d, d >= 2),
    so they determine Q."""
    D = (k - l) * (n - k - l)
    H = D // 2
    c = np.zeros(H + 1, dtype=object)
    c[0] = 1
    for i in range(n - k + 1, n - l + 1):          # multiply by (1 - q^i)
        if i <= H:
            c[i:] = c[i:] - c[:-i]
    for j in range(l + 1, k + 1):                  # divide by (1 - q^j): c[m] += c[m-j]
        if j <= H:
            m = len(c)
            pad = (-m) % j
            a = np.concatenate([c, np.zeros(pad, dtype=object)]).reshape(-1, j)
            a = np.add.accumulate(a, axis=0)
            c = a.reshape(-1)[:m]
    return c, D


def min_coefficient(n, k, l):
    c, D = quotient_half(n, k, l)
    return min(c), D


def quotient_full_slow(n, k, l):
    """Independent slow method: full-length exact polynomial arithmetic with
    Python lists: build numerator and denominator products completely, then do
    exact long division and check that the remainder is zero."""
    num = [1]
    for i in range(n - k + 1, n - l + 1):
        new = num + [0] * i
        for t, v in enumerate(num):
            new[t + i] -= v
        num = new
    den = [1]
    for j in range(l + 1, k + 1):
        new = den + [0] * j
        for t, v in enumerate(den):
            new[t + j] -= v
        den = new
    # long division of num by den (den has constant term 1): power-series style
    D = len(num) - len(den)
    q = [0] * (D + 1)
    rem = num[:]
    for t in range(D + 1):
        q[t] = rem[t]
        if q[t]:
            for s, dv in enumerate(den):
                rem[t + s] -= q[t] * dv
    assert all(v == 0 for v in rem), "not a polynomial"
    return q

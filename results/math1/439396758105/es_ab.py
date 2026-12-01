#!/usr/bin/env python3
"""Type A / Type B congruence cover of the primes.

Source: M. A. Lopez, "A Complete Congruence System for the Erdos-Straus
Conjecture", arXiv:2404.01508v3, Conjecture 1:

    for every prime p there are positive integers d, n with
        p = -4d (mod 4dn-1)      ("Type A", Theorem 7 of the paper)   or
        p = -n  (mod 4dn-1)      ("Type B", Theorem 4 of the paper).

This module contains
  * exhaustive, provably complete decision procedures for one integer a
    (has_type_A, has_type_B) together with a naive brute force used to test them;
  * a bulk sieve over all primes in an interval (cover_segment).

Completeness of the exhaustive searches (a >= 2 an integer):

Type B.  (4dn-1) | (a+n).  Put q = (a+n)/(4dn-1) >= 1.  Then
    a + q = n(4dq-1),
so the roles of n and q are symmetric and we may assume n <= q.  Then
a + n = q(4dn-1) >= n(4n-1), i.e. 4n^2 - 2n <= a.  For each such n we need a
positive divisor M of a+n with M = -1 (mod 4n); then d = (M+1)/(4n).

Type A.  (4dn-1) | (a+4d).  Put M = 4dn-1 and q = (a+4d)/M >= 1.  Since
4d <= M+1 we get qM <= a+M+1, so M(q-1) <= a+1.  Hence either q <= Q, or
M <= (a+1)/Q.
  - q <= Q:   a + q = 4d(qn-1); so 4 | a+q and K=(a+q)/4 must have a positive
              divisor D = qn-1, i.e. D = -1 (mod q), D >= 1 (then n=(D+1)/q>=1,
              d = K/D).
  - M <= (a+1)/Q: loop over all pairs (d,n) with 4dn-1 <= (a+1)/Q.
"""
import math
import sys
import numpy as np


# ----------------------------------------------------------------------------
# elementary helpers
# ----------------------------------------------------------------------------
def small_primes(n):
    s = np.ones(n + 1, dtype=bool)
    s[:2] = False
    for i in range(2, int(n ** 0.5) + 1):
        if s[i]:
            s[i * i::i] = False
    return np.nonzero(s)[0]


def primes_in(lo, hi, sp):
    """all primes in [lo, hi) ; sp = primes up to sqrt(hi)."""
    seg = np.ones(hi - lo, dtype=bool)
    for q in sp:
        q = int(q)
        if q * q >= hi:
            break
        start = max(q * q, ((lo + q - 1) // q) * q)
        seg[start - lo::q] = False
    if lo <= 1:
        seg[:max(0, 2 - lo)] = False
    return np.nonzero(seg)[0].astype(np.int64) + lo


def divisors_of(n):
    """all positive divisors of n >= 1 by trial division (n up to ~1e13 is fine)."""
    fac = []
    m = n
    p = 2
    while p * p <= m:
        if m % p == 0:
            e = 0
            while m % p == 0:
                m //= p
                e += 1
            fac.append((p, e))
        p += 1 if p == 2 else 2
    if m > 1:
        fac.append((m, 1))
    divs = [1]
    for p, e in fac:
        divs = [x * p ** k for x in divs for k in range(e + 1)]
    return divs


def divisors_from_factorisation(fac):
    divs = [1]
    for p, e in fac:
        divs = [x * p ** k for x in divs for k in range(e + 1)]
    return divs


def factor_interval(lo, length, sp):
    """factorisations of lo, lo+1, ..., lo+length-1 (lists of (p,e)); sp must
    contain all primes up to sqrt(lo+length)."""
    rem = [lo + i for i in range(length)]
    facs = [[] for _ in range(length)]
    hi = lo + length
    for q in sp:
        q = int(q)
        if q * q >= hi:
            break
        start = ((lo + q - 1) // q) * q
        for x in range(start, hi, q):
            i = x - lo
            e = 0
            while rem[i] % q == 0:
                rem[i] //= q
                e += 1
            facs[i].append((q, e))
    for i in range(length):
        if rem[i] > 1:
            facs[i].append((rem[i], 1))
    return facs


# ----------------------------------------------------------------------------
# exhaustive single-number searches
# ----------------------------------------------------------------------------
def has_type_B(a, sp=None, all_solutions=False):
    """Return (d, n) with (4dn-1) | (a+n), or None if (provably) none exists.
    With all_solutions=True return the list of all (d, n) with n <= q
    (q = (a+n)/(4dn-1)); every solution is one of these or its mirror
    (d, q)."""
    nmax = (1 + math.isqrt(1 + 4 * a)) // 4 + 1
    sols = []
    if sp is not None:
        facs = factor_interval(a + 1, nmax, sp)
    for n in range(1, nmax + 1):
        if 4 * n * n - 2 * n > a:
            break
        if sp is not None:
            divs = divisors_from_factorisation(facs[n - 1])
        else:
            divs = divisors_of(a + n)
        for M in divs:
            if (M + 1) % (4 * n) == 0:
                d = (M + 1) // (4 * n)
                q = (a + n) // M
                if all_solutions:
                    if n <= q:
                        sols.append((d, n))
                else:
                    return (d, n)
    return sols if all_solutions else None


def has_type_A(a, sp=None, all_solutions=False):
    """Return (d, n) with (4dn-1) | (a+4d), or None if (provably) none exists."""
    Q = max(2, math.isqrt(a) + 1)
    sols = set()
    # part 1: quotient q <= Q
    if sp is not None:
        facs = factor_interval(a + 1, Q, sp)
    for q in range(1, Q + 1):
        if (a + q) % 4:
            continue
        K = (a + q) // 4
        if sp is not None:
            # divisors of K = (a+q)/4 from the factorisation of a+q
            fac = []
            for (p, e) in facs[q - 1]:
                if p == 2:
                    if e - 2 > 0:
                        fac.append((2, e - 2))
                else:
                    fac.append((p, e))
            divs = divisors_from_factorisation(fac)
        else:
            divs = divisors_of(K)
        for D in divs:
            if (D + 1) % q == 0:
                n = (D + 1) // q
                d = K // D
                assert (a + 4 * d) % (4 * d * n - 1) == 0
                if all_solutions:
                    sols.add((d, n))
                else:
                    return (d, n)
    # part 2: modulus M = 4dn-1 <= (a+1)/Q
    Mmax = (a + 1) // Q
    d = 1
    while 4 * d - 1 <= Mmax:
        n = 1
        while 4 * d * n - 1 <= Mmax:
            if (a + 4 * d) % (4 * d * n - 1) == 0:
                if all_solutions:
                    sols.add((d, n))
                else:
                    return (d, n)
            n += 1
        d += 1
    return sorted(sols) if all_solutions else None


def brute_A(a):
    """all (d,n) with (4dn-1) | (a+4d): naive loop (4dn-1 <= a+4d forces
    n <= (a+4d+1)/(4d), and d <= a suffices because 4dn-1 <= a+4d with n>=2
    gives d <= (a+1)/4, while n = 1 needs (4d-1) | (a+4d) = (4d-1)+(a+1), i.e.
    (4d-1) | (a+1), so d <= (a+2)/4)."""
    out = []
    for d in range(1, a + 2):
        n = 1
        while 4 * d * n - 1 <= a + 4 * d:
            if (a + 4 * d) % (4 * d * n - 1) == 0:
                out.append((d, n))
            n += 1
    return out


def brute_B(a):
    """all (d,n) with (4dn-1) | (a+n): naive loop (4dn-1 <= a+n)."""
    out = []
    for n in range(1, a + 2):
        d = 1
        while 4 * d * n - 1 <= a + n:
            if (a + n) % (4 * d * n - 1) == 0:
                out.append((d, n))
            d += 1
    return out


# ----------------------------------------------------------------------------
# bulk sieve
# ----------------------------------------------------------------------------
def residue_table(K):
    """for N = 1..K (N = d*n), modulus M = 4N-1 and the list of residues
    r such that p = r (mod M) gives a Type A or Type B cover with dn = N."""
    table = []
    for N in range(1, K + 1):
        M = 4 * N - 1
        res = set()
        for n in range(1, int(N ** 0.5) + 1):
            if N % n == 0:
                for x in (n, N // n):
                    res.add((-x) % M)        # Type B with n = x, d = N/x
                    res.add((-4 * x) % M)    # Type A with d = x, n = N/x
        table.append((M, sorted(res)))
    return table


def cover_segment(P, table, record=None):
    """remove from the array P every prime covered by a modulus in table;
    return the survivors.  If record is a dict, store for each threshold the
    number of survivors."""
    for (M, res) in table:
        if P.size == 0:
            break
        r = P % M
        if M <= 200000:
            lut = np.zeros(M, dtype=bool)
            lut[res] = True
            cov = lut[r]
        else:
            cov = np.isin(r, np.array(res, dtype=np.int64))
        if cov.any():
            P = P[~cov]
    return P


def first_cover(p, Kmax):
    """smallest N = d*n <= Kmax giving a cover of p; returns (N, type, d, n)."""
    for N in range(1, Kmax + 1):
        M = 4 * N - 1
        for n in range(1, int(N ** 0.5) + 1):
            if N % n == 0:
                for x in (n, N // n):
                    if (p + x) % M == 0:
                        return (N, 'B', N // x, x)
                    if (p + 4 * x) % M == 0:
                        return (N, 'A', x, N // x)
    return None


if __name__ == '__main__':
    # tiny self-test
    for a in range(2, 400):
        A1 = sorted(brute_A(a)); A2 = has_type_A(a, all_solutions=True)
        assert A1 == A2, (a, A1, A2)
        B1 = brute_B(a); B2 = has_type_B(a, all_solutions=True)
        # every brute solution is in B2 or is the mirror of one
        full = set(B2)
        for (d, n) in B2:
            q = (a + n) // (4 * d * n - 1)
            full.add((d, q))
        assert set(B1) == full, (a, B1, B2)
    print('self-test ok')

#!/usr/bin/env python3
"""Pentagonal numbers that are products of two pentagonal numbers.

Source: F. Wu, D. Chen, "The Decomposition of Pentagonal Numbers",
Trans. Comput. Appl. Math. 4 (2024) 113-118, doi 10.23977/tracam.2024.040115.
P(n) = n(3n-1)/2.  Conjecture: there are no positive integers x, y, z, u, v
with y, z, u, v > 1, {y, z} != {u, v} and P(x) = P(y)P(z) = P(u)P(v).

Method.  24 P(n) + 1 = (6n-1)^2.  For fixed y put D = P(y); then
        P(x) = P(y) P(z)   <=>   X^2 - D Z^2 = 1 - D,   X = 6x-1, Z = 6z-1.
All positive integer solutions (X, Z) of this Pell-type equation with
Z <= ZMAX are found as follows (D not a square):

  * if g = gcd(X, Z) then g^2 | D-1 and (X/g, Z/g) is a primitive solution of
        x^2 - D z^2 = m,   m = -(D-1)/g^2 < 0;
  * for a primitive solution put Q0 = |m|; gcd(z, Q0) = 1, so
        r = -x z^{-1} mod Q0   (0 <= r < Q0)   satisfies r^2 = D = 1 (mod Q0),
    A = (x + r z)/Q0 is an integer prime to z, and with w = (r + sqrt D)/Q0
        |A/z - w| = |x - z sqrt D| / (Q0 z) = 1 / (z (x + z sqrt D)) < 1/(2 z^2)
    because sqrt D > 2.  By Legendre's theorem A/z is a convergent of the
    continued fraction of w.
  So: for every g with g^2 | D-1, every square root r of 1 modulo Q0, expand
  w = (r + sqrt D)/Q0 (exact integer "PQa" recurrences), and for every
  convergent A_i/B_i with B_i <= ZMAX/g test x = Q0 A_i - r B_i, z = B_i.

D a perfect square (y = 81, 7921, ...): X^2 - s^2 Z^2 = 1 - s^2 factors as
(sZ - X)(sZ + X) = s^2 - 1 and is solved by listing divisors.

A completely independent brute force (brute_pairs) is provided for testing.
"""
import sys
from math import isqrt


def P(n):
    return n * (3 * n - 1) // 2


def pent_index(N):
    """n >= 1 with P(n) = N, or 0."""
    s = 24 * N + 1
    r = isqrt(s)
    if r * r != s or r % 6 != 5:
        return 0
    return (r + 1) // 6


def factorize(n):
    f = {}
    p = 2
    while p * p <= n:
        while n % p == 0:
            f[p] = f.get(p, 0) + 1
            n //= p
        p += 1 if p == 2 else 2
    if n > 1:
        f[n] = f.get(n, 0) + 1
    return f


def merge(f1, f2):
    f = dict(f1)
    for p, e in f2.items():
        f[p] = f.get(p, 0) + e
    return f


def sqrt1_roots(fac):
    """all r in [0, Q) with r^2 = 1 (mod Q), Q = prod p^e."""
    roots, mod = [0], 1
    for p, e in fac.items():
        pe = p ** e
        if p == 2:
            if e == 1:
                rs = [1]
            elif e == 2:
                rs = [1, 3]
            else:
                rs = [1, pe - 1, pe // 2 - 1, pe // 2 + 1]
        else:
            rs = [1, pe - 1]
        inv = pow(mod, -1, pe)
        new = []
        for r in roots:
            for s in rs:
                t = (s - r) * inv % pe
                new.append(r + mod * t)
        roots, mod = new, mod * pe
    return roots


def square_divisors(fac):
    """all (g, factorisation of n/g^2) with g^2 | n."""
    out = [(1, dict(fac))]
    for p, e in fac.items():
        new = []
        for g, f in out:
            for k in range(e // 2 + 1):
                ff = dict(f)
                ff[p] = e - 2 * k
                if ff[p] == 0:
                    del ff[p]
                new.append((g * p ** k, ff))
        out = new
    return out


def pell_solutions(D, facN, zmax):
    """all (X, Z), X > 0, 1 <= Z <= zmax, with X^2 - D Z^2 = 1 - D.
    D non-square >= 5; facN = factorisation of D-1."""
    sqD = isqrt(D)
    assert sqD * sqD != D and D >= 5
    sols = set()
    for g, fac in square_divisors(facN):
        Q0 = 1
        for p, e in fac.items():
            Q0 *= p ** e
        m = -Q0
        zlim = zmax // g
        for r in sqrt1_roots(fac):
            Pq, Q = r, Q0
            A2, A1, B2, B1 = 0, 1, 1, 0
            while True:
                if Q > 0:
                    a = (Pq + sqD) // Q
                else:
                    a = -((Pq + sqD) // (-Q) + 1)
                A = a * A1 + A2
                B = a * B1 + B2
                if B > zlim:
                    break
                x = Q0 * A - r * B
                if B > 0 and x * x - D * B * B == m:
                    sols.add((abs(x) * g, B * g))
                A2, A1, B2, B1 = A1, A, B1, B
                Pq = a * Q - Pq
                Q = (D - Pq * Pq) // Q
    return sols


def square_case(s, zmax):
    """all (X, Z) with X^2 - s^2 Z^2 = 1 - s^2, X > 0, 1 <= Z <= zmax."""
    n = s * s - 1
    sols = set()
    d = 1
    while d * d <= n:
        if n % d == 0:
            u, v = d, n // d            # u = sZ - X, v = sZ + X
            if (u + v) % (2 * s) == 0 and (v - u) % 2 == 0:
                Z = (u + v) // (2 * s)
                X = (v - u) // 2
                if X > 0 and 1 <= Z <= zmax:
                    sols.add((X, Z))
        d += 1
    return sols


def products_with_small_factor(y, zmax_index):
    """all (z, x) with z >= 2, z <= zmax_index and P(x) = P(y) P(z)."""
    D = P(y)
    Zmax = 6 * zmax_index - 1
    s = isqrt(D)
    if s * s == D:
        sols = square_case(s, Zmax)
    else:
        # D - 1 = (3y+2)(y-1)/2
        f = merge(factorize(3 * y + 2), factorize(y - 1))
        f[2] -= 1
        if f[2] == 0:
            del f[2]
        sols = pell_solutions(D, f, Zmax)
    out = []
    for X, Z in sols:
        if X % 6 == 5 and Z % 6 == 5:
            x, z = (X + 1) // 6, (Z + 1) // 6
            if z >= 2:
                assert P(x) == D * P(z)
                out.append((z, x))
    return sorted(out)


def brute_pairs(ymax, zmax):
    """all (y, z, x), 2 <= y <= ymax, y <= z <= zmax, P(x) = P(y)P(z):
    direct test of every pair."""
    out = []
    for y in range(2, ymax + 1):
        Py = P(y)
        for z in range(y, zmax + 1):
            x = pent_index(Py * P(z))
            if x:
                out.append((y, z, x))
    return out


if __name__ == '__main__':
    # usage: pent.py YLO YHI EXP OUT   (z index up to 10**EXP)
    ylo, yhi, ex, outp = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    zmax = 10 ** ex
    n = 0
    with open(outp, 'w') as fh:
        for y in range(max(2, ylo), yhi + 1):
            for z, x in products_with_small_factor(y, zmax):
                if z >= y:
                    fh.write(f'{y},{z},{x}\n')
                    n += 1
            if y % 5000 == 0:
                print('y', y, 'triples', n, flush=True)
    print('done', ylo, yhi, 'triples', n)

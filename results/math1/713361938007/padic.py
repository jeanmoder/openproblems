#!/usr/bin/env python3
"""p-adic side of the second iterated harmonic numbers h_2(n) = sum 1/(k H_k).

Lemma A (RESULT.md): for an odd prime p and p-1 <= n <= 2p-1 the number
h_2(n) - h_2(p-1) is p-integral.  Hence, if

    (S_p)    v_p( h_2(p-1) ) < 0,

then h_2(n) is not an integer for any n in [p-1, 2p-1].  By Bertrand's
postulate every n >= 2 lies in such an interval, so "(S_p) for every odd prime
p" would imply Conjecture 3 of the paper for j = 2.

This script computes v_p(h_2(p-1)) exactly for all odd primes p < PMAX:
only the k < p with p | numerator(H_k) contribute a negative valuation, so
    h_2(p-1) = sum_{k in J} 1/(k H_k)  +  (p-integral),   J = {k < p : p | num H_k},
and the sum over J is evaluated in Z/p^E.

usage: padic.py PMAX [out.csv]
"""
import sys


def primes_upto(n):
    s = bytearray([1]) * (n + 1)
    s[0:2] = b'\x00\x00'
    for i in range(2, int(n ** 0.5) + 1):
        if s[i]:
            s[i * i::i] = bytearray(len(s[i * i::i]))
    return [i for i in range(n + 1) if s[i]]


def valuation_h2(p, E=8):
    """returns (v, J) with v = v_p(h_2(p-1)) if it is negative, else v = 0
    meaning 'p-integral' (valuation >= 0); J = [(k, v_p(H_k))...]."""
    mod = p ** E
    s = 0
    J = []
    for k in range(1, p):
        s = (s + pow(k, -1, mod)) % mod
        if s % p == 0:
            if s == 0:
                raise ValueError('increase E')
            e = 0
            u = s
            while u % p == 0:
                u //= p
                e += 1
            J.append((k, e, u))
    if not J:
        return 0, []
    emax = max(e for _, e, _ in J)
    assert 2 * emax <= E
    pm = p ** emax
    N = 0
    for k, e, u in J:
        w = pow(k * u, -1, pm)             # (k u)^-1 to precision p^emax (u is known mod p^(E-e))
        N = (N + w * p ** (emax - e)) % pm
    if N == 0:
        return 0, [(k, e) for k, e, _ in J]
    vN = 0
    while N % p == 0:
        N //= p
        vN += 1
    return vN - emax, [(k, e) for k, e, _ in J]


def valuation_h2_bruteforce(p):
    """same quantity from exact rational arithmetic (small p only)."""
    from fractions import Fraction
    H = Fraction(0)
    h2 = Fraction(0)
    for k in range(1, p):
        H += Fraction(1, k)
        h2 += 1 / (k * H)
    den = h2.denominator
    v = 0
    while den % p == 0:
        den //= p
        v += 1
    return -v


if __name__ == '__main__':
    PMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 3000
    out = sys.argv[2] if len(sys.argv) > 2 else None
    rows = []
    bad = []
    for p in primes_upto(PMAX - 1):
        if p == 2:
            continue
        v, J = valuation_h2(p)
        rows.append((p, v, ' '.join(f'{k}:{e}' for k, e in J)))
        if v >= 0:
            bad.append(p)
    print('odd primes below', PMAX, ':', len(rows))
    print('primes with v_p(h_2(p-1)) >= 0 (S_p fails):', bad)
    from collections import Counter
    print('distribution of v_p(h_2(p-1)):', sorted(Counter(v for _, v, _ in rows).items()))
    print('primes with |J| > 1 (some k < p-1 with p | num H_k):', sum(1 for r in rows if len(r[2].split()) > 1))
    if out:
        with open(out, 'w') as fh:
            fh.write('p,v_p(h2(p-1)),J as k:v_p(H_k)\n')
            for r in rows:
                fh.write('%d,%d,%s\n' % r)

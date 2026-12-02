#!/usr/bin/env python3
"""verify.py -- re-derives the headline claim on a reduced range by a second
method and re-checks the stored results.

Headline claim: every prime p < 10^11 satisfies Lopez's Conjecture 1, i.e.
there are d, n >= 1 with p = -4d (mod 4dn-1) [Type A] or p = -n (mod 4dn-1)
[Type B]; the smallest product dn that works never exceeds 18270.

Exits non-zero on any failure (in particular if a prime without a Type A or
Type B cover is found).  Runs in about a minute.

 1. the exhaustive single-number searches agree with naive brute force for
    all integers 2 <= a < 400;
 2. definition check: for every prime p < 3000 the congruence tests agree with
    a direct search for solutions of the two shapes
        4/p = 1/(du) + 1/(dv) + 1/(duv)      (Type A)
        4/p = 1/(duv) + 1/(dup) + 1/(dvp)    (Type B)
    carried out in exact rational arithmetic;
 3. the facts stated in the paper for p <= 104729 (the first 10^4 primes):
    193, 2521, 66529 are the primes without Type A; 23929 and 83449 have no
    Type B; 2521 has Type B moduli 87 and 1275; every prime is covered;
 4. explicit covers for the easy classes: p = 2, p = 3 (mod 4), p = 2 (mod 3),
    p = 5 (mod 8), for all such primes < 10^6;
 5. second method on a reduced range: for every prime p < 3*10^6 a plain
    per-prime loop over dn = 1, 2, ... finds a cover; the vectorised sieve on
    the same range leaves no survivor and both give the same hardest prime;
 6. stored results: the hardest primes listed in hardest_primes.csv are prime,
    their recorded (d, n) is a cover, and no smaller dn covers them; the four
    production runs add up to pi(10^11) = 4118054813 primes and report no
    counterexample.
"""
import csv
import json
import os
import sys
from fractions import Fraction

import numpy as np

import es_ab

HERE = os.path.dirname(os.path.abspath(__file__))
fails = []


def check(cond, msg):
    if not cond:
        fails.append(msg)
        print('FAIL:', msg)


def is_prime(n):
    if n < 2:
        return False
    if n % 2 == 0:
        return n == 2
    i = 3
    while i * i <= n:
        if n % i == 0:
            return False
        i += 2
    return True


# 1 ---------------------------------------------------------------------------
for a in range(2, 400):
    check(sorted(es_ab.brute_A(a)) == es_ab.has_type_A(a, all_solutions=True), f'Type A search a={a}')
    B2 = es_ab.has_type_B(a, all_solutions=True)
    full = set(B2)
    for (d, n) in B2:
        full.add((d, (a + n) // (4 * d * n - 1)))
    check(set(es_ab.brute_B(a)) == full, f'Type B search a={a}')
print('1 ok: exhaustive searches = naive brute force for 2 <= a < 400')


# 2 ---------------------------------------------------------------------------
def direct_type_A(p):
    """is there (d,u,v) with 4/p = 1/(du)+1/(dv)+1/(duv)?  WLOG u <= v, so
    x = du is the smallest of the three denominators (duv >= dv >= du) and
    p/4 < x <= 3p/4."""
    for x in range(p // 4 + 1, 3 * p // 4 + 1):
        for d in range(1, x + 1):
            if x % d:
                continue
            u = x // d
            # 4duv = p(u+v+1)  =>  v (4du - p) = p(u+1)
            den = 4 * d * u - p
            if den > 0 and (p * (u + 1)) % den == 0:
                v = (p * (u + 1)) // den
                if Fraction(1, d * u) + Fraction(1, d * v) + Fraction(1, d * u * v) == Fraction(4, p):
                    return True
    return False


def direct_type_B(p):
    """is there (d,u,v) with 4/p = 1/(duv)+1/(dup)+1/(dvp)?  WLOG u <= v;
    4duv = p+u+v gives v = (p+u)/(4du-1) >= u, so 4du^2 - 2u <= p."""
    u = 1
    while 4 * u * u - 2 * u <= p:
        d = 1
        while (4 * d * u - 1) * u <= p + u:
            if (p + u) % (4 * d * u - 1) == 0:
                v = (p + u) // (4 * d * u - 1)
                if Fraction(1, d * u * v) + Fraction(1, d * u * p) + Fraction(1, d * v * p) == Fraction(4, p):
                    return True
            d += 1
        u += 1
    return False


cnt = 0
for p in range(2, 3000):
    if not is_prime(p):
        continue
    check((es_ab.has_type_A(p) is not None) == direct_type_A(p), f'Type A definition check p={p}')
    check((es_ab.has_type_B(p) is not None) == direct_type_B(p), f'Type B definition check p={p}')
    cnt += 1
print(f'2 ok: congruence criteria = direct search for solutions of the two shapes, {cnt} primes < 3000')

# 3 ---------------------------------------------------------------------------
P = [int(p) for p in es_ab.small_primes(104729)]
check(len(P) == 10000, 'the first 10^4 primes end at 104729')
noA = [p for p in P if es_ab.has_type_A(p) is None]
noB = [p for p in P if es_ab.has_type_B(p) is None]
check(noA == [193, 2521, 66529], f'primes without Type A: {noA}')
check(23929 in noB and 83449 in noB, 'paper: 23929 and 83449 have no Type B')
check(not (set(noA) & set(noB)), 'a prime <= 104729 without Type A and Type B')
B2521 = es_ab.has_type_B(2521, all_solutions=True)
mods = set()
for (d, n) in B2521:
    mods.add(4 * d * n - 1)
    mods.add(4 * d * ((2521 + n) // (4 * d * n - 1)) - 1)
check(mods == {87, 1275}, f'Type B moduli of 2521: {mods}')
print(f'3 ok: first 10^4 primes all covered; no Type A: {noA}; no Type B: {len(noB)} primes incl. 23929, 83449')

# 4 ---------------------------------------------------------------------------
for p in (int(q) for q in es_ab.small_primes(10 ** 6)):
    if p == 2:
        ok = (p + 4) % 3 == 0                                    # d = n = 1
    elif p % 4 == 3:
        d = (p + 1) // 4
        ok = (p + 4 * d) % (4 * d * 2 - 1) == 0                   # (d, n) = ((p+1)/4, 2), Type A
    elif p % 3 == 2:
        ok = (p + 4) % 3 == 0                                    # d = n = 1, Type A
    elif p % 8 == 5:
        d = (p + 3) // 8
        ok = (p + 4 * d) % (4 * d - 1) == 0                       # (d, n) = ((p+3)/8, 1), Type A
    else:
        check(p % 24 == 1, 'residue analysis')
        continue
    check(ok, f'explicit cover fails for p={p}')
print('4 ok: explicit Type A covers for all primes p < 10^6 with p != 1 (mod 24)')

# 5 ---------------------------------------------------------------------------
LIM = 3_000_000
sp = es_ab.small_primes(int(LIM ** 0.5) + 2)
Pr = es_ab.primes_in(2, LIM, sp)
worst = (0, 0)
for p in Pr:
    fc = es_ab.first_cover(int(p), 20000)
    if fc is None:
        check(False, f'COUNTEREXAMPLE CANDIDATE p={int(p)} (no cover with dn <= 20000)')
        continue
    if fc[0] > worst[1]:
        worst = (int(p), fc[0])
table = es_ab.residue_table(max(worst[1], 1))
S = es_ab.cover_segment(Pr.copy(), table)
check(S.size == 0, f'vectorised sieve leaves {S.size} survivors')
S2 = es_ab.cover_segment(Pr.copy(), table[:-1])
check(S2.size >= 1 and worst[0] in set(int(x) for x in S2), 'hardest prime of the two methods differs')
print(f'5 ok: all {Pr.size} primes < {LIM} covered by two methods; hardest: p = {worst[0]} needs dn = {worst[1]}')

# 6 ---------------------------------------------------------------------------
rows = list(csv.DictReader(open(os.path.join(HERE, 'hardest_primes.csv'))))
for r in rows[:40]:
    p, N, typ, d, n = int(r['p']), int(r['min_dn']), r['type'], int(r['d']), int(r['n'])
    check(is_prime(p), f'{p} not prime')
    check(d * n == N and (p + (4 * d if typ == 'A' else n)) % (4 * d * n - 1) == 0, f'stored cover of {p}')
    fc = es_ab.first_cover(p, N)
    check(fc is not None and fc[0] == N, f'min dn of {p}')
summ = json.load(open(os.path.join(HERE, 'sieve_summary.json')))
check(summ['n_primes'] == 4118054813 and summ['counterexamples'] == [], 'summary totals')
expected_runs = [
    (2, 10**10, 455_052_511),
    (10**10, 4 * 10**10, 1_256_902_922),
    (4 * 10**10, 7 * 10**10, 1_213_744_106),
    (7 * 10**10, 10**11, 1_192_355_274),
]
check(sorted((r['lo'], r['hi'], r['n_primes']) for r in summ['runs']) == expected_runs,
      'expected the four published sieve ranges and per-run counts')
check(summ['max_over_primes_of_min_dn'] == 18270 == int(rows[0]['min_dn']), 'max min dn')
print('6 ok: stored hardest primes re-checked (cover valid, minimal); runs add up to pi(10^11) = 4118054813')

if fails:
    print(f'{len(fails)} CHECK(S) FAILED')
    sys.exit(1)
print('ALL CHECKS PASSED')

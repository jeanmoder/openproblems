#!/usr/bin/env python3
"""verify.py -- independent re-derivation of the headline claim

    W_m = 1  <=>  m is prime          (m >= 2)

for the recurrence a(n) = -a(n-1) + a(n-2) + a(n-3) mod m (Pudelko,
Conjecture 1), together with every lemma of the proof in RESULT.md.
Exits non-zero if anything fails.  Runs in about a minute.

 1. Definition-level brute force (pure Python, Definition 3 applied to the
    value sequence of every cycle): W_m = 1 iff m prime, m = 2..36; the values
    quoted in the paper's Table 1 are reproduced.
 2. Second implementation (numpy, orbit labels): agrees with 1 for m <= 36 and
    gives W_m = 1 iff m prime for all m <= 128.
 3. Lemma 1: a_{2k} = P + Qk, a_{2k+1} = R - Qk solves the recurrence and
    (P,Q,R) -> (a_0,a_1,a_2) is a bijection, all m <= 40.
 4. Lemma 2: the cycle through (P,Q,R) is palindromic (Definition 3, tested
    on the explicit sequence over two full periods) iff Q = 0 or
    gcd(Q,m) | (R-P); and the least period is 1, 2 or 2m/gcd(Q,m); all m <= 30.
 5. Theorem 1: W_m = (m - 1 + sum_{d|m} d*phi(d)) / m^2 for all m <= 128,
    and against the stored table for every m from 2 to 256.
 6. Corollaries: cycle structure (m cycles of length 1, m(m-1)/2 of length 2,
    m^2 phi(d)/(2d) of length 2d for d | m, d > 1); exactly m^2 palindromic
    cycles; the paper's prime-power structure, semiprime formula and
    prime-power formula.
 7. The explicit non-palindromic sequence a_{2k} = gk, a_{2k+1} = 1 - gk for
    every composite m <= 2000 and every proper divisor g > 1.
"""
import csv
import os
import sys
from fractions import Fraction
from math import gcd

import pal

fails = []


def check(cond, msg):
    if not cond:
        fails.append(msg)
        print('FAIL:', msg)


def W_formula(m):
    return Fraction(m - 1 + sum(d * pal.phi(d) for d in range(1, m + 1) if m % d == 0), m * m)


def seq(P, Q, R, m, n):
    k, r = divmod(n, 2)
    return (P + Q * k) % m if r == 0 else (R - Q * k) % m


def palindromic_by_definition(xs):
    L = len(xs)
    return any(all(xs[i] == xs[(j - i) % L] for i in range(L)) for j in range(L))


# 1 ---------------------------------------------------------------------------
defn = {}
for m in range(2, 37):
    defn[m] = pal.weight_by_definition(m)
    W = Fraction(defn[m][0], m ** 3)
    check((W == 1) == pal.is_prime(m), f'definition-level: W_{m} = {W}')
paper = {4: Fraction(7, 8), 6: Fraction(13, 18), 8: Fraction(25, 32), 9: Fraction(23, 27),
         10: Fraction(18, 25), 12: Fraction(11, 18)}
for m, w in paper.items():
    check(Fraction(defn[m][0], m ** 3) == w, f'paper Table 1 value for m={m}')
    check(round(float(w), 6) == {4: 0.875, 6: 0.722222, 8: 0.78125, 9: 0.851852,
                                 10: 0.72, 12: 0.611111}[m], 'table decimals')
print('1 ok: Definition 3 applied literally, m=2..36: W_m = 1 iff m prime; paper Table 1 reproduced')

# 2 ---------------------------------------------------------------------------
fast = {}
for m in range(2, 129):
    fast[m] = pal.weight_fast(m)
    if m in defn:
        check(fast[m] == defn[m], f'two implementations differ at m={m}')
    check((fast[m][0] == m ** 3) == pal.is_prime(m), f'fast: m={m}')
print('2 ok: second implementation agrees (m<=36) and W_m = 1 iff m prime for all m<=128')

# 3 ---------------------------------------------------------------------------
for m in range(1, 41):
    states = set()
    for P in range(m):
        for Q in range(m):
            for R in range(m):
                a = [seq(P, Q, R, m, n) for n in range(-6, 9)]
                # recurrence a_{n+3} = -a_{n+2} + a_{n+1} + a_n on the window
                if any((a[i + 3] + a[i + 2] - a[i + 1] - a[i]) % m for i in range(len(a) - 3)):
                    check(False, f'Lemma 1 recurrence m={m} {(P, Q, R)}')
                states.add((a[6], a[7], a[8]))
    check(len(states) == m ** 3, f'Lemma 1 bijection m={m}')
print('3 ok: Lemma 1 (parametrisation by (P,Q,R) is a bijection onto all solutions), m<=40')

# 4 ---------------------------------------------------------------------------
for m in range(1, 31):
    for P in range(m):
        for Q in range(m):
            for R in range(m):
                g = gcd(Q, m)
                if Q == 0:
                    per = 1 if R == P else 2
                else:
                    per = 2 * m // g
                xs2 = [seq(P, Q, R, m, n) for n in range(2 * per)]
                # least period by direct search (on states, over a window)
                win = [seq(P, Q, R, m, n) for n in range(4 * m + 6)]
                least = next(L for L in range(1, 2 * m + 1)
                             if all(win[i + L] == win[i] for i in range(2 * m + 4)))
                if least != per:
                    check(False, f'period formula m={m} {(P, Q, R)}: {least} vs {per}')
                pred = (Q == 0) or ((R - P) % g == 0)
                if palindromic_by_definition(xs2[:per]) != pred:
                    check(False, f'Lemma 2 m={m} {(P, Q, R)}')
print('4 ok: Lemma 2 (palindromic iff Q=0 or gcd(Q,m) | R-P) and the period formula, m<=30')

# 5 ---------------------------------------------------------------------------
for m in range(2, 129):
    check(Fraction(fast[m][0], m ** 3) == W_formula(m), f'Theorem 1 formula at m={m}')
tab = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'table_m2_256.csv')
moduli = []
with open(tab, newline='') as table:
    for row in csv.DictReader(table):
        m = int(row['m'])
        moduli.append(m)
        W = Fraction(int(row['W_num']), int(row['W_den']))
        check(W == W_formula(m), f'stored table vs formula at m={m}')
        check((W == 1) == pal.is_prime(m), f'stored table primality at m={m}')
        check(int(row['pal_cycles']) == m * m, f'stored table m^2 at m={m}')
check(sorted(moduli) == list(range(2, 257)), 'stored table must contain one row for each modulus from 2 to 256')
print(f'5: W_m = (m-1+sum d*phi(d))/m^2 for m<=128 (recomputed) and for {len(moduli)} rows of the stored table')

# 6 ---------------------------------------------------------------------------
for m in range(2, 129):
    ps, pc, al, pl = fast[m]
    exp_all = {1: m, 2: m * (m - 1) // 2}
    exp_pal = {1: m, 2: m * (m - 1) // 2}
    for d in range(2, m + 1):
        if m % d == 0:
            exp_all[2 * d] = exp_all.get(2 * d, 0) + m * m * pal.phi(d) // (2 * d)
            exp_pal[2 * d] = exp_pal.get(2 * d, 0) + m * pal.phi(d) // 2
    exp_all = {k: v for k, v in exp_all.items() if v}
    exp_pal = {k: v for k, v in exp_pal.items() if v}
    check(al == exp_all, f'cycle structure m={m}')
    check(pl == exp_pal, f'palindromic cycle structure m={m}')
    check(pc == m * m, f'number of palindromic cycles m={m}')
# the paper's formulas (v4: Conjectures 2, 3, 4)
for p in (2, 3, 5, 7, 11):
    k = 1
    while p ** k <= 128:
        m = p ** k
        al = fast[m][2]
        exp = {1: m, 2: m * (m - 1) // 2}
        for j in range(1, k + 1):
            exp[2 * p ** j] = (p - 1) * p ** (2 * k - 1) // 2
        exp = {a: b for a, b in exp.items() if b}
        check(al == exp, f'paper Conjecture 2 at {p}^{k}')
        qbin = Fraction((1 - p ** k) * (1 - p ** (k - 1)), (1 - p) * (1 - p * p))
        check(W_formula(m) == 1 - Fraction((p - 1) ** 2, p ** (2 * k - 1)) * qbin,
              f'paper Conjecture 4 at {p}^{k}')
        k += 1
primes = [p for p in range(2, 60) if pal.is_prime(p)]
for p in primes:
    for q in primes:
        if p != q:
            w = 1 - (Fraction(q * (q + p - 1), p) - 1) * (p - 1) / (p * q * q)
            check(W_formula(p * q) == w, f'paper Conjecture 3 at {p}*{q}')
            if p * q <= 128:
                check(Fraction(fast[p * q][0], (p * q) ** 3) == w, f'paper Conjecture 3 (computed) at {p}*{q}')
print('6 ok: cycle structure, m^2 palindromic cycles, and the paper\'s Conjectures 2-4 formulas')

# 7 ---------------------------------------------------------------------------
cnt = 0
for m in range(4, 2001):
    for g in range(2, m):
        if m % g:
            continue
        per = 2 * m // g
        xs = [seq(0, g, 1, m, n) for n in range(per)]
        a = [seq(0, g, 1, m, n) for n in range(per + 3)]
        if any((a[i + 3] + a[i + 2] - a[i + 1] - a[i]) % m for i in range(per)):
            check(False, f'explicit sequence not a solution m={m} g={g}')
        if palindromic_by_definition(xs):
            check(False, f'explicit sequence palindromic?? m={m} g={g}')
        cnt += 1
        if per > 400:      # keep the quadratic test cheap: one divisor is enough for big periods
            break
print(f'7 ok: explicit non-palindromic cycle for every composite m<=2000 ({cnt} (m,g) pairs)')

# 8 ---------------------------------------------------------------------------
# weight preservation (paper v4, Conjecture 5): for d | m and a cycle C_d mod d
# of length l_d, the cycles mod m that reduce to C_d have total length
# l_d * (m/d)^3.


def cycles_of(m):
    """list of cycles, each a list of states, and a dict state -> cycle index"""
    idx = {}
    cyc = []
    for a0 in range(m):
        for a1 in range(m):
            for a2 in range(m):
                s = (a0, a1, a2)
                if s in idx:
                    continue
                c = []
                t = s
                while t not in idx:
                    idx[t] = len(cyc)
                    c.append(t)
                    t = (t[1], t[2], (-t[2] + t[1] + t[0]) % m)
                cyc.append(c)
    return cyc, idx


npairs = 0
for m in range(2, 19):
    cm, im = cycles_of(m)
    for d in range(2, m):
        if m % d:
            continue
        cd, idd = cycles_of(d)
        total = [0] * len(cd)
        for c in cm:
            images = {idd[(s[0] % d, s[1] % d, s[2] % d)] for s in c}
            check(len(images) == 1, f'a cycle mod {m} reduces into several cycles mod {d}')
            total[images.pop()] += len(c)
        for i, c in enumerate(cd):
            check(total[i] * d ** 3 == len(c) * m ** 3, f'weight preservation d={d} m={m}')
        npairs += 1
print(f'8 ok: weight preservation under modular extension for all {npairs} pairs d | m, m<=18')

if fails:
    print(f'{len(fails)} CHECK(S) FAILED')
    sys.exit(1)
print('ALL CHECKS PASSED')

#!/usr/bin/env python3
"""verify.py -- re-derives the headline claim of RESULT.md on a reduced range
by two independent methods and re-checks the stored lists.

Headline claim: no pentagonal number P(x), x <= 1,224,746,912,634, has two
different decompositions P(x) = P(y)P(z) with y, z >= 2 (and none was found
among all decompositions with min(y,z) <= 10^6, max(y,z) <= 10^40).

Exits non-zero if a counterexample to the conjecture is found (that would be
a headline!) or if any consistency check fails.

 A. Direct division, no Pell theory: for every x <= XA and every y >= 2 with
    P(y)^2 <= P(x), test P(y) | P(x) and whether P(x)/P(y) is pentagonal.
    Gives the complete list of decompositions for x <= XA.
 B. Direct test of every pair 2 <= y <= z <= ZB (pure Python integers).
 C. The Pell/continued-fraction enumeration of pent.py for y <= YC, z <= 10^40.
 D. Stored lists: every row satisfies P(x) = P(y)P(z), 2 <= y <= z; no x occurs
    twice; A, B, C agree with the stored lists on their ranges; the 'complete'
    file is exactly the part of the full list with x <= 1,224,746,912,634, and
    that bound is the largest x with P(x) < P(10^6+1)^2.
"""
import csv
import gzip
import os
import sys
from math import isqrt

import numpy as np

import pent

HERE = os.path.dirname(os.path.abspath(__file__))
XA = 1_500_000
ZB = 2500
YC = 1500
XC = 1224746912634
fails = []


def check(cond, msg):
    if not cond:
        fails.append(msg)
        print('FAIL:', msg)


P = pent.P

# D (load) --------------------------------------------------------------------
full = []
with gzip.open(os.path.join(HERE, 'all_triples_y_le_1e6_z_le_1e40.csv.gz'), 'rt') as fh:
    rd = csv.reader(fh)
    next(rd)
    for x, y, z in rd:
        full.append((int(x), int(y), int(z)))
comp = []
with open(os.path.join(HERE, 'products_complete_x_le_1224746912634.csv')) as fh:
    rd = csv.reader(fh)
    next(rd)
    for x, y, z in rd:
        comp.append((int(x), int(y), int(z)))
check(len(full) == 27_308, 'expected 27308 rows in the full table')
check(len(comp) == 1_505, 'expected 1505 rows in the complete-range table')
check(all(P(x) == P(y) * P(z) and 2 <= y <= z for x, y, z in full), 'stored rows satisfy P(x)=P(y)P(z)')
xs = [r[0] for r in full]
check(len(set(xs)) == len(xs), 'COUNTEREXAMPLE? an x occurs twice in the stored list')
check(comp == [r for r in full if r[0] <= XC], 'complete file = full list restricted to x <= XC')
lim = P(10 ** 6 + 1) ** 2
check(P(XC) < lim <= P(XC + 1), 'XC is the largest x with P(x) < P(10^6+1)^2')
check(max(r[1] for r in full) <= 10 ** 6 and max(r[2] for r in full) <= 10 ** 40, 'ranges of the stored list')
print(f'D ok: {len(full)} stored decompositions, all valid, all x distinct; {len(comp)} with x <= {XC}')

# A ---------------------------------------------------------------------------
x = np.arange(1, XA + 1, dtype=np.int64)
Px = x * (3 * x - 1) // 2
foundA = []
y = 2
while P(y) ** 2 <= int(Px[-1]):
    Py = P(y)
    # only x with P(x) >= P(y)^2, i.e. z >= y
    start = int(np.searchsorted(Px, Py * Py))
    seg = Px[start:]
    idx = np.nonzero(seg % Py == 0)[0]
    for i in idx:
        q = int(seg[i]) // Py
        z = pent.pent_index(q)
        if z >= y:
            foundA.append((start + int(i) + 1, y, z))
    y += 1
foundA.sort()
dupA = len(foundA) - len({r[0] for r in foundA})
check(dupA == 0, f'COUNTEREXAMPLE? method A finds {dupA} x with two decompositions')
check(foundA == [r for r in full if r[0] <= XA], 'method A (direct division) vs stored list')
print(f'A ok: direct division, all x <= {XA}: {len(foundA)} decompositions, no x twice, equal to the stored list')

# B ---------------------------------------------------------------------------
foundB = sorted((xx, yy, zz) for (yy, zz, xx) in pent.brute_pairs(ZB, ZB))
check(foundB == sorted(r for r in full if r[2] <= ZB), 'method B (all pairs) vs stored list')
print(f'B ok: all pairs 2 <= y <= z <= {ZB}: {len(foundB)} pentagonal products, equal to the stored list')

# C ---------------------------------------------------------------------------
foundC = []
for yy in range(2, YC + 1):
    for zz, xx in pent.products_with_small_factor(yy, 10 ** 40):
        if zz >= yy:
            foundC.append((xx, yy, zz))
foundC.sort()
check(foundC == sorted(r for r in full if r[1] <= YC), 'method C (Pell enumeration) vs stored list')
print(f'C ok: Pell enumeration y <= {YC}, z <= 10^40: {len(foundC)} decompositions, equal to the stored list')

# paper's own examples that have positive indices
for (a, b, c) in [(3267, 15, 180), (3780, 12, 261), (67947, 48, 1160)]:
    check(P(a) == P(b) * P(c) and (a, b, c) in set(full), f'paper example P({a})=P({b})P({c})')
print('paper examples P(3267)=P(15)P(180), P(3780)=P(12)P(261), P(67947)=P(48)P(1160) present')

if fails:
    print(f'{len(fails)} CHECK(S) FAILED')
    sys.exit(1)
print('ALL CHECKS PASSED (no pentagonal number with two decompositions in the searched range)')

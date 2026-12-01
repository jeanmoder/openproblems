#!/usr/bin/env python3
"""verify.py -- re-derives the claims of RESULT.md for the iterated harmonic
numbers h_j(n) and exits non-zero if any of them fails.

    python verify.py          about one minute
    python verify.py --full   additionally repeats the exact crossing search
                              for h_2 = 4 up to n = 3.3e9 (about 2 more minutes)

 1. Exact rationals (j <= 7, n <= 9 and j <= 4, n <= 24): h_j(n) is not an
    integer for n >= 2, h_j(2) = (j+2)/(j+1), h_j increases in n,
    h_{j+1}(n) <= h_j(n).
 2. Directed-rounding fixed point (harm.small_range) for n <= 10^6, j <= 8:
    no h_j(n), 2 <= n <= 10^6, is an integer; integers are crossed exactly at
    n = 12 and 2197 (j = 2) and n = 769 (j = 3); values agree with step 1,
    with an independent mpmath computation (n <= 3000) and with the stored
    harm_results.json.
 3. The classical bounds ln n + g < H_n < ln n + g + 1/(2n) and the recursive
    envelopes l_j <= h_j <= u_j: built from the base point 10^3 and tested
    against the rigorous values at n = 10^4, 10^5, 10^6 for j <= 8.
 4. The bounds quoted in RESULT.md are recomputed from the enclosures at 10^6:
    h_2 < 4 below 10^9.51, h_3 < 3 below 10^430.1, h_4 < 2 below 10^105.7.
 5. Error model of the double-precision terms: for 3000 values of k the
    double t_k differs from the exact 1/(k H_k) by less than 8e-16 relatively;
    the exact-limb enclosure of h_2 contains the fixed-point value at
    n = 1.2e6.
 6. Independent check of the crossing of 4 (stored: n* = 3271539377) by the
    Euler-Maclaurin formula with 40-digit arithmetic (digamma + quadrature):
    h_2(n*-1) < 4 < h_2(n*), with the same gaps as the exact computation, and
    the recomputed bound 'h_2 < 5 below 1.97e26'.
 7. Lemma A / p-adic: v_p(h_2(p-1)) < 0 for all odd primes p < 2000, by two
    methods for p < 140.
"""
import json
import os
import sys
from fractions import Fraction

import mpmath as mp
import numpy as np

import harm
import padic

HERE = os.path.dirname(os.path.abspath(__file__))
ONE = harm.ONE
fails = []


def check(cond, msg):
    if not cond:
        fails.append(msg)
        print('FAIL:', msg)


stored = json.load(open(os.path.join(HERE, 'harm_results.json')))

# 1 ---------------------------------------------------------------------------
# exact rationals; the numerators grow extremely fast with j, hence the two ranges
def exact_table(JX, NX):
    hx = [[None] * (NX + 1) for _ in range(JX + 1)]          # hx[j][n]
    acc = [Fraction(0)] * (JX + 1)
    for k in range(1, NX + 1):
        term = Fraction(1, k)
        for j in range(1, JX + 1):
            acc[j] += term
            hx[j][k] = acc[j]
            term = term / acc[j]
    return hx


for (JX, NX) in ((7, 9), (4, 24)):
    hx = exact_table(JX, NX)
    for j in range(2, JX + 1):
        check(hx[j][1] == 1 and hx[j][2] == Fraction(j + 2, j + 1), f'h_{j}(1), h_{j}(2)')
        for n in range(2, NX + 1):
            check(hx[j][n].denominator != 1, f'h_{j}({n}) is an integer!')
            check(hx[j][n] > hx[j][n - 1], f'monotone in n, j={j} n={n}')
            check(hx[j][n] < hx[j - 1][n], f'h_{j} <= h_{j-1} at n={n}')
hx4 = exact_table(4, 24)
print('1 ok: exact rationals (j <= 7, n <= 9 and j <= 4, n <= 24): no integers for n >= 2; '
      'h_j(2) = (j+2)/(j+1); monotone in n; h_j <= h_(j-1)')

# 2 ---------------------------------------------------------------------------
a, J = 10 ** 6, 8
A = harm.small_range(a, J, checkpoints=(24, 1000, 3000, 10 ** 4, 10 ** 5, 10 ** 6))
check(A['undecided'] == [], f"undecided enclosures: {A['undecided'][:5]}")
check([(c['m'], c['n']) for c in A['crossings'][2]] == [(2, 12), (3, 2197)], 'crossings of h_2')
check([(c['m'], c['n']) for c in A['crossings'][3]] == [(2, 769)], 'crossings of h_3')
for j in range(4, J + 1):
    check(A['crossings'][j] == [] and A['hi'][j - 1] < 2 * ONE, f'h_{j}(10^6) < 2')
for j in range(1, 5):
    lo, hi = A['checkpoints'][24][j - 1]
    check(Fraction(lo, ONE) <= hx4[j][24] <= Fraction(hi, ONE), f'enclosure vs exact, j={j}')
mp.mp.dps = 50
hm = [mp.mpf(0)] * 4
vals = {}
for k in range(1, 3001):
    t = mp.mpf(1) / k
    for j in (1, 2, 3):
        hm[j] += t
        t = t / hm[j]
    if k in (11, 12, 768, 769, 2196, 2197, 3000):
        vals[k] = (hm[2], hm[3])
check(vals[11][0] < 2 < vals[12][0] and vals[2196][0] < 3 < vals[2197][0], 'mpmath: h_2 crossings')
check(vals[768][1] < 2 < vals[769][1], 'mpmath: h_3 crossing')
for j in (2, 3):
    lo, hi = A['checkpoints'][3000][j - 1]
    check(abs(mp.mpf(lo) / ONE - vals[3000][j - 2]) < mp.mpf(10) ** -40, f'mpmath vs fixed point, j={j}')
for j in range(1, J + 1):
    check(mp.nstr(mp.mpf(A['lo'][j - 1]) / ONE, 30) == stored['h_at_a'][str(j)], f'stored h_{j}(10^6)')
print('2 ok: n <= 10^6, j <= 8: no integer values; crossings h_2: n=12 (2), n=2197 (3); h_3: n=769 (2); '
      'min distance to an integer: j=2 %.3e (n=%d), j=3 %.3e (n=%d)' % (
          A['mindist'][2][0], A['mindist'][2][1], A['mindist'][3][0], A['mindist'][3][1]))

# 3 ---------------------------------------------------------------------------
mp.mp.dps = 60
g = mp.euler
for n in (24, 1000, 3000, 10 ** 4, 10 ** 5, 10 ** 6):
    lo, hi = A['checkpoints'][n][0]
    H_lo, H_hi = mp.mpf(lo) / ONE, mp.mpf(hi) / ONE
    check(mp.log(n) + g < H_lo and H_hi < mp.log(n) + g + mp.mpf(1) / (2 * n), f'classical bounds on H_{n}')
a0 = 1000
env0 = harm.envelopes(a0, [x[0] for x in A['checkpoints'][a0]], [x[1] for x in A['checkpoints'][a0]])
for n in (10 ** 4, 10 ** 5, 10 ** 6):
    for j in range(1, J + 1):
        lo, hi = A['checkpoints'][n][j - 1]
        check(harm.lower_env(env0, j, n) <= mp.mpf(lo) / ONE and mp.mpf(hi) / ONE <= harm.upper_env(env0, j, n),
              f'envelope from base 10^3 at n={n}, j={j}')
print('3 ok: classical bounds on H_n; envelopes built at 10^3 enclose the rigorous values at 10^4, 10^5, 10^6 (j <= 8)')

# 4 ---------------------------------------------------------------------------
env = harm.envelopes(a, A['lo'], A['hi'])
ln10 = mp.log(10)
exp10 = {j: harm.log_x_where_upper_equals(env, j, m) / ln10 for j, m in ((2, 4), (3, 3), (4, 2), (5, 2))}
check(9.51 < exp10[2] < 9.52, f'j=2 bound exponent {exp10[2]}')
check(430.1 < exp10[3] < 430.2, f'j=3 bound exponent {exp10[3]}')
check(105.7 < exp10[4] < 105.8, f'j=4 bound exponent {exp10[4]}')
check(exp10[5] > mp.mpf(10) ** 71, 'j=5 bound exponent')
for j in (2, 3, 4, 5):
    check(mp.nstr(exp10[j], 25) == stored['envelope_bounds_from_a'][str(j)]['log10_X'], f'stored bound j={j}')
print('4 ok: h_2 < 4 for n < 10^%s; h_3 < 3 for n < 10^%s; h_j <= h_4 < 2 for n < 10^%s (all j >= 4); h_5 < 2 for n < 10^(%s)'
      % (mp.nstr(exp10[2], 7), mp.nstr(exp10[3], 7), mp.nstr(exp10[4], 7), mp.nstr(exp10[5], 4)))

# 5 ---------------------------------------------------------------------------
A2 = harm.small_range(1_200_000, 2, checkpoints=(10 ** 6, 1_200_000))
C = harm.crossing_j2(4, 10 ** 6, A2['checkpoints'][10 ** 6][1][0], A2['checkpoints'][10 ** 6][1][1],
                     1_200_000, chunk=350_000, record=(1_200_000,))
clo, chi = C['records'][1_200_000]
alo, ahi = (Fraction(x, ONE) for x in A2['checkpoints'][1_200_000][1])
check(clo <= alo and ahi <= chi and chi - clo < Fraction(1, 10 ** 15), 'exact-limb enclosure vs fixed point at 1.2e6')
# error model of the double t_k on k = 10^6+1 .. 10^6+3000 : exact H_k via Fractions of fixed-point bounds
lo1, hi1 = A2['checkpoints'][10 ** 6][0]
kk = np.arange(1, 1_003_001, dtype=np.uint64)
two58 = np.uint64(1 << 58)
q1 = two58 // kk
r = (two58 - q1 * kk) << np.uint64(30)
q2 = r // kk
r = (r - q2 * kk) << np.uint64(30)
q3 = r // kk
Hf = (np.cumsum(q1, dtype=np.uint64).astype(np.float64) * 2.0 ** -58
      + np.cumsum(q2, dtype=np.uint64).astype(np.float64) * 2.0 ** -88
      + np.cumsum(q3, dtype=np.uint64).astype(np.float64) * 2.0 ** -118)
tf = 1.0 / (kk.astype(np.float64) * Hf)
lo, hi = lo1, hi1
worst = 0.0
for k in range(10 ** 6 + 1, 10 ** 6 + 3001):
    lo += ONE // k
    hi += -((-ONE) // k)
    t_exact = Fraction(ONE, k * lo)            # upper bound of 1/(k H_k); lower bound differs by 1e-70
    rel = abs(Fraction(float(tf[k - 1])) / t_exact - 1)
    worst = max(worst, float(rel))
check(worst < 8e-16, f'relative error of double t_k: {worst}')
print('5 ok: exact-limb enclosure of h_2(1.2e6) contains the fixed-point value (width %.1e); '
      'max relative error of the double t_k on 3000 samples: %.2e (bound used: 8e-16)' % (float(chi - clo), worst))

# 6 ---------------------------------------------------------------------------
mp.mp.dps = 40
ns = stored['j2_crossing_4']['n_star']
check(ns == 3271539377, 'stored n*')
h2a = (mp.mpf(A['lo'][1]) + mp.mpf(A['hi'][1])) / (2 * ONE)


def f(x):
    return 1 / (x * (mp.digamma(x + 1) + mp.euler))


def f1(x):
    Hx = mp.digamma(x + 1) + mp.euler
    return -(Hx + x * mp.polygamma(1, x + 1)) / (x * Hx) ** 2


def h2_euler_maclaurin(n):
    I = mp.quad(lambda t: 1 / (mp.digamma(mp.exp(t) + 1) + mp.euler), mp.linspace(mp.log(a), mp.log(n), 30))
    return (h2a + I + (f(n) - f(a)) / 2 + (f1(n) - f1(a)) / 12
            - (mp.diff(f, n, 3) - mp.diff(f, a, 3)) / 720)


em_prev = h2_euler_maclaurin(ns - 1)
em_star = h2_euler_maclaurin(ns)
check(em_prev < 4 < em_star, 'Euler-Maclaurin: h_2(n*-1) < 4 < h_2(n*)')
lo_s, hi_s = mp.mpf(stored['j2_crossing_4']['h2(n*)_lo']), mp.mpf(stored['j2_crossing_4']['h2(n*)_hi'])
check(lo_s <= em_star <= hi_s, 'Euler-Maclaurin value inside the exact enclosure of h_2(n*)')
check(4 - em_prev >= stored['j2_crossing_4']['four_minus_h2(n*-1)_at_least']
      and em_star - 4 >= stored['j2_crossing_4']['h2(n*)_minus_four_at_least'], 'gaps at the crossing')
lo2 = int(mp.floor(lo_s * ONE)) - 1
hi2 = int(mp.ceil(hi_s * ONE)) + 1
env2 = harm.envelopes(ns, [0, lo2], [0, hi2])
X5 = mp.exp(harm.log_x_where_upper_equals(env2, 2, 5))
check(mp.mpf('1.97e26') < X5 < mp.mpf('1.98e26'), f'bound for 5: {X5}')
check(mp.mpf('0.887118574') < env2['C'][2] < env2['D'][2] < mp.mpf('0.887118575'), 'constant enclosure')
print('6 ok: Euler-Maclaurin (40 digits): 4 - h_2(n*-1) = %s, h_2(n*) - 4 = %s at n* = %d; h_2 < 5 for n < %s; '
      'lim(h_2(n) - ln ln n) in [%s, %s]' % (mp.nstr(4 - em_prev, 6), mp.nstr(em_star - 4, 6), ns, mp.nstr(X5, 8),
                                             mp.nstr(env2['C'][2], 13), mp.nstr(env2['D'][2], 13)))

# 7 ---------------------------------------------------------------------------
cnt = 0
for p in padic.primes_upto(1999):
    if p == 2:
        continue
    v, Jp = padic.valuation_h2(p)
    check(v < 0, f'S_p fails for p={p}')
    if p < 140:
        check(v == padic.valuation_h2_bruteforce(p), f'p-adic vs rational arithmetic, p={p}')
    cnt += 1
print(f'7 ok: v_p(h_2(p-1)) < 0 for all {cnt} odd primes p < 2000 (exact rational cross-check for p < 140)')

# optional full repetition of the exact crossing search -----------------------
if '--full' in sys.argv:
    Cr = harm.crossing_j2(4, a, A['lo'][1], A['hi'][1], 4 * 10 ** 9)
    check(Cr['n_star'] == ns, f"full exact search gives n* = {Cr['n_star']}")
    print('full ok: exact search: first n with h_2(n) >= 4 is', Cr['n_star'],
          '(gaps %.3e / %.3e, %.0f s)' % (Cr['below'], Cr['above'], Cr['seconds']))

if fails:
    print(f'{len(fails)} CHECK(S) FAILED')
    sys.exit(1)
print('ALL CHECKS PASSED')

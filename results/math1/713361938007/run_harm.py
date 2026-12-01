#!/usr/bin/env python3
"""Driver: produces harm_results.json (all numbers quoted in RESULT.md).

usage: run_harm.py [OUT.json] [A=1000000] [J=8] [NMAX=8000000000]
"""
import json
import sys
import time
from fractions import Fraction

import mpmath as mp

import harm

out = sys.argv[1] if len(sys.argv) > 1 else 'harm_results.json'
a = int(sys.argv[2]) if len(sys.argv) > 2 else 10 ** 6
J = int(sys.argv[3]) if len(sys.argv) > 3 else 8
NMAX = int(sys.argv[4]) if len(sys.argv) > 4 else 8 * 10 ** 9
mp.mp.dps = 60
ONE = harm.ONE
res = {'a': a, 'J': J}
t0 = time.time()

# ---- A ----------------------------------------------------------------------
cps = tuple(x for x in (10, 100, 1000, 10 ** 4, 10 ** 5, 10 ** 6, 10 ** 7) if x <= a)
A = harm.small_range(a, J, checkpoints=cps)
print('A: n <= %d, j <= %d done in %.0fs; undecided: %s' % (a, J, time.time() - t0, A['undecided']), flush=True)
assert A['undecided'] == []
res['A_seconds'] = round(time.time() - t0, 1)
res['enclosure_width_at_a'] = [float(Fraction(A['hi'][j] - A['lo'][j], ONE)) for j in range(J)]
res['h_at_a'] = {str(j + 1): mp.nstr(mp.mpf(A['lo'][j]) / ONE, 30) for j in range(J)}
res['h_table'] = {str(n): {str(j + 1): mp.nstr(mp.mpf(A['checkpoints'][n][j][0]) / ONE, 20) for j in range(J)} for n in cps}
res['crossings_below_a'] = {str(j): A['crossings'][j] for j in range(2, J + 1)}
res['min_distance_to_integer_2_le_n_le_a'] = {str(j): {'distance': A['mindist'][j][0], 'n': A['mindist'][j][1]} for j in range(2, J + 1)}

# ---- B ----------------------------------------------------------------------
env = harm.envelopes(a, A['lo'], A['hi'])
res['C'] = {str(j): mp.nstr(env['C'][j], 20) for j in range(2, J + 1)}
res['D'] = {str(j): mp.nstr(env['D'][j], 20) for j in range(2, J + 1)}
res['envelope_width_D_minus_C'] = {str(j): mp.nstr(env['D'][j] - env['C'][j], 5) for j in range(2, J + 1)}
ln10 = mp.log(10)
bounds = {}
for j in range(2, J + 1):
    ha = mp.mpf(A['lo'][j - 1]) / ONE
    m = int(mp.floor(ha)) + 1                 # next integer above h_j(a)
    assert env['l_at_a'][j] > 0
    # sanity: the envelope at a is consistent
    assert harm.upper_env(env, j, a) >= ha >= harm.lower_env(env, j, a)
    try:
        lnX = harm.log_x_where_upper_equals(env, j, m)      # h_j(n) < m for a <= n < X
    except OverflowError:
        # the tower of exponentials is too large to evaluate; by h_j <= h_{j-1}
        # the bound of level j-1 applies a fortiori
        bounds[str(j)] = {'next_integer': m, 'overflow': True}
        print('B: j=%d  h_j(a)=%s  bound too large to evaluate (exceeds the j=%d bound)' % (j, mp.nstr(ha, 12), j - 1), flush=True)
        continue
    entry = {'next_integer': m, 'ln_X': mp.nstr(lnX, 25), 'log10_X': mp.nstr(lnX / ln10, 25)}
    if lnX / ln10 > 10 ** 6:
        entry['log10_log10_X'] = mp.nstr(mp.log10(lnX / ln10), 15)
    bounds[str(j)] = entry
    print('B: j=%d  h_j(a)=%s  h_j(n) < %d for all n < 10^%s' % (j, mp.nstr(ha, 12), m, mp.nstr(lnX / ln10, 12)), flush=True)
res['envelope_bounds_from_a'] = bounds
# j = 2: window around the crossing of 4 that the envelope from a cannot decide
w_lo = mp.exp(harm.log_x_where_upper_equals(env, 2, 4))
w_hi = mp.exp(harm.log_x_where_lower_equals(env, 2, 4))
res['j2_window_m4_from_a'] = [mp.nstr(w_lo, 15), mp.nstr(w_hi, 15)]
print('B: j=2 crossing of 4 lies in (%s, %s)' % (mp.nstr(w_lo, 12), mp.nstr(w_hi, 12)), flush=True)
json.dump(res, open(out, 'w'), indent=1)

# ---- C ----------------------------------------------------------------------
t1 = time.time()
recs = tuple(x for x in (10 ** 7, 10 ** 8, 10 ** 9, 2 * 10 ** 9, 3 * 10 ** 9) if a < x <= NMAX)
Cr = harm.crossing_j2(4, a, A['lo'][1], A['hi'][1], NMAX, log=sys.stdout, record=recs)
res['C_seconds'] = round(time.time() - t1, 1)
res['j2_records'] = {str(n): {'lo': mp.nstr(mp.mpf(v[0].numerator) / v[0].denominator, 25),
                              'hi': mp.nstr(mp.mpf(v[1].numerator) / v[1].denominator, 25)}
                     for n, v in Cr['records'].items()}
if Cr['n_star'] is None:
    print('C: no crossing of 4 up to', NMAX)
    res['j2_crossing_4'] = None
else:
    n4 = Cr['n_star']
    h2lo, h2hi = Cr['h2_lo'], Cr['h2_hi']
    res['j2_crossing_4'] = {'n_star': n4, 'four_minus_h2(n*-1)_at_least': Cr['below'],
                            'h2(n*)_minus_four_at_least': Cr['above'],
                            'h2(n*)_lo': mp.nstr(mp.mpf(h2lo.numerator) / h2lo.denominator, 30),
                            'h2(n*)_hi': mp.nstr(mp.mpf(h2hi.numerator) / h2hi.denominator, 30),
                            'enclosure_width': float(h2hi - h2lo)}
    print('C: first n with h_2(n) >= 4 is n* = %d;  4 - h_2(n*-1) >= %.3e,  h_2(n*) - 4 >= %.3e  (%.0fs)'
          % (n4, Cr['below'], Cr['above'], time.time() - t1), flush=True)
    # envelope with base point n*: only j = 2 needed
    lo2 = (h2lo.numerator * ONE) // h2lo.denominator
    hi2 = -((-h2hi.numerator * ONE) // h2hi.denominator)
    env2 = harm.envelopes(n4, [0, lo2], [0, hi2])
    lnX5 = harm.log_x_where_upper_equals(env2, 2, 5)
    res['j2_bound_m5'] = {'ln_X': mp.nstr(lnX5, 30), 'log10_X': mp.nstr(lnX5 / ln10, 30),
                          'X_floor': str(int(mp.floor(mp.exp(lnX5) * (1 - mp.mpf(10) ** -20))))}
    res['j2_constant_enclosure'] = {'C2': mp.nstr(env2['C'][2], 25), 'D2': mp.nstr(env2['D'][2], 25),
                                    'width': mp.nstr(env2['D'][2] - env2['C'][2], 5)}
    lnX5l = harm.log_x_where_lower_equals(env2, 2, 5)
    res['j2_m5_crossing_window'] = [mp.nstr(mp.exp(lnX5), 20), mp.nstr(mp.exp(lnX5l), 20)]
    print('C: h_2(n) < 5 for all n < %s (= 10^%s)' % (res['j2_bound_m5']['X_floor'], mp.nstr(lnX5 / ln10, 12)))
    print('C: lim (h_2(n) - ln ln n) in [%s, %s]' % (mp.nstr(env2['C'][2], 20), mp.nstr(env2['D'][2], 20)))
res['total_seconds'] = round(time.time() - t0, 1)
json.dump(res, open(out, 'w'), indent=1)
print('written', out)

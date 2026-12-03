#!/usr/bin/env python3
"""Iterated harmonic numbers (Ash, Ash, Ash, Plaza, arXiv:2303.02832):

    h_1(n) = sum_{k<=n} 1/k,
    h_j(n) = sum_{k<=n} 1 / ( k h_1(k) h_2(k) ... h_{j-1}(k) )      (j >= 2).

Conjecture 3 of the paper: for j >= 2 the only integer value is h_j(1) = 1.

This module provides three rigorous computations (see RESULT.md for the
mathematics behind each):

A. small_range(a, J): directed-rounding fixed-point enclosures (Python
   integers scaled by 2^B) of h_j(n) for all n <= a, j <= J.  Reports the
   enclosure of h_j(a), every integer crossed, and the smallest distance of
   h_j(n) (2 <= n <= a) to an integer.

B. envelopes(...): from enclosures of h_j(a) the constants C_j, D_j of the
   bounds  l_j(n) <= h_j(n) <= u_j(n)  (all n >= a) with
        l_1 = ln x + gamma,            u_1 = ln x + gamma + 1/(2a),
        l_j = ln l_{j-1} + C_j,        u_j = ln u_{j-1} + D_j,
        C_j = h_j(a) - ln u_{j-1}(a+1),  D_j = h_j(a) - ln l_{j-1}(a),
   and from them the largest x with u_j(x) < m.

C. crossing_j2(m, a, h2a_lo, h2a_hi): exact location of the first n with
   h_2(n) >= m for n up to ~8e9, using only exact integer arithmetic and
   correctly rounded IEEE double operations (no logarithms):
     - 1/k is truncated to 118 fractional bits in three 64-bit limbs, the
       limb sums are exact, so H_k is known to 2^-85;
     - t_k = 1/(k H_k) is formed in doubles with a proven relative error
       below 8e-16;
     - floor(t_k 2^86) is summed exactly.
"""
import json
import math
import sys
import time

import numpy as np

B = 256
ONE = 1 << B


# ----------------------------------------------------------------------------
# A. interval fixed point for n <= a
# ----------------------------------------------------------------------------
def small_range(a, J, checkpoints=()):
    lo = [0] * (J + 1)
    hi = [0] * (J + 1)
    crossings = {j: [] for j in range(1, J + 1)}
    mindist = {j: (None, None) for j in range(1, J + 1)}
    undecided = []
    cp = {}
    cps = set(checkpoints)
    for k in range(1, a + 1):
        tlo = ONE // k
        thi = -((-ONE) // k)
        for j in range(1, J + 1):
            old_floor = lo[j] >> B
            old_lo, old_hi = lo[j], hi[j]
            lo[j] += tlo
            hi[j] += thi
            fl_lo = lo[j] >> B
            fl_hi = hi[j] >> B
            ceil_lo = -((-lo[j]) >> B)
            if k >= 2:
                if ceil_lo <= fl_hi:
                    # the enclosure contains an integer: cannot decide
                    undecided.append((j, k))
                else:
                    d = min(lo[j] - (fl_lo << B), ((fl_lo + 1) << B) - hi[j])
                    if mindist[j][0] is None or d < mindist[j][0]:
                        mindist[j] = (d, k)
                    if fl_lo > old_floor:
                        # h_j(k-1) < m < h_j(k) with m = fl_lo (both strict)
                        m = fl_lo
                        crossings[j].append({
                            'm': m, 'n': k,
                            'm_minus_h(n-1)': ((m << B) - old_hi) / ONE,
                            'h(n)_minus_m': (lo[j] - (m << B)) / ONE})
            if j < J:
                # next term = this term / h_j(k)
                tlo, thi = (tlo << B) // hi[j], -((-(thi << B)) // lo[j])
        if k in cps:
            cp[k] = [(lo[j], hi[j]) for j in range(1, J + 1)]
    return {'a': a, 'J': J, 'lo': lo[1:], 'hi': hi[1:], 'crossings': crossings,
            'mindist': {j: (None if d is None else d / ONE, n) for j, (d, n) in mindist.items()},
            'undecided': undecided, 'checkpoints': cp}


# ----------------------------------------------------------------------------
# B. envelopes for n >= a
# ----------------------------------------------------------------------------
def envelopes(a, lo, hi, dps=60):
    """lo[j-1], hi[j-1]: enclosure of h_j(a) scaled by 2^B.  Returns mp
    constants; a safety margin of 1e-40 is added in the safe direction."""
    import mpmath as mp
    mp.mp.dps = dps
    eps = mp.mpf(10) ** (-40)
    gam_lo = mp.euler - eps
    gam_hi = mp.euler + eps
    c = mp.mpf(1) / (2 * a)
    J = len(lo)
    H = [None] + [(mp.mpf(lo[j]) / ONE - eps, mp.mpf(hi[j]) / ONE + eps) for j in range(J)]
    # values of l_j(a) and u_j(a+1), recursively
    C = [None, None]
    D = [None, None]
    l_at_a = [None, mp.log(a) + gam_lo]
    u_at_a1 = [None, mp.log(a + 1) + gam_hi + c]
    for j in range(2, J + 1):
        Cj = H[j][0] - mp.log(u_at_a1[j - 1]) - eps
        Dj = H[j][1] - mp.log(l_at_a[j - 1]) + eps
        C.append(Cj)
        D.append(Dj)
        l_at_a.append(mp.log(l_at_a[j - 1]) + Cj)
        u_at_a1.append(mp.log(u_at_a1[j - 1]) + Dj)
    return {'gam_lo': gam_lo, 'gam_hi': gam_hi, 'c': c, 'C': C, 'D': D,
            'l_at_a': l_at_a, 'u_at_a1': u_at_a1}


def upper_env(env, j, x):
    """u_j(x) for x >= a (mp)."""
    import mpmath as mp
    v = mp.log(x) + env['gam_hi'] + env['c']
    for i in range(2, j + 1):
        v = mp.log(v) + env['D'][i]
    return v


def lower_env(env, j, x):
    import mpmath as mp
    v = mp.log(x) + env['gam_lo']
    for i in range(2, j + 1):
        v = mp.log(v) + env['C'][i]
    return v


def log_x_where_upper_equals(env, j, m):
    """ln x such that u_j(x) = m (mp).  For all a <= n < x:  h_j(n) < m."""
    import mpmath as mp
    v = mp.mpf(m)
    for i in range(j, 1, -1):
        v = mp.exp(v - env['D'][i])
    return v - env['gam_hi'] - env['c']


def log_x_where_lower_equals(env, j, m):
    """ln x such that l_j(x) = m.  For all n > x:  h_j(n) > m."""
    import mpmath as mp
    v = mp.mpf(m)
    for i in range(j, 1, -1):
        v = mp.exp(v - env['C'][i])
    return v - env['gam_lo']


# ----------------------------------------------------------------------------
# C. exact location of the crossing of an integer by h_2, large n
# ----------------------------------------------------------------------------
REL = 8e-16      # proven bound for the relative error of the double t_k (see RESULT.md)
SHIFT = 86


def crossing_j2(m, a, h2a_lo, h2a_hi, nmax, chunk=10_000_000, log=None, record=()):
    """h2a_lo/h2a_hi: enclosure of h_2(a) scaled by 2^B (a >= 10^6 so that
    t_k 2^86 < 2^63 for k > a).  Returns n* = min{n : h_2(n) >= m} with
    certified bounds, or raises if it cannot be certified."""
    from fractions import Fraction
    assert a >= 10 ** 6 and nmax < 2 ** 33
    S1 = S2 = S3 = 0          # exact limb sums of floor parts of 1/i, i <= k
    total = 0                 # exact sum of floor(t_k 2^86), a < k <= current
    REL_F = Fraction(8, 10 ** 16)
    target_lo = Fraction(m) - Fraction(h2a_hi, ONE)     # need sum > this to be surely >= m
    target_hi = Fraction(m) - Fraction(h2a_lo, ONE)
    rec = {}
    record = sorted(record)
    t0 = time.time()
    lo_k = 1
    two58 = np.uint64(1 << 58)
    while lo_k <= nmax:
        hi_k = min(nmax, lo_k + chunk - 1)
        k = np.arange(lo_k, hi_k + 1, dtype=np.uint64)
        q1 = two58 // k
        r = two58 - q1 * k
        r = r << np.uint64(30)
        q2 = r // k
        r = (r - q2 * k) << np.uint64(30)
        q3 = r // k
        c1 = np.cumsum(q1, dtype=np.uint64)
        c2 = np.cumsum(q2, dtype=np.uint64)
        c3 = np.cumsum(q3, dtype=np.uint64)
        if hi_k > a:
            # doubles: H_k and t_k
            Hf = ((c1 + np.uint64(S1)).astype(np.float64) * 2.0 ** -58
                  + (c2 + np.uint64(S2)).astype(np.float64) * 2.0 ** -88
                  + (c3 + np.uint64(S3)).astype(np.float64) * 2.0 ** -118)
            tf = 1.0 / (k.astype(np.float64) * Hf)
            if lo_k <= a:
                tf[: a - lo_k + 1] = 0.0
            s = (tf * 2.0 ** SHIFT).astype(np.uint64)
            sh = np.cumsum(s >> np.uint64(32), dtype=np.uint64)
            sl = np.cumsum(s & np.uint64(0xFFFFFFFF), dtype=np.uint64)

            def exact_prefix(i):          # exact sum of floor(t 2^86) for a < k <= lo_k + i
                if i == -1:               # the last index in the preceding chunk
                    return total
                return total + (int(sh[i]) << 32) + int(sl[i])

            def bounds(i):                # enclosure of h_2(lo_k + i) - h_2(a)
                n = lo_k + i
                Sx = exact_prefix(i)
                lo_b = Fraction(Sx, 1 << SHIFT) * (1 - REL_F)
                hi_b = Fraction(Sx + (n - a), 1 << SHIFT) * (1 + REL_F)
                return lo_b, hi_b
            while record and record[0] <= hi_k:
                nrec = record.pop(0)
                if nrec > a and nrec >= lo_k:
                    lb, hb = bounds(nrec - lo_k)
                    rec[nrec] = (lb + Fraction(h2a_lo, ONE), hb + Fraction(h2a_hi, ONE))
            # does the chunk reach the target?
            lb_end, hb_end = bounds(hi_k - lo_k)
            if hb_end >= target_lo:
                # locate by a float estimate, then certify with exact fractions
                est = (sh.astype(np.float64) * 2.0 ** 32 + sl.astype(np.float64) + float(total)) * 2.0 ** -SHIFT
                i0 = int(np.searchsorted(est, float(target_hi)))
                for i in range(max(0, a + 1 - lo_k, i0 - 3), min(len(k), i0 + 4)):
                    lb_prev, hb_prev = bounds(i - 1)
                    lb, hb = bounds(i)
                    if hb_prev < target_lo and lb > target_hi:
                        n_star = lo_k + i
                        return {'m': m, 'n_star': n_star,
                                'below': float(target_lo - hb_prev),      # m - h_2(n*-1) >= this > 0
                                'above': float(lb - target_hi),           # h_2(n*) - m >= this > 0
                                'h2_lo': lb + Fraction(h2a_lo, ONE),
                                'h2_hi': hb + Fraction(h2a_hi, ONE),
                                'H_lo': Fraction(((S1 + int(c1[i])) << 60) + ((S2 + int(c2[i])) << 30) + S3 + int(c3[i]), 1 << 118),
                                'records': rec, 'seconds': time.time() - t0}
                raise RuntimeError('crossing in chunk [%d,%d] could not be certified' % (lo_k, hi_k))
            total = exact_prefix(len(k) - 1)
        S1 += int(c1[-1])
        S2 += int(c2[-1])
        S3 += int(c3[-1])
        assert S1 < 2 ** 63 and S2 < 2 ** 63 and S3 < 2 ** 63
        if log and (hi_k // chunk) % 50 == 0:
            print('  k up to %d, t=%.0fs' % (hi_k, time.time() - t0), file=log, flush=True)
        lo_k = hi_k + 1
    return {'m': m, 'n_star': None, 'records': rec, 'seconds': time.time() - t0}


if __name__ == '__main__':
    a = int(sys.argv[1]) if len(sys.argv) > 1 else 10 ** 6
    J = int(sys.argv[2]) if len(sys.argv) > 2 else 8
    t0 = time.time()
    res = small_range(a, J)
    print('small_range done in %.1fs' % (time.time() - t0))
    for j in range(1, J + 1):
        print('j=%d  h_j(%d) in [%.15f..]  width %.2e  crossings %s  min dist to integer %s' % (
            j, a, res['lo'][j - 1] / ONE, (res['hi'][j - 1] - res['lo'][j - 1]) / ONE,
            res['crossings'][j], res['mindist'][j]))
    print('undecided (j, n):', res['undecided'])

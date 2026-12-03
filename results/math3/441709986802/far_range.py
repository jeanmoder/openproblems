"""Part 2: extend the verification beyond the sieved range [0, M).

Input: X4 = all integers in [0, M) that are NOT a sum of 1..4 prime powers
(file produced by ppsieve.py).  So every r in [24, M) outside X4 is in B_4.

Claim checked here: for every integer n with M <= n < N*, there is a prime p
with r = n - p^2 in [24, M) and r not in X4; then n = p^2 + (1..4 prime
powers) is a sum of 2..5 prime powers.

For consecutive primes p < p' let I_p = [p^2 + 24, p'^2 + 24).  The intervals
I_p partition [28, infinity).  For n in I_p, r = n - p^2 lies in
[24, p'^2 - p^2 + 24).  If  p'^2 - p^2 + 24 <= M  the only n in I_p that can
fail with this choice of p are n = p^2 + x with x in X4, x >= 24; for those we
try the previous primes.  N* is p^2 + 24 for the first prime p whose interval
violates the gap condition (or has an exceptional n that cannot be repaired).
"""
import sys, json
import numpy as np
from ppsieve import primes_upto

M = int(float(sys.argv[1])) if len(sys.argv) > 1 else 10 ** 9
PMAX = int(float(sys.argv[2])) if len(sys.argv) > 2 else 2 * 10 ** 7
X4 = np.load("X4_M%d.npy" % M)
big = [int(x) for x in X4 if x >= 24]
X4set = set(int(x) for x in X4)
print("M =", M, " exceptions for 1..4 prime powers that are >= 24:", big)

pr = primes_upto(PMAX).astype(object)       # python ints, no overflow
Nstar = None
repaired = []
largest_gap = 0
for idx in range(len(pr) - 1):
    p, q = int(pr[idx]), int(pr[idx + 1])
    gap = q * q - p * p
    if gap + 24 > M:
        Nstar = p * p + 24
        first_bad = (p, q, gap)
        break
    largest_gap = max(largest_gap, gap)
    for x in big:
        if x < gap + 24:                       # n = p^2 + x lies in I_p
            n = p * p + x
            ok = False
            for back in range(1, 40):
                if idx - back < 0:
                    break
                pp = int(pr[idx - back])
                r = n - pp * pp
                if r >= M:
                    break
                if r >= 24 and r not in X4set:
                    ok = True
                    repaired.append((n, pp, r))
                    break
            if not ok and n >= M:
                Nstar = p * p + 24
                first_bad = (p, q, "unrepaired n=%d" % n)
                break
    if Nstar:
        break
if Nstar is None:
    sys.exit(f"No unhandled prime interval found with PMAX={PMAX}; increase the prime cutoff to determine N*.")
print("number of exceptional n repaired with an earlier prime:", len(repaired), "examples:", repaired[:3])
print("largest gap between consecutive prime squares used:", largest_gap)
print("first prime interval that cannot be handled:", first_bad)
print("N* =", Nstar, "= %.4g" % Nstar)
json.dump({"M": M, "X4_ge_24": big, "N_star": Nstar, "first_unhandled": [str(v) for v in first_bad],
           "repaired_count": len(repaired), "largest_gap_used": largest_gap}, open("far_range_M%d.json" % M, "w"), indent=1)

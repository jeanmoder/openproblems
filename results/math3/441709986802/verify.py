"""verify.py for problem 441709986802 (sums of at most five prime powers p^k, k >= 2).

Re-derives, quickly and by methods independent of the main run:
 (1) bitset sieve up to 10^8: every n in [24, 10^8) is a sum of m prime powers with 2 <= m <= 5,
     and the integers in [24, 10^8) that are NOT a sum of at most four are exactly 340473 and 3881313;
 (2) the same two statements on [0, 2^23) by a different method (FFT sumset of the set of sums of <= 2);
 (3) direct exhaustive search: 340473 and 3881313 are not sums of <= 4 prime powers, and are sums of 5;
     23 is not a sum of <= 5 prime powers;
 (4) the extension argument: with the list X4 saved by the 10^9 run, recompute the bound N* up to which
     every n has a prime p with n - p^2 in [24, 10^9) outside X4;
 (5) explicit certificates: for 300 random n in [10^9, N*) and 200 in [10^7, 10^9) find prime powers
     (at most five) summing to n and check them by plain arithmetic and trial-division primality.
Exits non-zero on failure.  Runtime about 1-2 minutes."""
import sys, time, json, random
import numpy as np
from ppsieve import low_range, prime_powers, primes_upto

t0 = time.time()
FAIL = []


def check(cond, msg):
    print(("ok   " if cond else "FAIL ") + msg, flush=True)
    if not cond:
        FAIL.append(msg)


SMALL = [0, 1, 2, 3, 5, 6, 7, 10, 11, 14, 15, 19, 23]
SMALL25 = [0, 1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 14, 15, 19, 23]

# (1) bitset sieve to 10^8
M1 = 10 ** 8
r = low_range(M1, verbose=False)
check(r["X4"].tolist() == SMALL + [340473, 3881313],
      "sieve to 10^8: integers that are not a sum of 1..4 prime powers = %s" % r["X4"].tolist())
check(r["not_2_to_5"].tolist() == SMALL25,
      "sieve to 10^8: integers that are not a sum of 2..5 prime powers = %s (so every n in [24,10^8) is)" % r["not_2_to_5"].tolist())
B4_bits = r["B4"]

# (2) independent method on [0, 2^23): FFT sumset
N2 = 1 << 23
P = np.array(prime_powers(N2), dtype=np.int64)
ind1 = np.zeros(N2, dtype=np.float64)
ind1[P] = 1.0
ind1[0] = 1.0                                   # allow "no term"
F = np.fft.rfft(ind1, 2 * N2)
c2 = np.fft.irfft(F * F, 2 * N2)[:N2]           # number of ordered ways as a sum of <= 2 (0 allowed)
ind2 = (c2 > 0.5).astype(np.float64)
F2 = np.fft.rfft(ind2, 2 * N2)
c4 = np.fft.irfft(F2 * F2, 2 * N2)[:N2]
frac = np.abs(c4 - np.rint(c4)).max()
in4 = c4 > 0.5
in4[0] = False
x4_fft = np.flatnonzero(~in4)
check(frac < 1e-3 and x4_fft.tolist() == SMALL + [340473, 3881313],
      "FFT sumset on [0, 2^23): same exception list for <= 4 prime powers (max rounding distance %.1e)" % frac)
# compare bit by bit with the bitset result
bits = np.unpackbits(B4_bits[: N2 // 64].view(np.uint8), bitorder="little").astype(bool)
check(bool((bits == in4).all()), "bitset B_4 and FFT B_4 agree on every integer below 2^23")
# 2..5 terms by FFT: (sums of exactly 1..4) + one prime power
ind4 = in4.astype(np.float64)
indP = np.zeros(N2); indP[P] = 1.0
c5 = np.fft.irfft(np.fft.rfft(ind4, 2 * N2) * np.fft.rfft(indP, 2 * N2), 2 * N2)[:N2]
check(np.flatnonzero(c5 < 0.5).tolist() == SMALL25, "FFT: integers below 2^23 that are not a sum of 2..5 prime powers = %s" % SMALL25)

# (3) direct exhaustive search for the two exceptional integers and for 23
def reps_at_most(n, kmax):
    """all multisets of at most kmax prime powers summing to n (plain recursion)"""
    Pn = [q for q in prime_powers(n + 1)]
    out = []
    def rec(rem, start, cur):
        if rem == 0:
            out.append(tuple(cur)); return
        if len(cur) == kmax:
            return
        for i in range(start, len(Pn)):
            q = Pn[i]
            if q > rem: break
            # at most (kmax-len) terms, each >= q  ->  need rem >= q; each <= largest
            if rem > (kmax - len(cur)) * Pn[-1]: return
            cur.append(q); rec(rem - q, i, cur); cur.pop()
    rec(n, 0, [])
    return out
check(reps_at_most(23, 5) == [], "23 is not a sum of at most five prime powers (exhaustive)")
check(len(reps_at_most(24, 5)) > 0 and (8, 16) in reps_at_most(24, 5), "24 = 8 + 16")
def two_sets(n):
    Pn = prime_powers(n + 1)
    S2 = {0} | set(Pn)
    for i, a in enumerate(Pn):
        for b in Pn[i:]:
            if a + b > n: break
            S2.add(a + b)
    return Pn, S2
for n in (340473, 3881313):
    Pn, S2 = two_sets(n)
    four = any((n - s) in S2 for s in S2)
    five = None
    for q in Pn:
        m = n - q
        hit = next((s for s in S2 if (m - s) in S2), None) if m > 0 else None
        if hit is not None:
            five = (q, hit, m - hit); break
    def split2(m):
        if m in set(Pn):
            return [m]
        return next([a, m - a] for a in Pn if (m - a) in set(Pn))
    terms = [five[0]] + split2(five[1]) + split2(five[2]) if five else None
    check((not four) and terms is not None and sum(terms) == n and len(terms) == 5,
          "%d is not a sum of <= 4 prime powers (all pairs of sums of <= 2 tried) but is a sum of 5: %s" % (n, " + ".join(map(str, terms))))

# (4) extension beyond the sieved range, from the saved list of the 10^9 run
M = 10 ** 9
X4 = np.load("X4_M%d.npy" % M).tolist()
check(X4 == SMALL + [340473, 3881313], "saved result of the 10^9 sieve: the same exception list on [0, 10^9)")
exc = [x for x in X4 if x >= 24]
pr = primes_upto(4 * 10 ** 6).astype(np.int64)
sq = pr * pr
gaps = np.diff(sq)
bad = np.flatnonzero(gaps + 24 > M)
first = int(bad[0])
Nstar = int(sq[first]) + 24
ok_rep = True
for x in exc:
    idxs = np.flatnonzero(gaps[:first] + 24 > x)       # intervals I_p that contain n = p^2 + x
    for i in idxs.tolist():
        n = int(sq[i]) + x
        if n < M:
            continue
        good = False
        for back in range(1, 30):
            if i - back < 0: break
            rr = n - int(sq[i - back])
            if rr >= M: break
            if rr >= 24 and rr not in X4:
                good = True; break
        ok_rep = ok_rep and good
check(Nstar == 14638421388385 and ok_rep,
      "N* = %d: for every n in [10^9, N*) some prime p has n - p^2 in [24, 10^9) minus {340473, 3881313}" % Nstar)
stored = json.load(open("far_range_M%d.json" % M))
check(stored["N_star"] == Nstar, "N* agrees with far_range.py")

# (5) explicit certificates for random n
def is_prime(m):
    if m < 2: return False
    if m % 2 == 0: return m == 2
    f = 3
    while f * f <= m:
        if m % f == 0: return False
        f += 2
    return True
def is_prime_power_k2(q):
    for k in range(2, 64):
        b = round(q ** (1.0 / k))
        for c in (b - 1, b, b + 1):
            if c >= 2 and c ** k == q and is_prime(c):
                return True
    return False
R3 = 3 * 10 ** 6
P3 = prime_powers(R3)
Pall = prime_powers(M)
Pset = set(Pall)
import bisect


def is_sum2(m):
    """m as a sum of one or two prime powers, or None"""
    if m in Pset:
        return [m]
    for c in P3:
        if c > m:
            break
        if (m - c) in Pset:
            return [c, m - c]
    return None


def find_three(m):
    """m < R3 as a sum of one, two or three prime powers, or None"""
    s = is_sum2(m)
    if s:
        return s
    for c in P3:
        if c >= m:
            break
        s = is_sum2(m - c)
        if s:
            return [c] + s
    return None


def certificate(n):
    """at most five prime powers summing to n (n >= 24), by a greedy-plus-search routine"""
    cands = []
    lim = n - 4
    # largest prime squares below n
    s = int(lim ** 0.5)
    cnt = 0
    while s >= 2 and cnt < 12:
        if is_prime(s):
            cands.append(s * s); cnt += 1
        s -= 1
    for first_term in cands:
        rem = n - first_term
        if rem < 4: continue
        j = bisect.bisect_right(Pall, rem) - 1
        for second in Pall[max(0, j - 60): j + 1][::-1]:
            m = rem - second
            if m == 0: return [first_term, second]
            if 0 < m < R3:
                t = find_three(m)
                if t: return [first_term, second] + t
    return None
random.seed(20261127)
okc = True
worst = 0
sample = [random.randrange(10 ** 9, Nstar) for _ in range(300)] + [random.randrange(10 ** 7, 10 ** 9) for _ in range(200)]
for n in sample:
    c = certificate(n)
    if not c or sum(c) != n or not (2 <= len(c) <= 5) or not all(is_prime_power_k2(q) for q in c):
        okc = False
        print("   no certificate found for", n, c)
    else:
        worst = max(worst, len(c))
check(okc, "explicit sums of 2..5 prime powers found and checked by plain arithmetic for 500 random n (300 in [10^9, N*), 200 in [10^7, 10^9))")

print("seconds: %.1f" % (time.time() - t0))
if FAIL:
    print("VERIFICATION FAILED:", FAIL)
    sys.exit(1)
print("VERIFIED (range of this script: full sieve to 10^8, FFT to 2^23; N* recomputed from the saved 10^9 exception list).")

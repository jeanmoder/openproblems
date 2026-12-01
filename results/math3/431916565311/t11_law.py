"""Test of the empirical law found in this session:

    T(pn) = T(n) + n * T(n-1) * (T(p) - T(1))   (mod p^2)      for all primes p, all n >= 1,

for Cooper's level-11 sequence T (T(1) = 4).  For n = 1 the law is a tautology,
so only n >= 2 carries information.  The law implies:
    T(pn) = T(n) (mod p^2) for all n   <=>   T(p) = 4 (mod p^2).
All arithmetic is exact (Python integers); T(n) is stored modulo
L_n = prod_{p <= N/n} p^2 only.
usage: python t11_law.py N
"""
import sys, time, json, bisect
from math import isqrt


def primes_upto(n):
    s = bytearray([1]) * (n + 1)
    s[0:2] = b"\x00\x00"
    for i in range(2, isqrt(n) + 1):
        if s[i]:
            s[i * i::i] = bytearray(len(range(i * i, n + 1, i)))
    return [i for i in range(n + 1) if s[i]]


def run(N):
    t0 = time.time()
    primes = primes_upto(N)
    spf = list(range(N + 1))
    for p in primes:
        if p * p > N:
            break
        for m in range(p * p, N + 1, p):
            if spf[m] == m:
                spf[m] = p
    Lcache = {}

    def L_of(k):                      # product of p^2 over primes p <= k
        j = bisect.bisect_right(primes, k)
        if j not in Lcache:
            prod = 1
            for p in primes[:j]:
                prod *= p * p
            Lcache[j] = prod
        return Lcache[j]

    stored = {0: 1}                   # n -> T(n) mod L_{N/(n+1)...} (enough for primes p <= N/n)
    cp = {}                           # p -> (T(p) - 4) mod p^2
    fails = []                        # (p, n) where the law fails
    tested_pairs = 0
    tested_per_prime = {}
    Tm2, Tm1, T = 0, 0, 1
    for n in range(0, N):
        num = 2 * (2 * n + 1) * (5 * n * n + 5 * n + 2) * T
        if n >= 1:
            num -= 8 * n * (7 * n * n + 1) * Tm1
        if n >= 2:
            num += 22 * n * (2 * n - 1) * (n - 1) * Tm2
        d = n + 1
        q, r = divmod(num, d * d * d)
        assert r == 0
        Tm2, Tm1, T = Tm1, T, q
        m = n + 1
        if 2 * m <= N:
            # T(m) will be used as T(n') with n' = m (primes <= N/m) and as T(n'-1) with n' = m+1 (primes <= N/(m+1))
            k = N // m
            stored[m] = T if T.bit_length() <= 3 * k else T % L_of(k)
        x = m
        ps = []
        while x > 1:
            p = spf[x]
            ps.append(p)
            while x % p == 0:
                x //= p
        mod = 1
        for p in ps:
            mod *= p * p
        tm = T % mod
        for p in ps:
            nn = m // p
            p2 = p * p
            if nn == 1:
                cp[p] = (tm - 4) % p2
            else:
                tested_pairs += 1
                tested_per_prime[p] = tested_per_prime.get(p, 0) + 1
                rhs = stored[nn] + nn * stored[nn - 1] * cp[p]
                if (tm - rhs) % p2 != 0:
                    fails.append((p, nn))
    return {"N": N, "primes_with_n_ge_2": len(tested_per_prime), "pairs_p_n_tested_n_ge_2": tested_pairs,
            "failures": fails, "primes_with_T(p)=4_mod_p^2": sorted(p for p in cp if cp[p] == 0),
            "max_n_tested": {str(p): tested_per_prime.get(p, 0) + 1 for p in (2, 3, 5, 7, 11, 59, 5581) if p in cp},
            "seconds": round(time.time() - t0, 1)}


if __name__ == "__main__":
    N = int(float(sys.argv[1])) if len(sys.argv) > 1 else 20000
    res = run(N)
    f = res["failures"]
    print({k: v for k, v in res.items() if k != "failures"})
    from collections import Counter
    print("number of failing (p,n):", len(f), " failing primes:", sorted(Counter(p for p, n in f).items())[:20])
    res["failures"] = f[:200]
    res["num_failures"] = len(f)
    json.dump(res, open("law_N%d.json" % N, "w"))

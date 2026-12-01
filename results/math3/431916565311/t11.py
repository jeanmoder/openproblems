"""Cooper's level 11 sequence T11(n) (arXiv:2302.00757, abstract and Conjecture 11.1):
    (n+1)^3 T(n+1) = 2(2n+1)(5n^2+5n+2) T(n) - 8n(7n^2+1) T(n-1) + 22n(2n-1)(n-1) T(n-2),
    T(0) = 1  (T(-1) = T(-2) = 0).
Supercongruence under test:  T(p n) = T(n)  (mod p^2)  for all n >= 1.

This script computes T(n) exactly (Python integers) for 0 <= n <= N and
  (a) for every prime p <= N records the least n >= 1 with p*n <= N and
      T(pn) != T(n) (mod p^2)  (None if there is no such n);
  (b) for the primes with no failure, reports how many n were tested.
Memory: T(n) is kept only modulo L_n = prod_{p <= N/n} p^2 (or exactly when
that is shorter), which is all that is ever needed later.
"""
import sys, time, json
from math import isqrt


def primes_upto(n):
    s = bytearray([1]) * (n + 1)
    s[0:2] = b"\x00\x00"
    for i in range(2, isqrt(n) + 1):
        if s[i]:
            s[i * i::i] = bytearray(len(range(i * i, n + 1, i)))
    return [i for i in range(n + 1) if s[i]]


def run(N, progress=True):
    t0 = time.time()
    primes = primes_upto(N)
    # smallest-prime-factor table for factoring m
    spf = list(range(N + 1))
    for p in primes:
        if p * p > N:
            break
        for m in range(p * p, N + 1, p):
            if spf[m] == m:
                spf[m] = p
    # modulus L_n = prod_{p <= N/n} p^2, built incrementally as n decreases
    # (we need it for n from 1 to N//2); store as dict n -> L_n lazily
    import bisect
    Lcache = {}

    def L_of(n):
        k = bisect.bisect_right(primes, N // n)       # number of primes <= N/n
        if k not in Lcache:
            prod = 1
            for p in primes[:k]:
                prod *= p * p
            Lcache[k] = prod
        return Lcache[k]

    # precompute L only for the distinct values of pi(N/n) that are small; for
    # small n (many primes) T(n) itself is short, so keep T(n) exactly.
    stored = {}            # n -> T(n) mod L_n  (or exact T(n))
    first_fail = {}        # p -> least n with T(pn) != T(n) mod p^2
    tested = {p: 0 for p in primes}
    Tm2, Tm1, T = 0, 0, 1  # T(n-2), T(n-1), T(n) at n = 0
    stored[0] = 1
    exact_limit_bits = 0
    for n in range(0, N):
        # compute T(n+1)
        num = 2 * (2 * n + 1) * (5 * n * n + 5 * n + 2) * T
        if n >= 1:
            num -= 8 * n * (7 * n * n + 1) * Tm1
        if n >= 2:
            num += 22 * n * (2 * n - 1) * (n - 1) * Tm2
        d = n + 1
        q, r = divmod(num, d)
        assert r == 0
        q, r = divmod(q, d)
        assert r == 0
        q, r = divmod(q, d)
        assert r == 0, "T(%d) is not an integer" % (n + 1)
        Tm2, Tm1, T = Tm1, T, q
        m = n + 1
        # store what later steps need: T(m) mod p^2 for primes p <= N/m
        if 2 * m <= N:
            k = N // m
            if T.bit_length() <= 3 * k:      # L_m has roughly 2*theta(k)/ln2 ~ 2.9k bits
                stored[m] = T
            else:
                stored[m] = T % L_of(m)
        # tests: for each prime p | m, compare T(m) with T(m/p) modulo p^2
        x = m
        ps = []
        while x > 1:
            p = spf[x]
            ps.append(p)
            while x % p == 0:
                x //= p
        if ps:
            mod = 1
            for p in ps:
                mod *= p * p
            tm = T % mod
            for p in ps:
                nn = m // p
                tested[p] += 1
                if p not in first_fail and (tm - stored[nn]) % (p * p) != 0:
                    first_fail[p] = nn
        if progress and m % 20000 == 0:
            print("n = %d  bits(T) = %d  %.1fs" % (m, T.bit_length(), time.time() - t0), flush=True)
    return primes, first_fail, tested, time.time() - t0


if __name__ == "__main__":
    N = int(float(sys.argv[1])) if len(sys.argv) > 1 else 100000
    primes, first_fail, tested, secs = run(N)
    good = [p for p in primes if p not in first_fail]
    print("N =", N, " primes tested:", len(primes), " seconds: %.1f" % secs)
    print("primes p <= N with T(pn) = T(n) mod p^2 for ALL n <= N/p:", [(p, tested[p]) for p in good])
    good_big = [p for p in good if tested[p] >= 1]
    from collections import Counter
    c = Counter(first_fail.values())
    print("distribution of the least failing n over the other primes (n: count):", sorted(c.items())[:12])
    out = {"N": N, "seconds": round(secs, 1),
           "primes_without_failure": [{"p": p, "n_tested": tested[p]} for p in good],
           "least_failing_n": {str(p): first_fail[p] for p in primes if p in first_fail and (p < 10 ** 4 or first_fail[p] > 1)},
           "num_primes": len(primes)}
    json.dump(out, open("t11_N%d.json" % N, "w"))

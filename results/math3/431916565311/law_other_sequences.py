"""Does the law  T(pn) = T(n) + n T(n-1) (T(p) - T(1))  (mod p^2)  also hold for the
other integer self-starting sequences of Table 7 of Cooper's paper?
(n+1)^3 T(n+1) = (2n+1)(a n^2 + a n + b) T(n) + n (c n^2 + d) T(n-1) + e n (2n-1)(n-1) T(n-2), T(0)=1."""
import sys, json

SEQS = {"T11": (10, 4, -56, -8, 22), "T14A": (3, 1, 47, 4, 14), "T14B": (11, 5, -121, -20, 98),
        "T15A": (7, 3, -29, -4, 30), "T15B": (-17, -9, -389, -76, -750), "T24": (4, 2, 16, 4, -64)}


def seq(params, N):
    a, b, c, d, e = params
    T = [1]
    for n in range(N):
        num = (2 * n + 1) * (a * n * n + a * n + b) * T[n]
        if n >= 1:
            num += n * (c * n * n + d) * T[n - 1]
        if n >= 2:
            num += e * n * (2 * n - 1) * (n - 1) * T[n - 2]
        q, r = divmod(num, (n + 1) ** 3)
        assert r == 0, (params, n)
        T.append(q)
    return T


def primes_upto(n):
    s = [True] * (n + 1)
    s[0] = s[1] = False
    for i in range(2, int(n ** 0.5) + 1):
        if s[i]:
            for j in range(i * i, n + 1, i):
                s[j] = False
    return [i for i in range(n + 1) if s[i]]


if __name__ == "__main__":
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 6000
    out = {}
    for name, params in SEQS.items():
        T = seq(params, N)
        fails = []
        pairs = 0
        good = []
        for p in primes_upto(N):
            cp = T[p] - T[1]
            if cp % (p * p) == 0:
                good.append(p)
            for n in range(2, N // p + 1):
                pairs += 1
                if (T[p * n] - T[n] - n * T[n - 1] * cp) % (p * p) != 0:
                    fails.append((p, n))
        fp = sorted({p for p, n in fails})
        print(name, "first terms", T[:6], "| pairs (p,n>=2) tested:", pairs, "| failures:", len(fails), "at primes", fp[:10],
              "| primes p <= %d with T(p)=T(1) mod p^2:" % N, good)
        out[name] = {"params": params, "pairs_tested": pairs, "failures": len(fails), "failing_primes": fp,
                     "primes_with_T(p)=T(1)_mod_p^2": good}
    json.dump({"N": N, "results": out}, open("law_other_sequences_N%d.json" % N, "w"), indent=1)

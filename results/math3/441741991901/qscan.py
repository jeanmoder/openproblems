"""Exact verification of Conjecture 1 of Gatzweiler-Krattenthaler on a region.

usage:  python qscan.py A n0 n1 [all]      all 1<=l<k<=n/2 with n0 <= n <= n1
        python qscan.py B k0 k1 [all]      all k0 <= k <= k1, 2k <= n <= 2k*floor((k-1)/2)+k-l
By default only the triples not covered by a published proof are examined:
   3 <= l <= k-4   (l<=2 and l>=k-3 are proved in arXiv:2502.06032)  and
   n <= 2k*floor((k-1)/2) + k - l   (larger n: Cor. 3.10 of arXiv:2603.22226).
With the word "all" every triple for which the quotient is a polynomial is examined.

Method (exact, Python integers in numpy object arrays): for fixed (n,k),
S_k = 1 and S_l = S_{l+1} * (1 - q^{n-l}) / (1 - q^{l+1}) as power series
truncated at the largest half-degree needed; at every l where the quotient is
a polynomial the coefficients of degree <= floor(D_l/2) are tested
(D_l = (k-l)(n-k-l); the polynomial is palindromic).
"""
import sys, json, time
import numpy as np
from qbin import polynomial_ls


def gly_bound(k, l):
    return 2 * k * ((k - 1) // 2) + k - l


def exact_scan_nk(n, k, ls):
    """ls: list of l (all < k) to test.  Returns list of (l, min coefficient, number of zero coefficients in the lower half)."""
    lmin = min(ls)
    want = set(ls)
    Hmax = (k - lmin) * (n - k - lmin) // 2
    c = np.zeros(Hmax + 1, dtype=object)
    c[0] = 1
    out = []
    m = Hmax + 1
    for l in range(k - 1, lmin - 1, -1):
        i = n - l
        if i <= Hmax:
            c[i:] = c[i:] - c[:-i]
        j = l + 1
        if j <= Hmax:
            pad = (-m) % j
            a = np.concatenate([c, np.zeros(pad, dtype=object)]) if pad else c
            a = np.add.accumulate(a.reshape(-1, j), axis=0)
            c = a.reshape(-1)[:m]
        if l in want:
            H = (k - l) * (n - k - l) // 2
            seg = c[:H + 1]
            mn = min(seg)
            out.append((l, mn, int(np.count_nonzero(seg == 0))))
    return out


def select(n, k, mode_all):
    ls = polynomial_ls(n, k)
    if not mode_all:
        ls = ls[(ls >= 3) & (ls <= k - 4)]
        ls = ls[n <= 2 * k * ((k - 1) // 2) + k - ls]
    return ls.tolist()


def main():
    region, a, b = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    mode_all = len(sys.argv) > 4 and sys.argv[4] == "all"
    t0 = time.time()
    ntr = 0
    npairs = 0
    neg = []
    minmin = None
    maxdeg = 0
    if region == "A":
        pairs = ((n, k) for n in range(a, b + 1) for k in range(2, n // 2 + 1))
    else:
        pairs = ((n, k) for k in range(a, b + 1) for n in range(2 * k, gly_bound(k, 1) + 1))
    last = time.time()
    for n, k in pairs:
        ls = select(n, k, mode_all)
        if not ls:
            continue
        npairs += 1
        for l, mn, nz in exact_scan_nk(n, k, ls):
            ntr += 1
            maxdeg = max(maxdeg, (k - l) * (n - k - l))
            if minmin is None or mn < minmin:
                minmin = mn
            if mn < 0:
                neg.append((n, k, l, int(mn)))
                print("NEGATIVE COEFFICIENT:", n, k, l, mn, flush=True)
        if time.time() - last > 120:
            last = time.time()
            print("  at (n,k)=(%d,%d): triples %d, %.0fs" % (n, k, ntr, time.time() - t0), flush=True)
    res = {"region": region, "from": a, "to": b, "mode": "all" if mode_all else "unproved_only",
           "pairs_nk_examined": npairs, "polynomial_triples_checked": ntr,
           "min_coefficient_found": int(minmin) if minmin is not None else None,
           "max_degree": maxdeg, "negative": neg, "seconds": round(time.time() - t0, 1)}
    print(json.dumps(res))
    json.dump(res, open("scan_%s_%d_%d_%s.json" % (region, a, b, res["mode"]), "w"))


if __name__ == "__main__":
    main()

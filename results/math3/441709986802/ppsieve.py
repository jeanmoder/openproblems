"""Sums of at most five prime powers p^k, k >= 2  (Stricker, arXiv:2508.01686).

Notation.  P = {p^k : p prime, k >= 2} = {4, 8, 9, 16, 25, 27, 32, 49, ...}.
B_m = set of integers that are a sum of at least 1 and at most m elements of P.
The conjecture ("Conjecture 1" of the paper) says: every n > 23 is a sum of m
elements of P with 2 <= m <= 5, i.e. n is in  B_4 + P.  (The abstract says "at
most five", which is implied.)

Part 1 (this file, function low_range): bitset computation of B_1..B_4 on
[0, M) and a check that every n in [24, M) lies in B_4 + P.
Bitsets are numpy uint64 arrays, bit i of the array = integer i.
"""
import sys, time, json
import numpy as np


def primes_upto(n):
    s = np.ones(n + 1, dtype=bool)
    s[:2] = False
    for i in range(2, int(n ** 0.5) + 1):
        if s[i]:
            s[i * i::i] = False
    return np.flatnonzero(s)


def prime_powers(M):
    """Sorted list of all p^k < M with k >= 2 (python ints)."""
    out = set()
    for p in primes_upto(int(M ** 0.5) + 2).tolist():
        q = p * p
        while q < M:
            out.add(q)
            q *= p
    return sorted(out)


def to_bitset(values, nwords):
    b = np.zeros(nwords, dtype=np.uint64)
    v = np.asarray(values, dtype=np.int64)
    np.bitwise_or.at(b, v >> 6, np.uint64(1) << (v & 63).astype(np.uint64))
    return b


def shift_or(dst, src, q, tmp):
    """dst |= (src << q) for bitsets (bits shifted beyond the end are dropped)."""
    a, b = divmod(q, 64)
    n = len(src)
    if a >= n:
        return
    if b == 0:
        np.bitwise_or(dst[a:], src[:n - a], out=dst[a:])
        return
    t = tmp[:n - a]
    np.left_shift(src[:n - a], np.uint64(b), out=t)
    np.bitwise_or(dst[a:], t, out=dst[a:])
    if a + 1 < n:
        t = tmp[:n - a - 1]
        np.right_shift(src[:n - a - 1], np.uint64(64 - b), out=t)
        np.bitwise_or(dst[a + 1:], t, out=dst[a + 1:])


def zero_bits(b, M):
    """Sorted array of all i in [0, M) whose bit is 0."""
    out = []
    nw = len(b)
    step = 1 << 20
    for s in range(0, nw, step):
        chunk = b[s:s + step]
        idx = np.flatnonzero(chunk != np.uint64(0xFFFFFFFFFFFFFFFF))
        if len(idx):
            words = chunk[idx]
            bits = np.unpackbits(words.view(np.uint8).reshape(-1, 8), axis=1, bitorder="little")
            r, c = np.nonzero(bits == 0)
            out.append((idx[r].astype(np.int64) + s) * 64 + c)
    z = np.sort(np.concatenate(out)) if out else np.zeros(0, dtype=np.int64)
    return z[z < M]


def low_range(M, verbose=True):
    t0 = time.time()
    P = prime_powers(M)
    nw = (M + 63) // 64
    tmp = np.empty(nw, dtype=np.uint64)
    B = to_bitset(P, nw)                      # B_1
    counts = {}
    levels = [B.copy()]
    for m in (2, 3, 4):
        new = levels[-1].copy()
        for q in P:
            shift_or(new, levels[-1], q, tmp)
        levels.append(new)
        if verbose:
            print("B_%d done, %.1fs" % (m, time.time() - t0), flush=True)
        if m >= 3:
            levels[-2] = None                 # free memory (B_2 is no longer needed)
    B4 = levels[-1]
    X4 = zero_bits(B4, M)                     # integers in [0,M) that are NOT a sum of 1..4 prime powers
    # level 5: n in B_4 + P ?  OR shifts by the smallest prime powers until everything >= 24 is covered
    C = np.zeros(nw, dtype=np.uint64)
    used = 0
    miss = None
    for q in P:
        shift_or(C, B4, q, tmp)
        used += 1
        if used in (8, 16, 32, 64, 128, 256) or used == len(P):
            miss = zero_bits(C, M)
            if verbose:
                print("after %d shifts: %d integers of [0,%d) not yet in B_4+P" % (used, len(miss), M), flush=True)
            if len(miss) and miss.max() <= 23:
                break
    if miss is None:
        miss = zero_bits(C, M)
    return {"M": M, "num_prime_powers": len(P), "X4": X4, "not_2_to_5": miss, "shifts_used_level5": used,
            "B4": B4, "seconds": time.time() - t0}


if __name__ == "__main__":
    M = int(float(sys.argv[1])) if len(sys.argv) > 1 else 10 ** 7
    r = low_range(M)
    X4 = r["X4"]
    positive_exceptions = X4[X4 > 0]
    print("M =", M, "prime powers below M:", r["num_prime_powers"])
    print("integers in [1,M) that are not a sum of 1..4 prime powers:", len(positive_exceptions),
          "largest:", int(positive_exceptions[-1]) if len(positive_exceptions) else None)
    print("integers in [0,M) that are not a sum of 2..5 prime powers:", r["not_2_to_5"].tolist())
    print("seconds: %.1f" % r["seconds"])
    np.save("X4_M%d.npy" % M, X4)

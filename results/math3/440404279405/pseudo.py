"""Generalized pseudostandard words and string attractors.

Definitions follow Dvorakova & Hendrychova, "String attractors of Rote
sequences", DMTCS 26:3 (2024) #2, arXiv:2308.00850v5:
  R(w) = reversal,  E(w) = reversal with 0 and 1 exchanged,
  w^R = shortest palindrome with prefix w, w^E = shortest antipalindrome with
  prefix w,  w_0 = empty word,  w_{n+1} = (w_n delta_{n+1})^{theta_{n+1}},
  a string attractor of w = w_0...w_{n-1} is a set G of positions such that
  every non-empty factor of w has an occurrence containing an element of G.
Words are Python strings over '0','1'; positions are 0-based.
"""
from itertools import combinations

COMP = {"0": "1", "1": "0"}


def R(w):
    return w[::-1]


def E(w):
    return "".join(COMP[c] for c in reversed(w))


def is_pal(w):
    return w == R(w)


def is_antipal(w):
    return w == E(w)


def closure_by_definition(w, theta):
    """Shortest word fixed by theta (R or E) having w as a prefix, found by
    trying all lengths m = |w|, |w|+1, ... : a theta-fixed word of length m
    with prefix w exists iff w is consistent with the mirror constraints, and
    then (for m <= 2|w|) it is unique."""
    n = len(w)
    for m in range(n, 2 * n + 1):
        cand = list(w) + [None] * (m - n)
        ok = True
        for i in range(m):
            j = m - 1 - i
            ci = cand[i]
            if ci is None:
                continue
            want = ci if theta == "R" else COMP[ci]
            if cand[j] is None:
                cand[j] = want
            elif cand[j] != want:
                ok = False
                break
        if ok and all(c is not None for c in cand):
            v = "".join(cand)
            assert v.startswith(w) and (is_pal(v) if theta == "R" else is_antipal(v))
            return v
    raise AssertionError("no closure found")


def closure_by_suffix(w, theta):
    """w^theta = v x theta(v) where w = v x and x is the longest theta-fixed
    suffix of w (possibly empty)."""
    f = R if theta == "R" else E
    for start in range(len(w) + 1):
        x = w[start:]
        if x == f(x):
            v = w[:start]
            return v + x + f(v)


def words(delta, theta, closure=closure_by_suffix):
    """Return [w_1, ..., w_n] for the directive bi-sequence prefixes given."""
    w = ""
    out = []
    for d, t in zip(delta, theta):
        w = closure(w + d, t)
        out.append(w)
    return out


# ---------- attractors ---------------------------------------------------
def factor_cover_masks(w):
    """For every distinct non-empty factor f of w, the bitmask C(f) of the
    positions lying in at least one occurrence of f.  A set G is an attractor
    iff it meets every C(f)."""
    n = len(w)
    cover = {}
    for L in range(1, n + 1):
        block = (1 << L) - 1
        for i in range(n - L + 1):
            f = w[i:i + L]
            cover[f] = cover.get(f, 0) | (block << i)
    return cover


def minimal_masks(masks):
    """Inclusion-minimal elements of a collection of bitmasks."""
    ms = sorted(set(masks), key=lambda m: bin(m).count("1"))
    keep = []
    for m in ms:
        if not any(k & m == k for k in keep):
            keep.append(m)
    return keep


def is_attractor(w, G):
    """Direct check from the definition (no bitmasks): every distinct factor
    has an occurrence [i, i+L) containing a position of G."""
    n = len(w)
    Gs = sorted(G)
    seen_ok = {}
    for L in range(1, n + 1):
        for i in range(n - L + 1):
            f = w[i:i + L]
            hit = any(i <= g < i + L for g in Gs)
            seen_ok[f] = seen_ok.get(f, False) or hit
    return all(seen_ok.values())


def has_attractor_of_size(w, s, masks=None):
    """Exhaustive: is some s-subset of positions an attractor?  Returns a
    witness tuple or None."""
    n = len(w)
    if masks is None:
        masks = minimal_masks(factor_cover_masks(w).values())
    for G in combinations(range(n), s):
        g = 0
        for p in G:
            g |= 1 << p
        if all(g & m for m in masks):
            return G
    return None


def min_attractor_bb(w, upper=None):
    """Exact minimum attractor size by branch and bound on the hitting-set
    formulation: pick an un-hit set C(f) with fewest positions and branch on
    which of its positions enters G.  Returns (size, witness)."""
    masks = minimal_masks(factor_cover_masks(w).values())
    n = len(w)
    best = [n + 1 if upper is None else upper + 1, None]

    def lower_bound(rem):
        # greedy packing of pairwise disjoint un-hit sets
        used = 0
        lb = 0
        for m in rem:
            if m & used == 0:
                used |= m
                lb += 1
        return lb

    def rec(chosen, k, rem):
        if not rem:
            if k < best[0]:
                best[0], best[1] = k, chosen
            return
        if k + lower_bound(rem) >= best[0]:
            return
        m = min(rem, key=lambda x: bin(x).count("1"))
        banned = 0
        p = 0
        mm = m
        while mm:
            if mm & 1:
                bit = 1 << p
                # positions tried earlier in this branch are excluded (banned)
                rec(chosen | bit, k + 1, [r & ~banned for r in rem if not r & bit])
                banned |= bit
                if any((r & ~banned) == 0 for r in rem):
                    break
            mm >>= 1
            p += 1

    rec(0, 0, masks)
    wit = tuple(i for i in range(n) if best[1] is not None and best[1] >> i & 1)
    return best[0], wit

"""Dihedral shuffle squares (Grytczuk, Pawlik, Pleszczynski, "Variations on
shuffle squares", arXiv:2308.13882v2, Section 2.3).

Definitions used (from the paper):
  * a word is even if every letter occurs an even number of times;
  * for a permutation g of [n] and a word X = x_1...x_n, g(X) = x_{g_1}...x_{g_n};
  * U and V are g-similar if U = g(V) or V = g(U);
  * W (of length 2n) is a shuffle g-square if it can be split into two disjoint
    subwords (subsequences) that are g-similar;
  * D_n = the 2n permutations of [n] that are symmetries of the regular n-gon
    with vertices 1..n in cyclic order: rotations i -> i+c and reflections
    i -> c-i (mod n);  a dihedral shuffle square is a shuffle g-square with g in D_n.
Hence W is a dihedral shuffle square iff W splits into subwords U, V of length
n such that V is a cyclic rotation of U or a cyclic rotation of the reversal of U.
Conjecture 2 of the paper: every even ternary word is a dihedral shuffle square.
"""
from itertools import combinations, product


def dihedral_orbit(U):
    n = len(U)
    out = set()
    R = U[::-1]
    for c in range(max(n, 1)):
        out.add(U[c:] + U[:c])
        out.add(R[c:] + R[:c])
    return out


def is_dss_bruteforce(W):
    """Definition-level test: all splits into two subwords of equal length
    (position 0 in U, w.l.o.g.) and explicit orbit membership.
    Returns a witness (positions of U, U, V) or None."""
    L = len(W)
    if L % 2:
        return None
    n = L // 2
    if n == 0:
        return ((), "", "")
    for rest in combinations(range(1, L), n - 1):
        pos = (0,) + rest
        s = set(pos)
        U = "".join(W[i] for i in pos)
        V = "".join(W[i] for i in range(L) if i not in s)
        if V in dihedral_orbit(U):
            return (pos, U, V)
    return None


def is_dss_dfs(W):
    """Independent second method: for each of the 2n dihedral permutations
    sigma (V[m] = U[sigma(m)]), depth-first assignment of the letters of W,
    left to right, to the next free position of U or of V, checking each
    equality as soon as both of its positions are filled.  The first letter is
    put in U (w.l.o.g., since D_n is closed under inverses).
    Returns (kind, c, positions of U) or None."""
    L = len(W)
    n = L // 2
    if n == 0:
        return ("rot", 0, ())
    half = {a: W.count(a) // 2 for a in set(W)}
    if any(W.count(a) % 2 for a in set(W)):
        return None
    for kind in ("rot", "ref"):
        for c in range(n):
            if kind == "rot":
                sig = [(m + c) % n for m in range(n)]
            else:
                sig = [(c - m) % n for m in range(n)]
            inv = [0] * n
            for m, t in enumerate(sig):
                inv[t] = m                      # U index t  <->  V index inv[t]
            U = [None] * n
            V = [None] * n
            cu = dict.fromkeys(half, 0)
            cv = dict.fromkeys(half, 0)
            upos = []

            def rec(p, i, j):
                if p == L:
                    return True
                x = W[p]
                if i < n and cu[x] < half[x] and (inv[i] >= j or V[inv[i]] == x):
                    U[i] = x
                    cu[x] += 1
                    upos.append(p)
                    if rec(p + 1, i + 1, j):
                        return True
                    upos.pop()
                    cu[x] -= 1
                    U[i] = None
                if p > 0 and j < n and cv[x] < half[x] and (sig[j] >= i or U[sig[j]] == x):
                    V[j] = x
                    cv[x] += 1
                    if rec(p + 1, i, j + 1):
                        return True
                    cv[x] -= 1
                    V[j] = None
                return False

            if rec(0, 0, 0):
                return (kind, c, tuple(upos))
    return None


def even_words(L, k=3, canonical=True):
    """All even words of length L over {0..k-1}; with canonical=True only the
    words whose letters appear in the order 0,1,2,... of first occurrence
    (one representative per class under permutations of the alphabet)."""
    alphabet = "0123456789"[:k]
    for t in product(alphabet, repeat=L):
        w = "".join(t)
        if any(w.count(a) % 2 for a in alphabet):
            continue
        if canonical:
            seen = []
            for ch in w:
                if ch not in seen:
                    seen.append(ch)
            if seen != sorted(seen) or (seen and seen[0] != "0") or any(int(b) != i for i, b in enumerate(seen)):
                continue
        yield w

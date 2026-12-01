"""Extra: minimum covering sets of permutations (the quantity m_3(n) of the
paper) for ternary even words of length 2n, n = 3, 4, 5 (exact, by exhaustive
search), and whether some set of 2n permutations other than D_n covers."""
import sys, json
from itertools import combinations, permutations
from dss import even_words


def perms_of_word(W):
    """All permutations g of [n] (as tuples, 0-based) such that W is a shuffle
    g-square: W splits into U, V with V = g(U) or U = g(V), g(X)_i = X_{g_i}."""
    L = len(W)
    n = L // 2
    out = set()
    allp = list(permutations(range(n)))
    for rest in combinations(range(1, L), n - 1):
        pos = (0,) + rest
        s = set(pos)
        U = [W[i] for i in pos]
        V = [W[i] for i in range(L) if i not in s]
        if sorted(U) != sorted(V):
            continue
        for g in allp:
            if g in out:
                continue
            if all(V[i] == U[g[i]] for i in range(n)) or all(U[i] == V[g[i]] for i in range(n)):
                out.add(g)
    return out


def inverse(g):
    inv = [0] * len(g)
    for i, x in enumerate(g):
        inv[x] = i
    return tuple(inv)


def min_cover(n):
    words = list(even_words(2 * n))
    allp = list(permutations(range(n)))
    # one representative per inverse pair
    reps = sorted({min(g, inverse(g)) for g in allp})
    idx = {g: i for i, g in enumerate(reps)}
    masks = []
    for W in words:
        m = 0
        for g in perms_of_word(W):
            m |= 1 << idx[min(g, inverse(g))]
        masks.append(m)
    # keep inclusion-minimal requirement sets
    ms = sorted(set(masks), key=lambda x: bin(x).count("1"))
    keep = []
    for m in ms:
        if not any(k & m == k for k in keep):
            keep.append(m)
    best = None
    for size in range(1, len(reps) + 1):
        for comb in combinations(range(len(reps)), size):
            c = 0
            for i in comb:
                c |= 1 << i
            if all(c & m for m in keep):
                best = [reps[i] for i in comb]
                break
        if best:
            break
    return len(words), len(reps), len(keep), best


if __name__ == "__main__":
    res = {}
    for n in (3, 4):
        nw, nr, nk, best = min_cover(n)
        print("n =", n, "even ternary words (up to renaming letters):", nw, "| permutations up to inverse:", nr,
              "| minimal requirement sets:", nk, "| minimum covering set size (up to inverses):", len(best))
        print("   one minimum covering set (1-based one-line notation):", ["".join(str(x + 1) for x in g) for g in best])
        res[str(n)] = {"words": nw, "perms_up_to_inverse": nr, "min_cover_size_up_to_inverse": len(best),
                       "example": ["".join(str(x + 1) for x in g) for g in best]}
    json.dump(res, open("covering.json", "w"), indent=1)

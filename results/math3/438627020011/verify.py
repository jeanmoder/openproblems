"""verify.py - re-derives the headline claim independently:
   the even ternary word 00011022 (length 8) is NOT a dihedral shuffle square,
   so Conjecture 2 of arXiv:2308.13882 is false; the same holds for
   W_m = 0^(2m+1) 1 1 0 2 2 for every m >= 1 (checked here for m <= 9), and
   lengths <= 6 contain no counterexample.
Exits non-zero if any check fails.  Runtime: well under two minutes."""
import sys
from itertools import combinations, permutations, product

FAIL = []


def check(cond, msg):
    print(("ok   " if cond else "FAIL ") + msg)
    if not cond:
        FAIL.append(msg)


# ---- definitions, written out again from scratch (no import from dss.py) ----
def apply_perm(g, X):
    """g(X) = x_{g_1} ... x_{g_n}  (g is a tuple of 1-based indices)."""
    return "".join(X[i - 1] for i in g)


def dihedral_group(n):
    """Symmetries of the regular n-gon with vertices 1..n in cyclic order, as
    permutations of [n] in one-line notation."""
    G = set()
    for c in range(n):
        G.add(tuple((i + c) % n + 1 for i in range(n)))        # rotations
        G.add(tuple((c - i) % n + 1 for i in range(n)))        # reflections
    return G


def splits(W):
    L = len(W)
    n = L // 2
    for pos in combinations(range(L), n):
        s = set(pos)
        yield "".join(W[i] for i in pos), "".join(W[i] for i in range(L) if i not in s)


def is_dihedral_shuffle_square(W):
    n = len(W) // 2
    G = dihedral_group(n)
    for U, V in splits(W):
        if sorted(U) != sorted(V):
            continue
        if any(apply_perm(g, U) == V or apply_perm(g, V) == U for g in G):
            return True
    return False


# 1. the group
check(len(dihedral_group(4)) == 8 and len(dihedral_group(5)) == 10 and len(dihedral_group(7)) == 14, "|D_n| = 2n for n = 4, 5, 7")
check(dihedral_group(3) == set(permutations((1, 2, 3))), "D_3 = S_3 (as stated in the paper)")

# 2. the counterexample, by the definition
W = "00011022"
check(all(W.count(a) % 2 == 0 for a in "012"), "00011022 is an even ternary word")
pairs = {frozenset((U, V)) for U, V in splits(W) if sorted(U) == sorted(V)}
check(pairs == {frozenset(("0012", "0102"))}, "every balanced split of 00011022 gives the pair {0012, 0102}: %s" % [sorted(p) for p in pairs])
orbit = {apply_perm(g, "0012") for g in dihedral_group(4)}
check(len(orbit) == 8 and "0102" not in orbit, "the D_4-orbit of 0012 has 8 words and does not contain 0102: %s" % sorted(orbit))
check(not is_dihedral_shuffle_square(W), "00011022 is not a dihedral shuffle square (all 70 splits x 8 permutations)")

# 3. second, independent method (depth-first search over assignments, module dss.py)
import dss
check(dss.is_dss_dfs(W) is None and dss.is_dss_bruteforce(W) is None, "second method (dss.is_dss_dfs) agrees")

# 4. the infinite family W_m = 0^(2m+1) 1 1 0 2 2
ok_family = True
for m in range(1, 10):
    Wm = "0" * (2 * m + 1) + "110" + "22"
    n = m + 3
    if dss.is_dss_dfs(Wm) is not None:
        ok_family = False
    if m <= 5:                     # definition-level check, all splits
        prs = {frozenset((U, V)) for U, V in splits(Wm) if sorted(U) == sorted(V)}
        A, B = "0" * (m + 1) + "12", "0" * m + "102"
        if prs != {frozenset((A, B))} or is_dihedral_shuffle_square(Wm):
            ok_family = False
        # the invariant used in the proof: cyclic distance between the letters 1 and 2
        def cd(X):
            d = abs(X.index("1") - X.index("2"))
            return min(d, len(X) - d)
        inv_ok = all(cd(apply_perm(g, A)) == cd(A) for g in dihedral_group(n)) and cd(A) == 1 and cd(B) == 2
        if not inv_ok:
            ok_family = False
check(ok_family, "W_m = 0^(2m+1) 110 22 is not a dihedral shuffle square for m = 1..9 (m <= 5 also by all splits)")

# 5. census of short lengths by both methods
def even_canonical(L):
    for t in product("012", repeat=L):
        w = "".join(t)
        if any(w.count(a) % 2 for a in "012"):
            continue
        first = []
        for ch in w:
            if ch not in first:
                first.append(ch)
        if first == sorted(first) and first[0] == "0" and all(int(b) == i for i, b in enumerate(first)):
            yield w

expected = {2: (1, 0), 4: (4, 0), 6: (31, 0), 8: (274, 8), 10: (2461, 170)}
for L, (tot, nbad) in expected.items():
    ws = list(even_canonical(L))
    bad_dfs = [w for w in ws if dss.is_dss_dfs(w) is None]
    good = len(ws) == tot and len(bad_dfs) == nbad
    if L <= 8:
        bad_def = [w for w in ws if not is_dihedral_shuffle_square(w)]
        good = good and bad_def == bad_dfs
    check(good, "length %d: %d even ternary words up to renaming, %d are not dihedral shuffle squares" % (L, len(ws), len(bad_dfs)))

# 6. positive controls
check(is_dihedral_shuffle_square("012210") and dss.is_dss_dfs("012210")[0] == "ref", "012210 is a dihedral shuffle square (by a reflection only)")
def cyclic_ok(Wb):
    n = len(Wb) // 2
    rots = [tuple((i + c) % n + 1 for i in range(n)) for c in range(n)]
    return any(sorted(U) == sorted(V) and any(apply_perm(g, U) == V for g in rots) for U, V in splits(Wb))
okb = True
for L in (2, 4, 6, 8, 10):
    for t in product("01", repeat=L):
        w = "".join(t)
        if w.count("0") % 2 == 0 and w.count("1") % 2 == 0 and not cyclic_ok(w):
            okb = False
check(okb, "control: every even binary word of length <= 10 is a cyclic shuffle square (Theorem 2 of the paper)")
check(not cyclic_ok("012210"), "control: 012210 is not a cyclic shuffle square (paper, Section 2.3)")

print()
if FAIL:
    print("VERIFICATION FAILED:", FAIL)
    sys.exit(1)
print("VERIFIED: Conjecture 2 (every even ternary word is a dihedral shuffle square) is false; 00011022 is a counterexample.")

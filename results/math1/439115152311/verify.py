#!/usr/bin/env python3
"""verify.py -- independent re-derivation of the headline claim

    "the conjugacy class graph of S_n is non-planar for every n >= 5
     (and planar for n <= 4)"

for the graph of Kumar & Patra (vertices: non-central classes; edge iff the
two class sizes are not coprime).  Exits non-zero if any check fails.

Checks
 1. class sizes of S_n from the formula n!/z_lambda agree with class sizes
    obtained by listing all permutations and conjugating (n = 3..7);
 2. Lemma 1: a cycle type with a part k >= 3 of multiplicity exactly one has
    an even class (all partitions of n <= 30);
 3. Theorem 1: the five witness cycle types are distinct, non-central and of
    even size for 5 <= n <= 400, with the class sizes recomputed from the
    binomial closed forms used in the proof;
 4. the whole graph for 3 <= n <= 12: networkx planarity test says planar
    exactly for n = 3, 4; the five witnesses span a K5;
 5. the definition reproduces the two statements of the source abstract:
    D_n non-planar exactly for n = 8 and n >= 11; Q_4n exactly for n = 4 and
    n >= 6 (all n up to 24);
 6. side remark of RESULT.md: S_5 x S_7 has two non-central classes of
    coprime sizes (10 and 21).
"""
import sys
import warnings
from math import comb, factorial, gcd

warnings.filterwarnings('ignore')
import conj   # noqa: E402

fails = []


def check(cond, msg):
    if not cond:
        fails.append(msg)
        print('FAIL:', msg)


# 1 ---------------------------------------------------------------------------
for n in range(3, 8):
    a = conj.sn_classes_bruteforce(n)
    b = sorted(conj.sn_noncentral_classes(n).values())
    check(a == b, f'class sizes of S_{n} (brute force vs formula)')
    # exactly one central class for n >= 3
    check(len(b) == len(list(conj.partitions(n))) - 1, f'centre of S_{n} trivial')
print('1 ok: class-size formula agrees with brute-force conjugation, n=3..7')

# 2 ---------------------------------------------------------------------------
cnt = 0
for n in range(1, 31):
    for lam in conj.partitions(n):
        if any(k >= 3 and lam.count(k) == 1 for k in set(lam)):
            cnt += 1
            check(conj.class_size(lam) % 2 == 0, f'Lemma 1 fails for {lam}')
print(f'2 ok: Lemma 1 on {cnt} cycle types (n<=30)')

# 3 ---------------------------------------------------------------------------
for n in range(5, 401):
    W = conj.witness_types(n)
    check(len(set(W)) == 5, f'witness types not distinct, n={n}')
    sizes = [conj.class_size(t) for t in W]
    closed = [2 * comb(n, 3), 6 * comb(n, 4), 24 * comb(n, 5),
              2 * comb(n, 3) * comb(n - 3, 2),
              comb(5, 2) if n == 5 else 6 * comb(n, 4) * comb(n - 4, 2)]
    check(sizes == closed, f'closed forms, n={n}')
    check(all(s % 2 == 0 and s > 1 for s in sizes), f'witness sizes even, n={n}')
    check(all(gcd(sizes[i], sizes[j]) > 1 for i in range(5) for j in range(i)),
          f'witnesses pairwise adjacent, n={n}')
print('3 ok: five pairwise adjacent classes (all even) for n=5..400')

# 4 ---------------------------------------------------------------------------
for n in range(3, 13):
    cl = conj.sn_noncentral_classes(n)
    types = list(cl)
    G = conj.class_graph([cl[t] for t in types])
    planar = conj.is_planar(G)
    check(planar == (n <= 4), f'planarity of Gamma(S_{n}) is {planar}')
    if n >= 5:
        idx = [types.index(t) for t in conj.witness_types(n)]
        H = G.subgraph(idx)
        check(H.number_of_edges() == 10, f'witnesses do not span K5, n={n}')
        check(not conj.is_planar(H), f'K5 reported planar?? n={n}')
        v, e = G.number_of_nodes(), G.number_of_edges()
        check(e == v * (v - 1) // 2, f'Gamma(S_{n}) not complete')
print('4 ok: Gamma(S_n) planar for n=3,4; non-planar (and complete) for n=5..12')

# 5 ---------------------------------------------------------------------------
D = [n for n in range(3, 25)
     if not conj.is_planar(conj.class_graph(conj.noncentral_class_sizes(*conj.dihedral(n))))]
Q = [n for n in range(2, 25)
     if not conj.is_planar(conj.class_graph(conj.noncentral_class_sizes(*conj.dicyclic(n))))]
check(D == [8] + list(range(11, 25)), f'D_n non-planar set {D}')
check(Q == [4] + list(range(6, 25)), f'Q_4n non-planar set {Q}')
print('5 ok: definition reproduces the abstract (D_n: n=8, n>=11; Q_4n: n=4, n>=6)')

# 6 ---------------------------------------------------------------------------
s5 = conj.class_size((2, 1, 1, 1))
s7 = conj.class_size((2, 1, 1, 1, 1, 1))
check((s5, s7) == (10, 21) and gcd(s5, s7) == 1, 'S5 x S7 remark')
print('6 ok: transposition classes of S_5 and S_7 have coprime sizes 10 and 21')

if fails:
    print(f'{len(fails)} CHECK(S) FAILED')
    sys.exit(1)
print('ALL CHECKS PASSED')

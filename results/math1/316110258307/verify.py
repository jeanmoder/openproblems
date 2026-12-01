#!/usr/bin/env python3
"""verify.py -- re-derives the headline claim

    |Aut(T_{n,h})| = (n!)^((n^h - 1)/(n - 1))     for all n >= 2, h >= 1

(Conjecture 2.5 of Rahmadani-Sulandra-Damiatun) on every small case that can be
reached, and tests every step of the proof in RESULT.md.  Exits non-zero on
any failure.  Runs in well under two minutes.

 1. Definition 2.1: T_{n,h} has (n^h-1)/(n-1) internal vertices and n^h leaves.
 2. Step 1 of the proof: the root is the only vertex of degree n, and the
    only centre, of T_{n,h}.
 3. Brute force: enumerate ALL adjacency-preserving bijections with VF2 and
    compare the number with the formula; check that each one fixes the root
    and preserves depth (Steps 1-2).
 4. An exact automorphism counter for arbitrary trees agrees with VF2 on every
    tree with at most 9 vertices (so it can be trusted on larger trees) ...
 5. ... and agrees with the formula for all 2 <= n <= 10, 1 <= h <= 6 with at
    most 60000 vertices.
 6. Step 3 of the proof: a(h) = n! * a(h-1)^n and exponent 1+n+...+n^(h-1).
 7. Remarks: the formula fails for n = 1 and for a 'full' binary tree whose
    leaves are not all on the last level (why Definition 2.1 matters).
"""
import sys
import warnings
from math import factorial

warnings.filterwarnings('ignore')
import networkx as nx                                           # noqa: E402
from networkx.algorithms.isomorphism import GraphMatcher        # noqa: E402
import tree                                                     # noqa: E402

fails = []


def check(cond, msg):
    if not cond:
        fails.append(msg)
        print('FAIL:', msg)


# 1, 2 ------------------------------------------------------------------------
for n in range(2, 9):
    for h in range(1, 6):
        if (n ** (h + 1) - 1) // (n - 1) > 5000:
            continue
        G, depth = tree.complete_tree(n, h)
        leaves = [v for v in G if G.degree(v) == 1]
        internal = [v for v in G if G.degree(v) > 1]
        check(len(leaves) == n ** h, f'leaves n={n} h={h}')
        check(len(internal) == (n ** h - 1) // (n - 1), f'internal n={n} h={h}')
        check([v for v in G if G.degree(v) == n] == [0], f'root unique degree-n vertex n={n} h={h}')
        check(tree.tree_center(G) == [0], f'root unique centre n={n} h={h}')
        if G.number_of_nodes() <= 400:
            check(nx.center(G) == [0], f'root unique centre (networkx) n={n} h={h}')
print('1,2 ok: vertex counts of Definition 2.1; root = unique vertex of degree n = unique centre')

# 3 ---------------------------------------------------------------------------
for (n, h) in [(2, 1), (2, 2), (2, 3), (2, 4), (3, 1), (3, 2), (4, 1), (5, 1), (6, 1), (7, 1)]:
    G, depth = tree.complete_tree(n, h)
    cnt = 0
    for phi in GraphMatcher(G, G).isomorphisms_iter():
        cnt += 1
        if phi[0] != 0 or any(depth[phi[v]] != depth[v] for v in G):
            check(False, f'automorphism moving the root or a level, n={n} h={h}')
            break
    check(cnt == tree.formula(n, h), f'VF2 count {cnt} != formula {tree.formula(n, h)} n={n} h={h}')
    print(f'   T_({n},{h}): {cnt} automorphisms enumerated = ({n}!)^{(n**h-1)//(n-1)}')
print('3 ok: exhaustive enumeration agrees with the formula; every automorphism fixes the root')

# 3b --------------------------------------------------------------------------
# theory-free count in the conjectured range n >= 5 (too many automorphisms to
# enumerate): orbit-stabiliser chain built only from VF2 isomorphism searches.
tot = 0
for k in range(2, 9):
    for T in nx.nonisomorphic_trees(k):
        check(tree.count_stabiliser_chain(T) == tree.count_vf2(T),
              f'stabiliser chain on a tree with {k} vertices')
        tot += 1
for H in (nx.petersen_graph(), nx.cycle_graph(7), nx.cubical_graph()):
    check(tree.count_stabiliser_chain(H) == tree.count_vf2(H), 'stabiliser chain on a non-tree')
for (n, h) in [(5, 2), (6, 2), (3, 3), (4, 2), (8, 1)]:
    G, _ = tree.complete_tree(n, h)
    got = tree.count_stabiliser_chain(G)
    check(got == tree.formula(n, h), f'stabiliser chain {got} != formula, n={n} h={h}')
    print(f'   T_({n},{h}): |Aut| = {got} = ({n}!)^{(n**h-1)//(n-1)}  (orbit-stabiliser search)')
print(f'3b ok: search-only orbit-stabiliser count (validated by enumeration on {tot} trees '
      f'and 3 other graphs) confirms n = 5, 6 at height 2')

# 4 ---------------------------------------------------------------------------
tot = 0
for k in range(2, 10):
    for T in nx.nonisomorphic_trees(k):
        check(tree.count_tree_auts(T) == tree.count_vf2(T), f'generic counter on a tree with {k} vertices')
        tot += 1
print(f'4 ok: exact tree-automorphism counter = VF2 enumeration on all {tot} trees with <= 9 vertices')

# 5 ---------------------------------------------------------------------------
cases = 0
for n in range(2, 11):
    for h in range(1, 7):
        if (n ** (h + 1) - 1) // (n - 1) > 60000:
            continue
        G, _ = tree.complete_tree(n, h)
        check(tree.count_tree_auts(G) == tree.formula(n, h), f'counter vs formula n={n} h={h}')
        cases += 1
print(f'5 ok: counted |Aut(T_(n,h))| equals (n!)^((n^h-1)/(n-1)) in {cases} cases (n<=10, h<=6)')

# 6 ---------------------------------------------------------------------------
nrec = 0
for n in range(2, 30):
    a = 1
    e = 0
    for h in range(1, 12):
        e = 1 + n * e                       # exponent recursion e(h) = 1 + n e(h-1)
        check(e == (n ** h - 1) // (n - 1), f'exponent recursion n={n} h={h}')
        if e <= 3000:                       # keep the integers of manageable size
            a = factorial(n) * a ** n       # a(h) = n! * a(h-1)^n
            check(a == factorial(n) ** e == tree.formula(n, h), f'recursion n={n} h={h}')
            nrec += 1
print(f'6 ok: e(h) = 1 + n e(h-1) = (n^h-1)/(n-1) for n<30, h<12; '
      f'a(h) = n! a(h-1)^n = (n!)^e(h) checked as integers in {nrec} cases')

# 7 ---------------------------------------------------------------------------
path = nx.path_graph(4)                      # "T_{1,3}"
check(tree.count_tree_auts(path) == 2 and tree.count_vf2(path) == 2, 'n=1 remark')
B = nx.Graph([(0, 1), (0, 2), (1, 3), (1, 4)])   # full binary tree, height 2, 3 leaves
check(tree.count_vf2(B) == 2 and tree.formula(2, 2) == 8, 'non-perfect full binary tree remark')
print('7 ok: remarks (n = 1; leaves not all on the last level) confirmed')

if fails:
    print(f'{len(fails)} CHECK(S) FAILED')
    sys.exit(1)
print('ALL CHECKS PASSED')

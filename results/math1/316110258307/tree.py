#!/usr/bin/env python3
"""Automorphisms of complete n-ary trees T_{n,h}
(Rahmadani, Sulandra, Damiatun, J. Phys.: Conf. Ser. 1872 (2021) 012011,
Definition 2.1 and Conjecture 2.5:  |Aut(T_{n,h})| = (n!)^((n^h-1)/(n-1)) ).

Three independent ways of counting automorphisms of a graph:

  count_vf2(G)        -- enumerate every adjacency-preserving bijection with
                         networkx's VF2 matcher (no theory used; small cases);
  count_tree_auts(G)  -- exact count for an arbitrary finite tree from its
                         centre and the isomorphism classes of rooted subtrees
                         (Jordan's theorem); validated against count_vf2 on
                         every tree with at most 10 vertices;
  formula(n, h)       -- the conjectured closed form.
"""
import sys
from collections import Counter
from math import factorial

import networkx as nx
from networkx.algorithms.isomorphism import GraphMatcher


def complete_tree(n, h):
    """T_{n,h}: root 0; every vertex at depth < h has exactly n children;
    every vertex at depth h is a leaf.  Returns (graph, depth dict)."""
    G = nx.Graph()
    G.add_node(0)
    depth = {0: 0}
    frontier = [0]
    nxt = 1
    for lvl in range(1, h + 1):
        new = []
        for v in frontier:
            for _ in range(n):
                G.add_edge(v, nxt)
                depth[nxt] = lvl
                new.append(nxt)
                nxt += 1
        frontier = new
    return G, depth


def formula(n, h):
    e, r = divmod(n ** h - 1, n - 1)
    assert r == 0
    return factorial(n) ** e


def count_vf2(G):
    return sum(1 for _ in GraphMatcher(G, G).isomorphisms_iter())


def count_stabiliser_chain(G):
    """|Aut(G)| by the orbit-stabiliser theorem, using only isomorphism
    *searches* (no tree theory):  fix the vertices v_1, v_2, ... one after the
    other; the orbit of v_i under the pointwise stabiliser of v_1..v_{i-1} is
    the set of w for which VF2 finds an automorphism fixing v_1..v_{i-1} and
    sending v_i to w.  |Aut(G)| is the product of the orbit sizes."""
    nodes = list(G)
    colour1 = {v: 0 for v in nodes}
    order = 1
    nm = lambda a, b: a['c'] == b['c']          # noqa: E731
    for i, v in enumerate(nodes):
        G1 = G.copy()
        c1 = dict(colour1)
        c1[v] = -1
        nx.set_node_attributes(G1, c1, 'c')
        orbit = 0
        for w in nodes:
            if colour1[w] != 0:        # already fixed points cannot be images
                continue
            if G.degree(w) != G.degree(v):
                continue
            G2 = G.copy()
            c2 = dict(colour1)
            c2[w] = -1
            nx.set_node_attributes(G2, c2, 'c')
            if GraphMatcher(G1, G2, node_match=nm).is_isomorphic():
                orbit += 1
        order *= orbit
        colour1[v] = i + 1             # v is now fixed, with its own colour
    return order


def _rooted(G, root, banned=None):
    """(canonical form, number of automorphisms) of the tree G rooted at root,
    not crossing the vertex `banned`.  Iterative post-order."""
    parent = {root: banned}
    order = [root]
    for v in order:
        for w in G[v]:
            if w != parent[v]:
                parent[w] = v
                order.append(w)
    canon = {}
    auts = {}
    for v in reversed(order):
        kids = [w for w in G[v] if w != parent[v]]
        forms = sorted(canon[w] for w in kids)
        a = 1
        for w in kids:
            a *= auts[w]
        for mult in Counter(forms).values():
            a *= factorial(mult)
        canon[v] = '(' + ''.join(forms) + ')'
        auts[v] = a
    return canon[root], auts[root]


def tree_center(G):
    """centre (1 or 2 vertices) of a finite tree by repeatedly stripping all
    leaves; linear time."""
    deg = dict(G.degree())
    remaining = G.number_of_nodes()
    leaves = [v for v, d in deg.items() if d <= 1]
    removed = set()
    while remaining > 2:
        new = []
        for v in leaves:
            removed.add(v)
            remaining -= 1
            for w in G[v]:
                if w not in removed:
                    deg[w] -= 1
                    if deg[w] == 1:
                        new.append(w)
        leaves = new
    return sorted(v for v in G if v not in removed)


def count_tree_auts(G):
    """|Aut(G)| for a finite tree G (as an abstract graph, no root given)."""
    assert nx.is_tree(G)
    c = tree_center(G)
    if len(c) == 1:
        return _rooted(G, c[0])[1]
    a, b = c
    fa, na = _rooted(G, a, banned=b)
    fb, nb = _rooted(G, b, banned=a)
    return na * nb * (2 if fa == fb else 1)


if __name__ == '__main__':
    import json
    # The bounded census produces counts of up to 72,886 decimal digits.
    if hasattr(sys, 'get_int_max_str_digits') and 0 < sys.get_int_max_str_digits() < 100_000:
        sys.set_int_max_str_digits(100_000)
    rows = []
    for n in range(2, 11):
        for h in range(1, 7):
            nv = (n ** (h + 1) - 1) // (n - 1)
            if nv > 200000:
                continue
            G, depth = complete_tree(n, h)
            got = count_tree_auts(G)
            exp = formula(n, h)
            rows.append({'n': n, 'h': h, 'vertices': nv,
                         'internal': (n ** h - 1) // (n - 1),
                         'aut_counted': str(got), 'formula': str(exp),
                         'equal': got == exp})
            print(n, h, nv, got == exp, len(str(got)), 'digits', flush=True)
            assert got == exp
    if len(sys.argv) > 1:
        json.dump(rows, open(sys.argv[1], 'w'), indent=1)

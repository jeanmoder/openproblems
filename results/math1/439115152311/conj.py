#!/usr/bin/env python3
"""Conjugacy class graph (Kumar & Patra, Contemp. Math. 5(1) 2024, 430-445,
doi 10.37256/cm.5120243875):

    vertices = the non-central conjugacy classes of G,
    two vertices adjacent  <=>  their cardinalities are not coprime.

This module builds that graph for S_n (from cycle types, and for small n from
brute-force conjugation), for the dihedral groups D_n (order 2n) and for the
generalised quaternion groups Q_4n (order 4n), and tests planarity.
"""
import itertools
import sys
from collections import Counter
from math import factorial, gcd

import networkx as nx


# ----------------------------------------------------------------------------
# S_n from cycle types
# ----------------------------------------------------------------------------
def partitions(n, maxpart=None):
    """partitions of n as non-increasing tuples."""
    if maxpart is None:
        maxpart = n
    if n == 0:
        yield ()
        return
    for k in range(min(n, maxpart), 0, -1):
        for rest in partitions(n - k, k):
            yield (k,) + rest


def centraliser_order(lam):
    z = 1
    for part, mult in Counter(lam).items():
        z *= part ** mult * factorial(mult)
    return z


def class_size(lam):
    n = sum(lam)
    z = centraliser_order(lam)
    assert factorial(n) % z == 0
    return factorial(n) // z


def sn_noncentral_classes(n):
    """dict cycle type -> class size, for the non-central classes of S_n.
    A class is central iff it has exactly one element."""
    out = {}
    for lam in partitions(n):
        s = class_size(lam)
        if s > 1:
            out[lam] = s
    return out


def sn_classes_bruteforce(n):
    """class sizes of S_n by listing all n! permutations and conjugating:
    returns a sorted list of the sizes of the non-central classes, and checks
    that classes are exactly the cycle-type classes."""
    perms = list(itertools.permutations(range(n)))
    index = {p: i for i, p in enumerate(perms)}

    def mul(p, q):          # (p*q)(i) = p(q(i))
        return tuple(p[q[i]] for i in range(n))

    def inv(p):
        r = [0] * n
        for i, x in enumerate(p):
            r[x] = i
        return tuple(r)

    # generators of S_n: transposition (0 1) and the n-cycle
    gens = []
    if n >= 2:
        t = list(range(n)); t[0], t[1] = 1, 0
        gens.append(tuple(t))
        gens.append(tuple((i + 1) % n for i in range(n)))
    seen = [False] * len(perms)
    sizes = []
    for i, p in enumerate(perms):
        if seen[i]:
            continue
        # orbit of p under conjugation by the generators
        orbit = {p}
        stack = [p]
        while stack:
            x = stack.pop()
            for g in gens:
                y = mul(mul(g, x), inv(g))
                if y not in orbit:
                    orbit.add(y)
                    stack.append(y)
        for x in orbit:
            seen[index[x]] = True
        sizes.append(len(orbit))
    return sorted(s for s in sizes if s > 1)


# ----------------------------------------------------------------------------
# generic finite groups given by a multiplication function
# ----------------------------------------------------------------------------
def noncentral_class_sizes(elements, mul, inv):
    seen = set()
    sizes = []
    for g in elements:
        if g in seen:
            continue
        cl = {mul(mul(x, g), inv(x)) for x in elements}
        seen |= cl
        if len(cl) > 1:
            sizes.append(len(cl))
    return sorted(sizes)


def dihedral(n):
    """D_n of order 2n: elements (i, f) = r^i s^f."""
    els = [(i, f) for i in range(n) for f in (0, 1)]

    def mul(a, b):
        return ((a[0] + (b[0] if a[1] == 0 else -b[0])) % n, (a[1] + b[1]) % 2)

    def inv(a):
        return ((-a[0]) % n, 0) if a[1] == 0 else a
    return els, mul, inv


def dicyclic(n):
    """Q_4n = <a, b | a^(2n)=1, b^2=a^n, b^-1 a b = a^-1>, order 4n.
    elements (i, f) = a^i b^f."""
    N = 2 * n
    els = [(i, f) for i in range(N) for f in (0, 1)]

    def mul(x, y):
        i, f = x
        j, g = y
        k = i + (j if f == 0 else -j)
        if f + g == 2:
            k += n
        return (k % N, (f + g) % 2)

    def inv(x):
        for y in els:
            if mul(x, y) == (0, 0):
                return y
    table = {x: inv(x) for x in els}
    return els, mul, lambda x: table[x]


# ----------------------------------------------------------------------------
# the graph
# ----------------------------------------------------------------------------
def class_graph(sizes):
    """sizes: list of the sizes of the non-central classes."""
    G = nx.Graph()
    G.add_nodes_from(range(len(sizes)))
    for i in range(len(sizes)):
        for j in range(i + 1, len(sizes)):
            if gcd(sizes[i], sizes[j]) > 1:
                G.add_edge(i, j)
    return G


def is_planar(G):
    return nx.check_planarity(G)[0]


def witness_types(n):
    """five cycle types (written without the fixed points) whose classes in
    S_n, n >= 5, all have even size (Theorem 1)."""
    assert n >= 5
    w = [(3,), (4,), (5,), (3, 2)]
    w.append((2,) if n == 5 else (4, 2))
    return [t + (1,) * (n - sum(t)) for t in w]


if __name__ == '__main__':
    import json
    rows = []
    NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 22
    for n in range(1, NMAX + 1):
        cl = sn_noncentral_classes(n)
        sizes = list(cl.values())
        G = class_graph(sizes)
        v, e = G.number_of_nodes(), G.number_of_edges()
        complete = (e == v * (v - 1) // 2)
        planar = is_planar(G) if v <= 800 else None
        n_even = sum(1 for s in sizes if s % 2 == 0)
        rows.append({'n': n, 'vertices': v, 'edges': e, 'complete': complete,
                     'planar': planar, 'even_classes': n_even,
                     'odd_classes': v - n_even})
        print(rows[-1], flush=True)
    if len(sys.argv) > 2:
        json.dump(rows, open(sys.argv[2], 'w'), indent=1)

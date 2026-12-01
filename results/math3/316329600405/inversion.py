"""Inversion number of small tournaments, by two independent exhaustive methods.

Definitions (Bang-Jensen, da Silva, Havet, DMTCS 23(2) 2022, arXiv:2105.04137):
  * inverting X in an oriented graph D reverses every arc with both ends in X;
  * a decycling family is a family of vertex sets whose successive inversion
    makes D acyclic;  inv(D) = minimum size of a decycling family;
  * the dijoin L -> R is the disjoint union of L and R plus all arcs from L to R.

A tournament on vertices 0..n-1 is stored as a dict/array out[u] = bitmask of
out-neighbours of u.
"""
from itertools import combinations, permutations, product


# ---------- basic objects -------------------------------------------------
def tournament_from_backward(n, backward):
    """Transitive tournament 0->1->...->n-1 (i->j for i<j) with the pairs in
    `backward` (pairs (i,j), i<j) reversed (j->i)."""
    out = [0] * n
    bw = set(backward)
    for i in range(n):
        for j in range(i + 1, n):
            if (i, j) in bw:
                out[j] |= 1 << i
            else:
                out[i] |= 1 << j
    return out


def dijoin(L, R):
    nl, nr = len(L), len(R)
    out = [0] * (nl + nr)
    allR = ((1 << nr) - 1) << nl
    for u in range(nl):
        out[u] = L[u] | allR
    for v in range(nr):
        out[nl + v] = R[v] << nl
    return out


def invert(out, X):
    """Return the tournament obtained by inverting the vertex set X (bitmask)."""
    n = len(out)
    new = list(out)
    for u in range(n):
        if X >> u & 1:
            inside = X & ~(1 << u)
            # arcs u->v with v in X become v->u, and conversely
            new[u] = (out[u] & ~X) | (inside & ~out[u])
    return new


def is_acyclic_tournament(out):
    """A tournament is acyclic iff it is transitive iff its out-degrees are
    0,1,...,n-1 (Landau)."""
    n = len(out)
    return sorted(bin(x).count("1") for x in out) == list(range(n))


def is_tournament(out):
    n = len(out)
    for u in range(n):
        if out[u] >> u & 1:
            return False
        for v in range(u + 1, n):
            if (out[u] >> v & 1) == (out[v] >> u & 1):
                return False
    return True


def has_directed_cycle(out):
    """Generic DFS-free acyclicity test (Kahn) used as a cross-check of the
    score-sequence test."""
    n = len(out)
    indeg = [0] * n
    for u in range(n):
        for v in range(n):
            if out[u] >> v & 1:
                indeg[v] += 1
    stack = [v for v in range(n) if indeg[v] == 0]
    seen = 0
    while stack:
        u = stack.pop()
        seen += 1
        for v in range(n):
            if out[u] >> v & 1:
                indeg[v] -= 1
                if indeg[v] == 0:
                    stack.append(v)
    return seen != n


# ---------- method A: sets first -------------------------------------------
def exists_decycling_family_sets(out, k):
    """Exhaustive over all k-tuples X_1<=...<=X_k of vertex subsets (as
    bitmasks, unordered, repetitions allowed): is some family decycling?
    Returns a witness family or None.  Number of families tested is
    C(2^n + k - 1, k)."""
    n = len(out)
    full = 1 << n

    def rec(cur, start, left):
        if left == 0:
            return [] if is_acyclic_tournament(cur) else None
        for X in range(start, full):
            r = rec(invert(cur, X), X, left - 1)
            if r is not None:
                return [X] + r
        return None

    return rec(out, 0, k)


# ---------- method B: orders first -------------------------------------------
def realizable(adj, n, k):
    """Is there an assignment x_v in F_2^k (v=0..n-1) with <x_u,x_v> = adj[u][v]
    for all u != v ?  (adj symmetric 0/1).  Backtracking."""
    vecs = [0] * n
    par = [bin(i).count("1") & 1 for i in range(1 << k)]

    def rec(v):
        if v == n:
            return True
        for x in range(1 << k):
            ok = True
            for u in range(v):
                if par[x & vecs[u]] != adj[u][v]:
                    ok = False
                    break
            if ok:
                vecs[v] = x
                if rec(v + 1):
                    return True
        return False

    return rec(0)


def exists_decycling_family_orders(out, k, count=None):
    """inv(T) <= k  iff  there is a linear order sigma of the vertices such
    that the graph B_sigma of arcs of T going backward w.r.t. sigma equals
    {uv : <x_u,x_v>=1} for some vectors x_v in F_2^k (x_v = incidence vector of
    v in the k sets).  Depth-first search over orders, built left to right,
    pruning a prefix as soon as its backward graph is not realizable
    (realizability is inherited by induced subgraphs).  Returns an order or
    None.  `count` (a one-element list) receives the number of prefixes
    examined."""
    n = len(out)
    order = []
    used = [False] * n
    nodes = [0]

    def backward_graph(vs):
        m = len(vs)
        adj = [[0] * m for _ in range(m)]
        for a in range(m):
            for b in range(a + 1, m):
                # vs[a] is before vs[b]; backward arc iff vs[b] -> vs[a]
                if out[vs[b]] >> vs[a] & 1:
                    adj[a][b] = adj[b][a] = 1
        return adj

    def rec():
        nodes[0] += 1
        if len(order) == n:
            return True
        for v in range(n):
            if not used[v]:
                order.append(v)
                used[v] = True
                if realizable(backward_graph(order), len(order), k) and rec():
                    return True
                order.pop()
                used[v] = False
        return False

    res = list(order) if rec() else None
    if count is not None:
        count[0] = nodes[0]
    return res


def inv_number(out, kmax=4, method="orders"):
    for k in range(kmax + 1):
        if method == "orders":
            if exists_decycling_family_orders(out, k) is not None:
                return k
        else:
            if exists_decycling_family_sets(out, k) is not None:
                return k
    return None


# ---------- the published counterexample ----------------------------------
def alon_et_al_R():
    """Alon, Powierski, Savery, Scott, Wilmer (arXiv:2212.11969v3, Section 3):
    R has vertex set [9], A={1,3}, B={4,6}, C={7,9}; for i<j the edge ij is
    directed backwards (from j to i) iff i and j are both in A u B u C but not
    both in A, both in B or both in C.  Vertices are renamed 0..8 here."""
    A, B, C = {0, 2}, {3, 5}, {6, 8}
    part = {}
    for name, S in (("A", A), ("B", B), ("C", C)):
        for v in S:
            part[v] = name
    backward = [(i, j) for i in range(9) for j in range(i + 1, 9)
                if i in part and j in part and part[i] != part[j]]
    return tournament_from_backward(9, backward), (A, B, C)


def C3():
    # 0->1->2->0
    return [0b010, 0b100, 0b001]


def mask(S, shift=0):
    m = 0
    for v in S:
        m |= 1 << (v + shift)
    return m

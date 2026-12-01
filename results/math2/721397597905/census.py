"""CONDITIONAL exploration (the paper's definition of 'rich edge-coloring' was not recovered).
Candidate definition tested here: a proper edge-colouring is 'rich' if every vertex [variant A: every non-isolated
vertex; variant B: every vertex of degree >= 2] is incident with a rich edge, an edge being rich
(Petrusevski-Skrekovski) if the edges adjacent to it have pairwise distinct colours.
For every connected graph with maximum degree <= 3 on 2..10 vertices: least number of colours under A and under B."""
import sys, json, time, collections
import numpy as np
import os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from g6util import *

def solve(n, edges, k, need):
    """is there a proper k-edge-colouring in which every vertex in `need` is incident with a rich edge?"""
    m = len(edges)
    if m == 0: return True
    # BFS-like edge order
    order = [0]; seen = {0}
    while len(order) < m:
        best = None
        for i in range(m):
            if i in seen: continue
            if any(set(edges[i]) & set(edges[j]) for j in order): best = i; break
        if best is None: best = next(i for i in range(m) if i not in seen)
        order.append(best); seen.add(best)
    E = [edges[i] for i in order]
    inc = [[] for _ in range(n)]
    for i, (u, v) in enumerate(E): inc[u].append(i); inc[v].append(i)
    side = []          # side[i] = (other edges at u, other edges at v)
    for i, (u, v) in enumerate(E):
        side.append(([j for j in inc[u] if j != i], [j for j in inc[v] if j != i]))
    adj = [s[0] + s[1] for s in side]
    # for edge i, the edges e for which i lies on one side, with the opposite side list
    watch = [[] for _ in range(m)]
    for e in range(m):
        for j in side[e][0]: watch[j].append((e, side[e][1]))
        for j in side[e][1]: watch[j].append((e, side[e][0]))
    col = [-1] * m
    dead = [0] * m
    alive = [len(inc[v]) for v in range(n)]      # number of non-dead incident edges
    needv = [v in need for v in range(n)]
    sys.setrecursionlimit(10000)
    def rec(i, mx):
        if i == m: return True
        used = 0
        for j in adj[i]:
            if col[j] >= 0: used |= 1 << col[j]
        for c in range(min(k, mx + 2)):
            if used >> c & 1: continue
            col[i] = c
            changed = []; ok = True
            for e, opp in watch[i]:
                cnt = 0
                for j in opp:
                    if col[j] == c: cnt += 1
                if cnt:
                    if dead[e] == 0:
                        u, v = E[e]
                        alive[u] -= 1; alive[v] -= 1
                        if (needv[u] and alive[u] == 0) or (needv[v] and alive[v] == 0): ok = False
                    dead[e] += cnt; changed.append((e, cnt))
            if ok and rec(i + 1, max(mx, c)): return True
            for e, cnt in changed:
                dead[e] -= cnt
                if dead[e] == 0:
                    u, v = E[e]; alive[u] += 1; alive[v] += 1
            col[i] = -1
        return False
    return rec(0, -1)

def index(n, edges, variant, kmax=8):
    deg = collections.Counter()
    for u, v in edges: deg[u] += 1; deg[v] += 1
    need = {v for v in range(n) if deg[v] >= (1 if variant == 'A' else 2)}
    for k in range(1, kmax + 1):
        if solve(n, edges, k, need): return k
    return None

if __name__ == '__main__':
    t0 = time.time()
    out = {}
    dist = {'A': collections.Counter(), 'B': collections.Counter()}
    over5 = {'A': [], 'B': []}
    total = 0
    for n in range(2, 11):
        cnt = 0
        for lines, A8 in iter_blocks(n, block=100000):
            deg = A8.sum(axis=2)
            sel = np.flatnonzero((deg.max(axis=1) <= 3) & (deg.min(axis=1) >= 1))
            if len(sel) == 0: continue
            sub = A8[sel]; mask = connected_mask(sub)
            for t in np.flatnonzero(mask):
                A = sub[t]; g6 = lines[sel[t]].decode()
                edges = [(i, j) for i in range(n) for j in range(i + 1, n) if A[i, j]]
                cnt += 1
                for var in ('A', 'B'):
                    k = index(n, edges, var)
                    dist[var][(n, k)] += 1
                    if k is None or k > 5: over5[var].append((g6, n, len(edges), k))
        total += cnt
        print(n, 'connected subcubic graphs:', cnt, {var: {kk: c for (nn, kk), c in sorted(dist[var].items()) if nn == n} for var in ('A', 'B')}, round(time.time() - t0, 1), flush=True)
    print('total', total, 'graphs with index > 5:', over5)
    json.dump(dict(total=total, over5=over5, dist={var: {f'{n},{k}': c for (n, k), c in sorted(dist[var].items())} for var in dist}), open(os.path.join(HERE, 'census.json'), 'w'), indent=1)

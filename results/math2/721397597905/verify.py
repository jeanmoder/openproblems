#!/usr/bin/env python3
"""verify.py  --  problem 721397597905   (Deng, Zhou, Zhu, "Rich edge-colorings of subcubic graphs")

STATUS OF THE PROBLEM: statement not recoverable -- the paper's definition of "rich edge-coloring" could not be read
from any open source.  NOTHING here is a result about the paper's conjecture.

What this script re-derives is the CONDITIONAL exploration reported in RESULT.md:
 candidate definition  A: a proper edge-colouring in which every non-isolated vertex is incident with a rich edge,
                       B: ... every vertex of degree >= 2 is incident with a rich edge,
 (an edge is rich if the edges adjacent to it have pairwise distinct colours).
 1. Brute force, no pruning: under A and B, K4 needs 5 colours and K4 with one edge subdivided needs 6 -- the two facts
    stated in the paper's abstract -- while four other natural candidates give 5 or 7 for the subdivided K4.
 2. The pruned solver (census.py) agrees with brute force on all 112 connected subcubic graphs with <= 7 vertices.
 3. Census: among all 2,570 connected graphs with maximum degree <= 3 on 2..10 vertices, the subdivided K4 is the only
    one needing more than 5 colours, under A and under B.   (Needs the graph catalogue, see g6util.py.)
Exit status 0 iff all of this holds.  Runtime about 40 s.
"""
import os, sys, time, collections
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from census import index as fast_index
T0 = time.time()
FAIL = []
def check(cond, msg):
    if not cond:
        FAIL.append(msg); print('FAIL:', msg)

def brute(n, edges, k):
    """all proper k-edge-colourings (colours introduced in order); which candidate conditions can be met?"""
    m = len(edges)
    adj = [[j for j in range(m) if j != i and set(edges[i]) & set(edges[j])] for i in range(m)]
    inc = [[i for i in range(m) if v in edges[i]] for v in range(n)]
    deg = [len(inc[v]) for v in range(n)]; D = max(deg)
    res = dict(A=False, B=False, max_degree_vertices=False, rich_or_adjacent_to_rich=False, rich_neighbor=False, strong=False)
    col = [-1] * m
    def rec(i, mx):
        if all(res.values()): return
        if i == m:
            rich = [len({col[j] for j in adj[e]}) == len(adj[e]) for e in range(m)]
            vr = [any(rich[e] for e in inc[v]) for v in range(n)]
            if all(vr[v] for v in range(n) if deg[v] >= 1): res['A'] = True
            if all(vr[v] for v in range(n) if deg[v] >= 2): res['B'] = True
            if all(vr[v] for v in range(n) if deg[v] == D): res['max_degree_vertices'] = True
            if all(rich[e] or any(rich[j] for j in adj[e]) for e in range(m)): res['rich_or_adjacent_to_rich'] = True
            if all(any(rich[j] for j in adj[e]) for e in range(m) if adj[e]): res['rich_neighbor'] = True
            if all(rich): res['strong'] = True
            return
        used = {col[j] for j in adj[i] if j < i}
        for c in range(min(k, mx + 2)):
            if c not in used:
                col[i] = c; rec(i + 1, max(mx, c))
        col[i] = -1
    rec(0, -1)
    return res
def brute_index(n, edges, kmax=8):
    out = {}
    for k in range(1, kmax + 1):
        for key, val in brute(n, edges, k).items():
            if val and key not in out: out[key] = k
    return out

K4 = [(i, j) for i in range(4) for j in range(i + 1, 4)]
W = [(0, 2), (0, 3), (1, 2), (1, 3), (2, 3), (0, 4), (4, 1)]          # K4 with the edge 01 subdivided by vertex 4
i4 = brute_index(4, K4); iw = brute_index(5, W)
print('1. brute force   K4:', i4); print('                 K4 with one edge subdivided:', iw)
check(i4['A'] == 5 and i4['B'] == 5 and iw['A'] == 6 and iw['B'] == 6, 'candidates A/B do not reproduce the abstract (5 for K4, 6 for subdivided K4)')
check(i4['rich_neighbor'] == 6 and iw['rich_neighbor'] == 5, 'rich-neighbor values changed')
check(iw['strong'] == 7 and iw['rich_or_adjacent_to_rich'] == 5 and iw['max_degree_vertices'] == 5, 'other candidates changed')

try:
    from g6util import iter_blocks, connected_mask
except Exception as e:
    print('catalogue not available:', e); sys.exit(1)
def subcubic(n):
    for lines, A8 in iter_blocks(n, block=100000):
        deg = A8.sum(axis=2)
        sel = np.flatnonzero((deg.max(axis=1) <= 3) & (deg.min(axis=1) >= 1))
        if len(sel) == 0: continue
        sub = A8[sel]; mask = connected_mask(sub)
        for t in np.flatnonzero(mask):
            A = sub[t]
            yield lines[sel[t]].decode(), [(i, j) for i in range(n) for j in range(i + 1, n) if A[i, j]]
cnt = 0
for n in range(2, 8):
    for g6, edges in subcubic(n):
        b = brute_index(n, edges, kmax=7); cnt += 1
        check(fast_index(n, edges, 'A') == b['A'] and fast_index(n, edges, 'B') == b['B'], f'{g6}: pruned solver disagrees with brute force')
check(cnt == 112, f'{cnt} connected subcubic graphs on 2..7 vertices, expected 112')
print(f'2. pruned solver = brute force on {cnt} graphs (2..7 vertices);', round(time.time() - T0, 1), 's')

tot = 0; over = {'A': [], 'B': []}; per = collections.Counter()
for n in range(2, 11):
    for g6, edges in subcubic(n):
        tot += 1; per[n] += 1
        for var in ('A', 'B'):
            k = fast_index(n, edges, var)
            if k is None or k > 5: over[var].append((g6, n, len(edges), k))
print('3. census:', dict(per), 'total', tot, ' graphs needing more than 5 colours:', over, ';', round(time.time() - T0, 1), 's')
check(dict(per) == {2: 1, 3: 2, 4: 6, 5: 10, 6: 29, 7: 64, 8: 194, 9: 531, 10: 1733} and tot == 2570, 'graph counts changed')
check(over == {'A': [('D]w', 5, 7, 6)], 'B': [('D]w', 5, 7, 6)]}, 'the set of graphs with index > 5 is not {subdivided K4}')

print()
if FAIL:
    print('VERIFICATION FAILED:', len(FAIL), 'problem(s)'); sys.exit(1)
print('ALL CHECKS PASSED  (%.0f s)   [conditional on the candidate definition; see RESULT.md]' % (time.time() - T0))

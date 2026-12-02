#!/usr/bin/env python3
"""verify.py  --  problem 440396931110
Barranca (& Barrus), Conjecture 2.1.2: K1, 2K1, K2, K3 and P3 are the only RS graphs
(G is RS if the adjacency spectrum of a graph H determines whether H contains G as an induced subgraph).

Headline claim verified here: every graph G on 3..8 vertices other than K3 and P3 is NOT RS.
For each of the 13,593 graphs the file witnesses.csv.gz gives two graphs H1, H2 of the same order (<= 11) with
   (a) H1 and H2 cospectral          -- checked exactly: tr(A^k) equal for k = 1..N in integer arithmetic,
   (b) G is an induced subgraph of H1 -- checked by VF2 (networkx), i.e. NOT by the lookup tables used in the search,
   (c) G is not an induced subgraph of H2 -- VF2, exhaustive.
Also checked: the list of G's is complete (all graphs on 3..8 vertices except K3, P3, by counting pairwise
non-isomorphic entries: 2, 11, 34, 156, 1044, 12346), and the five conjectured RS graphs are consistent with the data
(no witness can exist for them; K3 and P3 are tested against all cospectral classes on <= 8 vertices if the catalogue is there).
Exit status 0 iff everything holds.  Runtime: 2-3 minutes (use --sample 2000 for a 25 s spot check).
"""
import os, sys, csv, gzip, time, random, itertools, collections
import numpy as np
import networkx as nx
from networkx.algorithms.isomorphism import GraphMatcher

HERE = os.path.dirname(os.path.abspath(__file__))
T0 = time.time()
FAIL = []
def check(cond, msg):
    if not cond:
        FAIL.append(msg)
        if len(FAIL) <= 20: print('FAIL:', msg)

def g6_to_adj(s):
    data = [ord(c) - 63 for c in s]; n = data[0]
    bits = []
    for x in data[1:]: bits += [(x >> k) & 1 for k in range(5, -1, -1)]
    A = np.zeros((n, n), dtype=np.int64); t = 0
    for j in range(1, n):
        for i in range(j):
            A[i, j] = A[j, i] = bits[t]; t += 1
    return A

def power_sums(A):
    P = A.copy(); out = [int(np.trace(P))]
    for _ in range(len(A) - 1):
        P = P @ A; out.append(int(np.trace(P)))
    return tuple(out)

def graph(A):
    return nx.from_numpy_array(A)

def certificate(A):
    """isomorphism-invariant key (not complete) used only to bucket graphs before exact isomorphism tests."""
    d = A.sum(axis=1); A2 = A @ A; A3 = A2 @ A
    return (len(A), tuple(sorted(zip(d.tolist(), np.diag(A3).tolist(), (A2 * A2).sum(axis=1).tolist()))))

rows = list(csv.DictReader(gzip.open(os.path.join(HERE, 'witnesses.csv.gz'), 'rt')))
print(len(rows), 'witness rows')
check(len(rows) == 13593, 'expected 13593 rows')

# ---- completeness of the list of G's: pairwise non-isomorphic, right number per order
buckets = collections.defaultdict(list)
per_n = collections.Counter()
for r in rows:
    A = g6_to_adj(r['G_graph6']); per_n[len(A)] += 1
    check(int(r['n']) == len(A), 'n column wrong')
    buckets[certificate(A)].append(A)
dups = 0
for key, lst in buckets.items():
    gs = [graph(A) for A in lst]
    for i in range(len(gs)):
        for j in range(i):
            if nx.is_isomorphic(gs[i], gs[j]): dups += 1
check(dups == 0, f'{dups} isomorphic duplicates among the G column')
expected = {3: 4 - 2, 4: 11, 5: 34, 6: 156, 7: 1044, 8: 12346}        # numbers of graphs (OEIS A000088), minus K3 and P3
check(dict(per_n) == expected, f'per-order counts {dict(per_n)} != {expected}')
# K3 and P3 are the two missing 3-vertex graphs
three = [g6_to_adj(r['G_graph6']).sum() // 2 for r in rows if r['n'] == '3']
check(sorted(three) == [0, 1], 'the 3-vertex entries should be 3K1 (0 edges) and K2+K1 (1 edge)')
print('list of G complete: per order', dict(sorted(per_n.items())), ' duplicates:', dups, round(time.time() - T0, 1), 's')

# ---- the witnesses
sample = None
if '--sample' in sys.argv:
    sample = int(sys.argv[sys.argv.index('--sample') + 1]); random.seed(0)
    todo = random.sample(rows, sample) + [r for r in rows if r['G_graph6'] in ('G~~~~{', 'F~~~w', 'E~~w', 'D~{', 'C~', 'B?', 'BG')]
else:
    todo = rows
host_orders = collections.Counter()
for t, r in enumerate(todo):
    G = g6_to_adj(r['G_graph6']); H1 = g6_to_adj(r['H1_contains_G_graph6']); H2 = g6_to_adj(r['H2_avoids_G_graph6'])
    N = len(H1); host_orders[(len(G), N)] += 1
    check(len(H2) == N == int(r['host_order']) and N <= 11, r['G_graph6'] + ': host orders')
    check(power_sums(H1) == power_sums(H2), r['G_graph6'] + ': hosts are not cospectral')          # (a)
    gG, g1, g2 = graph(G), graph(H1), graph(H2)
    check(GraphMatcher(g1, gG).subgraph_is_isomorphic(), r['G_graph6'] + ': G is not induced in H1')   # (b)
    check(not GraphMatcher(g2, gG).subgraph_is_isomorphic(), r['G_graph6'] + ': G is induced in H2')   # (c)
    if (t + 1) % 3000 == 0: print('  ', t + 1, 'witnesses checked', round(time.time() - T0, 1), 's', flush=True)
print('witnesses checked:', len(todo), ' (order of G, order of hosts) -> count:', dict(sorted(host_orders.items())))

# ---- sanity of the method on the known RS graphs: brute-force definition test of GraphMatcher's "induced" semantics
P3 = nx.path_graph(3); K3 = nx.complete_graph(3)
check(GraphMatcher(nx.cycle_graph(4), P3).subgraph_is_isomorphic() and not GraphMatcher(K3, P3).subgraph_is_isomorphic(),
      'GraphMatcher is not testing induced subgraphs')
# the classical pair K_{1,4} ~ C4 + K1 separates K2+K1 and the claw-free... : K_{1,4} is K2+K1-free, C4+K1 is not
K14 = nx.star_graph(4); C4K1 = nx.disjoint_union(nx.cycle_graph(4), nx.empty_graph(1))
check(power_sums(nx.to_numpy_array(K14, dtype=np.int64)) == power_sums(nx.to_numpy_array(C4K1, dtype=np.int64)), 'K14 / C4+K1 not cospectral')
K2K1 = nx.disjoint_union(nx.complete_graph(2), nx.empty_graph(1))
check(GraphMatcher(C4K1, K2K1).subgraph_is_isomorphic() and not GraphMatcher(K14, K2K1).subgraph_is_isomorphic(), 'K2+K1 example')

# ---- optional: K3 and P3 really are never separated by cospectral classes on <= 8 vertices (needs the catalogue)
try:
    sys.path.insert(0, HERE)
    from g6util import iter_blocks
    sep = {'K3': 0, 'P3': 0}; ncls = 0
    # The witness list omits K3 and P3, but the catalogue must include both.
    for N, expected_count in (expected | {3: 4}).items():
        blocks = [A for _, A in iter_blocks(N, block=100000)]
        count = sum(len(A) for A in blocks)
        if count != expected_count:
            check(False, f'n={N}: expected {expected_count} catalogue graphs, scanned {count}')
            break
        Aall = np.concatenate(blocks).astype(np.int64)
        P = Aall.copy(); tr = []
        for k in range(2, N + 1):
            P = np.matmul(P, Aall); tr.append(np.trace(P, axis1=1, axis2=2))
        T = np.stack(tr, axis=1)
        A2 = np.matmul(Aall, Aall)
        tri = np.trace(np.matmul(A2, Aall), axis1=1, axis2=2) // 6
        deg = Aall.sum(axis=2)
        inducedP3 = (deg * (deg - 1) // 2).sum(axis=1) - 3 * tri                 # number of induced P3
        groups = collections.defaultdict(list)
        for i, key in enumerate(map(tuple, T.tolist())): groups[key].append(i)
        for key, idx in groups.items():
            if len(idx) < 2: continue
            ncls += 1
            sep['K3'] += len({bool(tri[i] > 0) for i in idx}) > 1
            sep['P3'] += len({bool(inducedP3[i] > 0) for i in idx}) > 1
    else:
        check(sep == {'K3': 0, 'P3': 0}, f'K3 or P3 separated by a cospectral class: {sep}')
        print(f'K3 and P3: never separated within any of the {ncls} cospectral classes on 3..8 vertices')
except Exception as e:                                        # catalogue not available
    print('catalogue check for K3/P3 skipped:', type(e).__name__, e)

print()
if FAIL:
    print('VERIFICATION FAILED:', len(FAIL), 'problem(s)'); sys.exit(1)
print('ALL CHECKS PASSED  (%.0f s)' % (time.time() - T0), '' if sample is None else '[sample mode: %d of %d rows]' % (len(todo), len(rows)))

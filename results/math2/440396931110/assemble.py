import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import json, csv, gzip, collections, itertools
import networkx as nx, numpy as np
a = json.load(open(os.path.join(HERE, 'search_N9.json'))); b = json.load(open(os.path.join(HERE, 'search8_N9.json'))); c = json.load(open(os.path.join(HERE, 'search8_N10.json')))
rows = []
for n in ('3', '4', '5', '6', '7'):
    for g, w in a['witnesses'][n].items(): rows.append((int(n), g, w['N'], w['H1'], w['H2']))
for g, w in b['witnesses'].items(): rows.append((8, g, w['N'], w['H1'], w['H2']))
for g, w in c['witnesses'].items(): rows.append((8, g, w['N'], w['H1'], w['H2']))
# K8: Godsil-McKay construction of Barranca's Theorem 2.2.2 (G = K_8, unique largest clique): add j,k,l
def k8_pair():
    n = 8
    G0 = nx.complete_graph(n)            # v1..v8 = 0..7
    j, k, l = 8, 9, 10
    G0.add_nodes_from([j, k, l])
    for i in range(2, n + 1):            # v_i, i = 2..n  (vertex index i-1)
        t = {1: j, 2: k, 0: l}[i % 3]
        G0.add_edge(i - 1, t)
    B = [0, j, k, l]
    G1 = G0.copy()
    for v in range(1, n):                # every v_i (i>=2) has exactly 2 neighbours in B: switch
        nb = [x for x in B if G0.has_edge(v, x)]
        assert len(nb) == 2
        for x in B:
            if G0.has_edge(v, x): G1.remove_edge(v, x)
            else: G1.add_edge(v, x)
    return G0, G1
G0, G1 = k8_pair()
A0 = nx.to_numpy_array(G0, nodelist=range(11)); A1 = nx.to_numpy_array(G1, nodelist=range(11))
def traces(A):
    P = np.eye(len(A)); out = []
    for _ in range(len(A)):
        P = P @ A; out.append(int(round(np.trace(P))))
    return out
assert traces(A0) == traces(A1)
w0 = max(len(c) for c in nx.find_cliques(G0)); w1 = max(len(c) for c in nx.find_cliques(G1))
print('K8 pair: cospectral on 11 vertices; clique numbers', w0, w1)
assert w0 == 8 and w1 < 8
g6 = lambda G: nx.to_graph6_bytes(G, header=False).decode().strip()
rows.append((8, 'G~~~~{', 11, g6(G0), g6(G1)))
expected_counts = {3: 2, 4: 11, 5: 34, 6: 156, 7: 1044, 8: 12346}
target_counts = collections.Counter(row[0] for row in rows)
distinct_targets = len({(row[0], row[1]) for row in rows})
if target_counts != expected_counts or distinct_targets != len(rows):
    raise SystemExit(f'Incomplete spectral recognition witnesses: {distinct_targets} distinct targets in {len(rows)} rows. '
                     f'Counts by order: {dict(target_counts)}; expected {expected_counts} with no repeated targets. '
                     'Rebuild the search files before assembling.')
rows.sort(key=lambda r: (r[0], r[1]))
with gzip.open(os.path.join(HERE, 'witnesses.csv.gz'), 'wt', newline='') as f:
    w = csv.writer(f); w.writerow(['n', 'G_graph6', 'host_order', 'H1_contains_G_graph6', 'H2_avoids_G_graph6']); w.writerows(rows)
cnt = collections.Counter((r[0], r[2]) for r in rows)
tab = {n: {N: cnt[(n, N)] for N in range(3, 12) if cnt[(n, N)]} for n in range(3, 9)}
print(tab, 'total', len(rows))
json.dump(dict(certified_by_order_and_host_order=tab, total_certified=len(rows),
               cospectral_host_counts={'5': 2, '6': 10, '7': 110, '8': 1722, '9': 51039, '10': 2560606},
               nontrivial_cospectral_classes={'5': 1, '6': 5, '7': 54, '8': 829, '9': 23728, '10': 1163566},
               uncertified_within_hosts_up_to_10=['BW (P3)', 'Bw (K3)', 'G~~~~{ (K8; certified on 11 vertices by the Godsil-McKay construction of the thesis)']),
          open(os.path.join(HERE, 'summary.json'), 'w'), indent=1)
# which graphs needed the largest hosts
for n, N in ((5, 8), (6, 9), (3, 7), (4, 7)):
    print(n, N, [r[1] for r in rows if r[0] == n and r[2] == N])
for g in ('C~', 'D~{', 'E~~w', 'F~~~w', 'G~~~~{'):
    print(g, [r[2:] for r in rows if r[1] == g])

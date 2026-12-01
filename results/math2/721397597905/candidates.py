"""Exploration only (definition not recovered). Variants of 'every vertex is incident with a rich edge'."""
import itertools, networkx as nx
def analyse(G, k):
    E = list(G.edges()); m = len(E)
    adj = [[j for j in range(m) if j != i and set(E[i]) & set(E[j])] for i in range(m)]
    inc = {v: [i for i in range(m) if v in E[i]] for v in G.nodes()}
    deg = dict(G.degree()); D = max(deg.values())
    keys = ['all_vertices', 'deg_ge_2', 'max_degree_vertices', 'rich_edges_dominate_edges', 'rich_neighbor', 'strong',
            'each_edge_has_end_with_rich_edge']
    res = {key: False for key in keys}
    def rec(i, col):
        if all(res.values()): return
        if i == m:
            rich = [len({col[j] for j in adj[e]}) == len(adj[e]) for e in range(m)]
            vr = {v: any(rich[e] for e in inc[v]) for v in G.nodes()}
            if all(vr[v] for v in G.nodes() if deg[v] >= 1): res['all_vertices'] = True
            if all(vr[v] for v in G.nodes() if deg[v] >= 2): res['deg_ge_2'] = True
            if all(vr[v] for v in G.nodes() if deg[v] == D): res['max_degree_vertices'] = True
            if all(rich[e] or any(rich[j] for j in adj[e]) for e in range(m)): res['rich_edges_dominate_edges'] = True
            if all(any(rich[j] for j in adj[e]) for e in range(m) if adj[e]): res['rich_neighbor'] = True
            if all(rich): res['strong'] = True
            if all(vr[E[e][0]] or vr[E[e][1]] for e in range(m)): res['each_edge_has_end_with_rich_edge'] = True
            return
        used = {col[j] for j in adj[i] if j < i}
        mx = max(col[:i], default=-1)
        for c in range(min(k, mx + 2)):
            if c not in used:
                col[i] = c; rec(i + 1, col)
        col[i] = -1
    rec(0, [-1] * m)
    return res
def index_table(G, name):
    out = {}
    for k in range(2, 8):
        r = analyse(G, k)
        for key, val in r.items():
            if val and key not in out: out[key] = k
    print(name, 'n=%d m=%d' % (G.number_of_nodes(), G.number_of_edges()), out)
K4 = nx.complete_graph(4)
W = nx.complete_graph(4); W.remove_edge(0, 1); W.add_edge(0, 4); W.add_edge(4, 1)
index_table(K4, 'K4')
index_table(W, 'K4 with one edge subdivided')
W2 = nx.complete_graph(4); W2.remove_edge(0, 1); W2.add_edge(0, 4); W2.add_edge(4, 5); W2.add_edge(5, 1)
index_table(W2, 'K4 with one edge subdivided twice')
W3 = nx.complete_graph(4); W3.remove_edge(0, 1); W3.add_edge(0, 4); W3.add_edge(4, 1); W3.remove_edge(2, 3); W3.add_edge(2, 5); W3.add_edge(5, 3)
index_table(W3, 'K4 with two opposite edges subdivided')
index_table(nx.complete_bipartite_graph(3, 3), 'K33')

index_table(nx.path_graph(4), 'P4'); index_table(nx.star_graph(3), 'K13'); index_table(nx.cycle_graph(4), 'C4'); index_table(nx.cycle_graph(5), 'C5')

"""Heuristic search for a 1-factorization (proper k-edge-colouring) of a k-regular graph: Kempe-chain recolouring
with random ejection moves.  The output is a certificate that is checked exactly by check_colouring()."""
import random, sys, time
import numpy as np

def check_colouring(A, C):
    """A: 0/1 adjacency (k-regular), C: integer matrix, C[u][v] = colour in 0..k-1 on edges and -1 elsewhere.
    True iff C is a proper edge-colouring with k colours, i.e. a 1-factorization."""
    A = np.asarray(A); C = np.asarray(C); n = len(A); k = int(A[0].sum())
    if not ((C == C.T).all() and ((C >= 0) == (A == 1)).all() and C.max() == k - 1): return False
    for v in range(n):
        cols = C[v][A[v] == 1]
        if len(cols) != k or sorted(cols.tolist()) != list(range(k)): return False
    return True

def one_factorization(A, seed=0, max_steps=3_000_000):
    A = np.asarray(A); n = len(A); k = int(A[0].sum())
    rng = random.Random(seed)
    nbrs = [list(np.flatnonzero(A[v])) for v in range(n)]
    at = [[-1] * k for _ in range(n)]            # at[v][c] = neighbour joined to v by colour c
    col = {}                                     # (min,max) -> colour
    free = [set(range(k)) for _ in range(n)]
    edges = [(u, int(v)) for u in range(n) for v in nbrs[u] if u < v]
    rng.shuffle(edges)
    stack = list(edges)
    def setc(u, v, c):
        at[u][c] = v; at[v][c] = u; col[(min(u, v), max(u, v))] = c; free[u].discard(c); free[v].discard(c)
    def unset(u, v):
        c = col.pop((min(u, v), max(u, v))); at[u][c] = -1; at[v][c] = -1; free[u].add(c); free[v].add(c)
        return c
    steps = 0
    while stack:
        steps += 1
        if steps > max_steps: return None
        u, v = stack.pop()
        if (min(u, v), max(u, v)) in col: continue
        common = free[u] & free[v]
        if common:
            setc(u, v, rng.choice(tuple(common))); continue
        done = False
        fu = list(free[u]); fv = list(free[v]); rng.shuffle(fu); rng.shuffle(fv)
        for a in fu[:4]:
            for b in fv[:4]:
                # alternating a/b path from v (v has a, lacks b)
                path = [v]; x = v; c = a
                while at[x][c] != -1:
                    x = at[x][c]; path.append(x); c = b if c == a else a
                if x == u: continue                      # swapping would not help
                # swap colours along the path
                cs = []
                c = a
                for i in range(len(path) - 1):
                    cs.append(c); c = b if c == a else a
                for i in range(len(path) - 1): unset(path[i], path[i + 1])
                for i in range(len(path) - 1): setc(path[i], path[i + 1], b if cs[i] == a else a)
                setc(u, v, a); done = True; break
            if done: break
        if done: continue
        # ejection: give uv a colour free at u and uncolour the conflicting edge at v
        a = rng.choice(fu); w = at[v][a]
        unset(v, w); setc(u, v, a); stack.append((v, w))
    C = -np.ones((n, n), dtype=np.int16)
    for (u, v), c in col.items(): C[u, v] = C[v, u] = c
    return C

def find(A, tries=20, verbose=True, name=''):
    t0 = time.time()
    for s in range(tries):
        C = one_factorization(A, seed=s)
        if C is not None and check_colouring(A, C):
            if verbose: print(f'   {name}: 1-factorization found (seed {s}, {time.time() - t0:.1f} s)', flush=True)
            return C, s
    return None, None

if __name__ == '__main__':
    import os
    HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
    from srg import *
    import json, gzip
    cert = {}
    # sanity: the Petersen graph must fail (it is class 2), K_6 and K_{3,3} must succeed
    import networkx as nx
    P = nx.to_numpy_array(nx.petersen_graph(), dtype=int)
    C = one_factorization(P, seed=0, max_steps=200000); print('Petersen:', 'no colouring found (as expected)' if C is None or not check_colouring(P, C) else 'COLOURED?!')
    for nm, G in (('K6', nx.complete_graph(6)), ('K33', nx.complete_bipartite_graph(3, 3)), ('T(8) line graph of K8', nx.line_graph(nx.complete_graph(8)))):
        Am = nx.to_numpy_array(G, dtype=int); C, s = find(Am, name=nm); assert C is not None
    for name, A in catalogue().items():
        p = srg_params(A)
        C, s = find(A, name=f'{name} {p}')
        cert[name] = dict(params=p, found=C is not None, seed=s, colours=None if C is None else C.tolist())
    import base64, zlib
    compact = {}
    for name, v in cert.items():
        if not v['found']: continue
        Cm = np.array(v['colours'], dtype=np.int16); n = len(Cm); iu = np.triu_indices(n, 1)
        compact[name] = dict(params=v['params'], n=n, seed=v['seed'],
                             upper_triangle_colour_plus_1_zlib_b64=base64.b64encode(zlib.compress((Cm[iu] + 1).astype(np.uint8).tobytes(), 9)).decode())
    json.dump(compact, open(os.path.join(HERE, 'one_factorizations.json'), 'w'))
    print({k: (v['params'], v['found']) for k, v in cert.items()})

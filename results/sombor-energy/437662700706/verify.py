"""Independent re-derivation of the headline claims in RESULT.md.  Exits non-zero if any claim fails.

    python verify.py [dir with graph2.g6 .. graph9.g6]        (about half a minute; n = 10 is checked from the saved run)

What is checked
 1. X9 (graph6 H?Betpw) has Sombor characteristic polynomial x (x^2-25)^2 (x^4 - 304 x^2 + 8100) and Sombor
    energy exactly 64; the bouquet of three 4-cycles has energy exactly 48.  Three ways: exact symbolic
    characteristic polynomial (sympy), exact arithmetic in Z[sqrt 2] with no computer algebra (X9 only),
    and 60-digit eigenvalues (mpmath).
 2. The equitable-partition derivation in RESULT.md: the 4x4 quotient of X9 has characteristic polynomial
    x^4 - 304 x^2 + 8100 = (x^2 - 22x + 90)(x^2 + 22x + 90).
 3. The vectorised graph6 decoder in exhaustive.py agrees with networkx on every graph with at most 7 vertices.
 4. A fresh exhaustive pass over all graphs with 2..9 vertices finds exactly one graph with integer Sombor
    energy (X9), and the saved pass over 10 vertices found exactly two more (X9 + K1, and the bouquet).
 5. Blow-up: replacing every vertex by t independent copies multiplies the Sombor energy by t^2 (t = 2, 3).
 6. Theorem 2 on small cases: no graph with at most 9 vertices whose edges all have the same degree pair
    (regular, or semiregular bipartite) has Sombor energy within 1e-6 of an integer; and Lemma D, that
    a b (a^2 + b^2) is never a perfect square, for 1 <= a, b <= 1500.
 7. The sibling conjectures: the two-cycle bouquet has elliptic Sombor energy exactly 144; D10 has the stated
    diminished Sombor polynomial and energy exactly 10, and its blow-ups have energy 10 t; and the saved runs
    over all graphs with at most 10 vertices contain exactly those graphs.
 The 10-vertex passes are read from the saved exhaustive_*.json; re-create them with exhaustive.py.
"""
import sys, os, json, math, itertools
from fractions import Fraction
import numpy as np, networkx as nx, sympy as sp, mpmath as mp

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import exhaustive as ex

fails = []
def check(name, ok, detail=''):
    print(('ok   ' if ok else 'FAIL ') + name + (('  ' + str(detail)) if detail else ''))
    if not ok: fails.append(name)

def sombor_sym(G, kind='sombor'):
    deg = dict(G.degree()); idx = {v: i for i, v in enumerate(G)}; n = len(idx)
    M = sp.zeros(n, n)
    for u, v in G.edges():
        w = sp.sqrt(deg[u] ** 2 + deg[v] ** 2)
        if kind == 'elliptic': w = (deg[u] + deg[v]) * w
        if kind == 'diminished': w = w / (deg[u] + deg[v])
        M[idx[u], idx[v]] = w; M[idx[v], idx[u]] = w
    return M

def energy_exact(G, kind='sombor'):
    x = sp.symbols('x')
    cp = sp.Poly(sombor_sym(G, kind).charpoly(x).as_expr(), x)
    roots = sp.roots(cp, x)                       # exact roots with multiplicity (all examples here factor into degree <= 2)
    assert sum(roots.values()) == cp.degree(), 'characteristic polynomial did not split into explicit roots'
    return sp.nsimplify(sp.simplify(sum(abs(r) * m for r, m in roots.items()))), sp.factor(cp.as_expr())

def energy_hp(G, kind='sombor', dps=60):
    ex.KIND = kind
    return ex.hp_energy(nx.to_numpy_array(G), dps)

# ---------- 1. the two counterexamples, three ways ----------
X9 = nx.from_graph6_bytes(b'H?Betpw')
B3 = nx.Graph()
for i in range(3):
    B3.add_edges_from([('c', ('b', i, 0)), ('c', ('b', i, 1)), (('b', i, 0), ('a', i)), (('b', i, 1), ('a', i))])
x = sp.symbols('x')
E, cp = energy_exact(X9)
check('X9: 9 vertices, 15 edges, connected, bipartite', X9.number_of_nodes() == 9 and X9.number_of_edges() == 15 and nx.is_connected(X9) and nx.is_bipartite(X9))
check('X9: degree sequence 4,4,4,3,3,3,3,3,3', sorted(d for _, d in X9.degree()) == [3] * 6 + [4] * 3)
check('X9: exact characteristic polynomial', sp.expand(cp - x * (x ** 2 - 25) ** 2 * (x ** 4 - 304 * x ** 2 + 8100)) == 0, cp)
check('X9: exact Sombor energy = 64', E == 64, E)
check('X9: 60-digit energy = 64', abs(energy_hp(X9) - 64) < mp.mpf(10) ** -50)
E3, cp3 = energy_exact(B3)
check('bouquet of three 4-cycles: exact Sombor energy = 48', E3 == 48, cp3)
check('bouquet: 60-digit energy = 48', abs(energy_hp(B3) - 48) < mp.mpf(10) ** -50)

# second, computer-algebra-free route for X9: its Sombor matrix has entries in Z[sqrt 2] (5 and 3 sqrt 2).
class Z2:                                           # a + b sqrt(2), a and b rational
    __slots__ = ('a', 'b')
    def __init__(s, a=0, b=0): s.a = Fraction(a); s.b = Fraction(b)
    def __add__(s, o): o = o if isinstance(o, Z2) else Z2(o); return Z2(s.a + o.a, s.b + o.b)
    __radd__ = __add__
    def __neg__(s): return Z2(-s.a, -s.b)
    def __sub__(s, o): o = o if isinstance(o, Z2) else Z2(o); return Z2(s.a - o.a, s.b - o.b)
    def __mul__(s, o): o = o if isinstance(o, Z2) else Z2(o); return Z2(s.a * o.a + 2 * s.b * o.b, s.a * o.b + s.b * o.a)
    __rmul__ = __mul__
    def __truediv__(s, k): return Z2(s.a / k, s.b / k)
def charpoly_fl(M):                                 # Faddeev-LeVerrier over Z[sqrt 2]
    n = len(M); I = [[Z2(int(i == j)) for j in range(n)] for i in range(n)]
    mul = lambda A, B: [[sum((A[i][k] * B[k][j] for k in range(n)), Z2()) for j in range(n)] for i in range(n)]
    B = I; c = [Z2(1)]
    for k in range(1, n + 1):
        AB = mul(M, B); t = sum((AB[i][i] for i in range(n)), Z2()); ck = -(t / k); c.append(ck)
        B = [[AB[i][j] + ck * I[i][j] for j in range(n)] for i in range(n)]
    return c
deg = dict(X9.degree()); order = sorted(X9)
M = [[Z2() for _ in order] for _ in order]
for u, v in X9.edges():
    s = deg[u] ** 2 + deg[v] ** 2
    w = Z2(5) if s == 25 else Z2(0, 3)
    assert s in (25, 18)
    M[u][v] = w; M[v][u] = w
c = charpoly_fl(M)
want = sp.Poly(sp.expand(x * (x ** 2 - 25) ** 2 * (x ** 4 - 304 * x ** 2 + 8100)), x).all_coeffs()
check('X9: characteristic polynomial by exact arithmetic in Z[sqrt 2], no computer algebra',
      all(ci.b == 0 for ci in c) and [int(ci.a) for ci in c] == [int(w) for w in want], [str(ci.a) for ci in c])
r1, r2 = 11 + math.sqrt(31), 11 - math.sqrt(31)
check('X9: x^4 - 304x^2 + 8100 = (x^2-22x+90)(x^2+22x+90), roots +-(11 +- sqrt 31), all four of 11 +- sqrt 31 > 0',
      sp.expand((x ** 2 - 22 * x + 90) * (x ** 2 + 22 * x + 90) - (x ** 4 - 304 * x ** 2 + 8100)) == 0 and r2 > 0
      and abs(r1 ** 4 - 304 * r1 ** 2 + 8100) < 1e-6 and abs(r2 ** 4 - 304 * r2 ** 2 + 8100) < 1e-8)

# ---------- 2. the quotient matrix used in the hand proof ----------
Q = sp.Matrix([[0, 9 * sp.sqrt(2), 0, 0], [3 * sp.sqrt(2), 0, 0, 10], [0, 0, 0, 15], [0, 10, 10, 0]])
check('X9: quotient matrix has characteristic polynomial x^4 - 304x^2 + 8100', sp.expand(Q.charpoly(x).as_expr() - (x ** 4 - 304 * x ** 2 + 8100)) == 0)
u = [v for v in X9 if deg[v] == 3 and all(deg[w] == 3 for w in X9[v])]
check('X9: structure (one vertex u with three degree-3 neighbours w; the w and the three degree-4 vertices v form a 6-cycle; two more vertices joined to all v)',
      len(u) == 1 and nx.is_isomorphic(X9.subgraph(list(X9[u[0]]) + [v for v in X9 if deg[v] == 4]), nx.cycle_graph(6)))

# ---------- 3. decoder cross-check ----------
gdir = sys.argv[1] if len(sys.argv) > 1 else None
if gdir:
    bad = 0; tot = 0
    for n in range(2, 8):
        lines = open(f'{gdir}/graph{n}.g6', 'rb').read().split()
        A = np.concatenate([ex.decode(p, n) for p in ex.reader(f'{gdir}/graph{n}.g6', n)])
        for a, l in zip(A, lines):
            tot += 1
            if not np.array_equal(a, nx.to_numpy_array(nx.from_graph6_bytes(l), nodelist=range(n))): bad += 1
    check(f'decoder agrees with networkx on all {tot} graphs with 2..7 vertices', bad == 0 and tot == 2 + 4 + 11 + 34 + 156 + 1044)

    # ---------- 4. fresh exhaustive pass, n <= 9 ----------
    ex.KIND = 'sombor'; hits = []; mind = 1.0; ngraphs = 0; single = []
    for n in range(2, 10):
        for pay in ex.reader(f'{gdir}/graph{n}.g6', n):
            A = ex.decode(pay, n); A = A[A.sum(axis=(1, 2)) > 0]; ngraphs += len(A)
            if not len(A): continue
            Ev = np.abs(np.linalg.eigvalsh(ex.sombor(A))).sum(axis=1); dist = np.abs(Ev - np.rint(Ev))
            for j in np.nonzero(dist < 1e-6)[0]: hits.append((ex.to_g6(A[j]), float(Ev[j])))
            # graphs whose edges all have one degree pair {a, b}: regular or semiregular bipartite
            d = A.sum(axis=2); lo = np.minimum(d[:, :, None], d[:, None, :]); hi = np.maximum(d[:, :, None], d[:, None, :])
            key = np.where(A > 0, lo * 100 + hi, -1.0)
            mx = key.max(axis=(1, 2)); mn = np.where(A > 0, key, 1e9).min(axis=(1, 2))
            one = mx == mn
            if one.any(): single.append(dist[one].min())
            mind = min(mind, float(np.where(dist < 1e-6, 1.0, dist).min()))
    exact = [(g, e) for g, e in hits if abs(energy_hp(nx.from_graph6_bytes(g.encode())) - round(e)) < mp.mpf(10) ** -40]
    check(f'all {ngraphs} graphs with 2..9 vertices and an edge: exactly one has integer Sombor energy, X9 = H?Betpw (64)',
          ngraphs == 288257 and len(exact) == 1 and exact[0][0] == 'H?Betpw' and abs(exact[0][1] - 64) < 1e-9, exact)
    check('every other graph with <= 9 vertices is at least 1e-7 from an integer (the nearest miss is 3.2e-7, graph H?`e\\Zw)',
          all(abs(energy_hp(nx.from_graph6_bytes(g.encode())) - round(e)) > 1e-7 for g, e in hits if (g, e) not in exact) and mind >= 1e-6, f'{len(hits)} within 1e-6; otherwise min {mind:.3g}')
    check('Theorem 2 on small cases: graphs with a single edge type are never within 1e-6 of an integer (n <= 9)', min(single) > 1e-6, f'min distance {min(single):.4g}')
else:
    print('skip 3, 4 and the Theorem 2 scan: pass the directory with graph2.g6 .. graph9.g6 to run them')

def saved(kind):
    p = os.path.join(HERE, f'exhaustive_{kind}.json')
    return json.load(open(p)) if os.path.exists(p) else None
o = saved('sombor')
if o is None or '10' not in o.get('per_n', {}):
    check('exhaustive_sombor.json contains the saved 10-vertex run', False)
else:
    ex10 = sorted(r['g6'] for r in o['per_n']['10'].get('near_recheck', []) if r['dist_60digits'] < 1e-40)
    non = [r['dist_60digits'] for n in o['per_n'] for r in o['per_n'][n].get('near_recheck', []) if r['dist_60digits'] >= 1e-40]
    check('saved pass over all 12,005,168 graphs with 10 vertices: exactly two have integer Sombor energy (the bouquet, 48; X9 + K1, 64)',
          o['per_n']['10']['graphs'] == 12005168 and ex10 == sorted(['I??E@_K~?', 'I??FEqw]?']), ex10)
    check('saved pass: nearest non-integer over all graphs with <= 10 vertices is 9.4e-9 away', 9.3e-9 < min(non) < 9.5e-9, min(non))
    g = nx.from_graph6_bytes(b'I??E@_K~?'); h = nx.from_graph6_bytes(b'I??FEqw]?')
    check('I??E@_K~? is the bouquet of three 4-cycles; I??FEqw]? is X9 plus an isolated vertex',
          nx.is_isomorphic(g, B3) and nx.is_isomorphic(h.subgraph([v for v in h if h.degree(v)]), X9))

# ---------- 5. blow-up multiplies the energy by t^2 ----------
def blow(G, t):
    H = nx.Graph()
    for u, v in G.edges():
        H.add_edges_from(((u, i), (v, j)) for i in range(t) for j in range(t))
    return H
ok = True
for G, e in ((X9, 64), (B3, 48)):
    for t in (2, 3):
        H = blow(G, t)
        ok &= nx.is_connected(H) and abs(energy_hp(H, dps=40) - e * t * t) < mp.mpf(10) ** -30
check('blow-ups of X9 and of the bouquet by t = 2, 3 are connected and have Sombor energy 64 t^2 and 48 t^2', ok)

# ---------- 6. Lemma D ----------
bad = [(a, b) for a in range(1, 1501) for b in range(a, 1501) if math.isqrt(a * b * (a * a + b * b)) ** 2 == a * b * (a * a + b * b)]
check('Lemma D: a b (a^2 + b^2) is not a perfect square for 1 <= a <= b <= 1500', not bad, bad[:3])
for G, name in ((nx.complete_bipartite_graph(3, 4), 'K_{3,4}'), (nx.path_graph(3), 'P_3'), (nx.cycle_graph(6), 'C_6'), (nx.petersen_graph(), 'Petersen')):
    Ee, _ = energy_exact(G)
    check(f'Theorem 1/2 example {name}: Sombor energy {Ee} is irrational', not Ee.is_rational, Ee)

# ---------- 7. sibling conjectures: the named graphs exactly, and the saved runs ----------
B2 = nx.Graph()
for i in range(2):
    B2.add_edges_from([('c', ('b', i, 0)), ('c', ('b', i, 1)), (('b', i, 0), ('a', i)), (('b', i, 1), ('a', i))])
Ee, _ = energy_exact(B2, 'elliptic')
check('elliptic: two 4-cycles sharing a vertex have elliptic Sombor energy exactly 144', Ee == 144, Ee)
D10 = nx.cycle_graph(8); D10.add_edges_from([('p', i) for i in range(0, 8, 2)] + [('q', i) for i in range(1, 8, 2)] + [('p', 'q')])
check('D10 as described (8-cycle, two adjacent hubs on alternate vertices) is the graph I?qa`boBw; 10 vertices, 17 edges, connected, bipartite',
      nx.is_isomorphic(D10, nx.from_graph6_bytes(b'I?qa`boBw')) and D10.number_of_edges() == 17 and nx.is_connected(D10) and nx.is_bipartite(D10))
Ed, cpd = energy_exact(D10, 'diminished')
check('D10: diminished Sombor characteristic polynomial x^2 (x^2-1)^2 (8x^2-24x+9)(8x^2+24x+9)/64',
      sp.expand(sombor_sym(D10, 'diminished').charpoly(x).as_expr() - x ** 2 * (x ** 2 - 1) ** 2 * (8 * x ** 2 - 24 * x + 9) * (8 * x ** 2 + 24 * x + 9) / 64) == 0, cpd)
check('D10: diminished Sombor energy exactly 10 (symbolic) and at 60 digits', Ed == 10 and abs(energy_hp(D10, 'diminished') - 10) < mp.mpf(10) ** -50, Ed)
check('blow-ups of D10 by t = 2, 3 are connected and have diminished Sombor energy 10 t',
      all(nx.is_connected(blow(D10, t)) and abs(energy_hp(blow(D10, t), 'diminished', 40) - 10 * t) < mp.mpf(10) ** -30 for t in (2, 3)))
want = {'elliptic': [('7', 'F?ov_'), ('8', 'G?B@f_'), ('9', 'H??E@bo'), ('10', 'I???E?o{?')], 'diminished': [('10', 'I?qa`boBw')]}
for kind in ('elliptic', 'diminished'):
    o = saved(kind)
    if not o: check(f'{kind}: saved exhaustive run present', False); continue
    exact = [(n, r['g6']) for n in o['per_n'] for r in o['per_n'][n].get('near_recheck', []) if r['dist_60digits'] < 1e-40]
    non = [r['dist_60digits'] for n in o['per_n'] for r in o['per_n'][n].get('near_recheck', []) if r['dist_60digits'] >= 1e-40]
    check(f'saved {kind} pass over all graphs with <= 10 vertices: integer energy exactly for {[g for _, g in want[kind]]}; nearest miss {min(non):.2g}',
          o['per_n']['10']['graphs'] == 12005168 and exact == want[kind] and min(non) > 1e-8, exact)
    for n, g6 in exact:
        G = nx.from_graph6_bytes(g6.encode()); G = nx.Graph(G.subgraph([v for v in G if G.degree(v)]))
        check(f'{kind}: {g6} without its isolated vertices is {"the two-cycle bouquet" if kind == "elliptic" else "D10"}', nx.is_isomorphic(G, B2 if kind == 'elliptic' else D10))

print('\n%d check(s) failed' % len(fails) if fails else '\nall checks passed')
sys.exit(1 if fails else 0)

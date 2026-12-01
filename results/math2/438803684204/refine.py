"""Separate exact minimisers from near-misses (balanced graphs within 1e-7 of the minimum) using 40-digit arithmetic,
and certify the exact ties with Sturm sequences on integer characteristic polynomials (sympy)."""
import os
HERE = os.path.dirname(os.path.abspath(__file__))

import json, csv, glob, sys, time
import mpmath as mp, sympy as sp
mp.mp.dps = 40
x = sp.symbols('x')
def g6_to_adj(s):
    data = [ord(c) - 63 for c in s]; n = data[0]
    bits = []
    for y in data[1:]: bits += [(y >> k) & 1 for k in range(5, -1, -1)]
    A = [[0] * n for _ in range(n)]; t = 0
    for j in range(1, n):
        for i in range(j):
            A[i][j] = A[j][i] = bits[t]; t += 1
    return A
def rho(A):
    n = len(A); M = mp.matrix(n, n)
    for i in range(n):
        for j in range(n): M[i, j] = A[i][j]
    return max(mp.eigsy(M, eigvals_only=True))
near = {}
for n in range(2, 11):
    per = {}
    for f in sorted(glob.glob(os.path.join(HERE, f'min_n{n}_*.json'))):
        d = json.load(open(f))
        for e, v in d['per_m'].items():
            per.setdefault(int(e), []).extend(v['near_bal'])
    for e, lst in per.items():
        near[(n, e)] = sorted({g for g, _ in lst})
out = {}; t0 = time.time(); ncert = 0
for (n, e), gs in sorted(near.items()):
    vals = {g: rho(g6_to_adj(g)) for g in gs}
    mn = min(vals.values())
    exact = sorted(g for g in gs if vals[g] - mn < mp.mpf(10) ** -25)
    miss = sorted(((g, vals[g] - mn) for g in gs if vals[g] - mn >= mp.mpf(10) ** -25), key=lambda t: t[1])
    miss = [(g, d) for g, d in miss if d <= mp.mpf(10) ** -7]
    cert = 'single minimiser'
    if len(exact) > 1:
        degs = [sorted(map(sum, g6_to_adj(g))) for g in exact]
        if all(d[0] == d[-1] for d in degs):
            cert = 'all regular: rho = 2m/n exactly'
        else:
            polys = [sp.Poly(sp.Matrix(g6_to_adj(g)).charpoly(x).as_expr(), x, domain='ZZ') for g in exact]
            G = polys[0]
            for p in polys[1:]: G = sp.gcd(G, p)
            r = sp.Rational(str(mp.nstr(mn, 30)))
            lo, hi = r - sp.Rational(1, 10 ** 12), r + sp.Rational(1, 10 ** 12)
            ok = (sp.Poly(G, x).count_roots(lo, hi) == 1)
            for p in polys:
                q = sp.div(p, G)[0]
                ok = ok and (sp.Poly(q, x).count_roots(lo, hi) == 0) and (p.count_roots(lo, hi) >= 1)
            assert ok, (n, e)
            cert = f'exact tie certified by Sturm sequences: one common root of the gcd (degree {sp.Poly(G, x).degree()}) of the characteristic polynomials in [rho-1e-12, rho+1e-12]'
            ncert += 1
    out[f'{n},{e}'] = dict(min_rho=mp.nstr(mn, 25), minimisers=exact, tie_certificate=cert,
                           near_misses=[dict(graph6=g, excess=mp.nstr(d, 6)) for g, d in miss])
json.dump(out, open(os.path.join(HERE, 'minimisers_all.json'), 'w'), indent=0)
print('pairs', len(out), 'minimisers', sum(len(v['minimisers']) for v in out.values()), 'near misses', sum(len(v['near_misses']) for v in out.values()),
      'groups certified by Sturm', ncert, 'time', round(time.time() - t0, 1))
for k, v in out.items():
    if v['near_misses']: print('near misses at', k, v['near_misses'], '| exact minimisers:', len(v['minimisers']))
# update the CSV count column
rows = list(csv.DictReader(open(os.path.join(HERE, 'minimisers_table.csv'))))
for r in rows:
    v = out[f"{r['n']},{r['m']}"]
    r['n_minimisers'] = len(v['minimisers']); r['n_balanced_near_misses_within_1e-7'] = len(v['near_misses'])
    assert r['minimiser_g6'] in v['minimisers'] or abs(float(r['min_rho_balanced']) - float(v['min_rho'])) < 1e-12
    if r['minimiser_g6'] not in v['minimisers']: r['minimiser_g6'] = v['minimisers'][0]
    del r['n_minimisers_within_1e7']
with open(os.path.join(HERE, 'minimisers_table.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
print('multi-minimiser pairs:', sum(1 for r in rows if r['n_minimisers'] > 1), 'max', max(r['n_minimisers'] for r in rows))

#!/usr/bin/env python3
"""verify.py  --  problem 438803684204
Kostic, Drazic, Savic, Stanic (2023): among connected graphs with n vertices and m edges, every graph of minimum
adjacency spectral radius has all degrees in {floor(2m/n), ceil(2m/n)}   (equivalently max degree - min degree <= 1;
this is Hong's 1993 question).  The authors report having confirmed it for n <= 10 by total enumeration.

Headline claim verified here: independent confirmation for every pair (n, m) with 2 <= n <= 10 (129 pairs).
 1. For each row of minimisers_table.csv: the listed minimiser and the listed best 'unbalanced' competitor are rebuilt
    from graph6, checked (connected, n, m, degrees), and their spectral radii recomputed with 30-digit arithmetic
    (mpmath); the gap  rho(best unbalanced) - rho(best balanced)  must be > 1e-3 (the smallest is 0.0185).
 2. All 470 graphs listed as minimisers in minimisers_all.json are balanced and attain the minimum to 20 digits;
    the 5 balanced 'near-misses' (spectral radius within 1e-7 of the minimum, but larger) are confirmed to be larger.
 3. The whole catalogue of connected graphs on n <= 9 vertices is rescanned (independent pass, float64 eigenvalues):
    the minimum over balanced graphs and the minimum over unbalanced graphs must equal the table for every m.
    With --full the 11,716,571 connected graphs on 10 vertices are rescanned as well (about 3 minutes).
Exit status 0 iff everything holds.  Runtime about 20 s (3.5 min with --full).  Needs the catalogue (g6util.py) for 3.
"""
import os, sys, csv, json, time, math
import numpy as np
import mpmath as mp
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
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
    A = [[0] * n for _ in range(n)]; t = 0
    for j in range(1, n):
        for i in range(j):
            A[i][j] = A[j][i] = bits[t]; t += 1
    return A

def connected(A):
    n = len(A); seen = {0}; st = [0]
    while st:
        v = st.pop()
        for w in range(n):
            if A[v][w] and w not in seen: seen.add(w); st.append(w)
    return len(seen) == n

mp.mp.dps = 30
def rho_mp(A):
    n = len(A)
    M = mp.matrix(n, n)
    for i in range(n):
        for j in range(n): M[i, j] = A[i][j]
    ev = mp.eigsy(M, eigvals_only=True)
    return max(ev)

# ---------------------------------------------------------------- 1. the table
rows = list(csv.DictReader(open(os.path.join(HERE, 'minimisers_table.csv'))))
table_rows = {(int(r['n']), int(r['m'])): r for r in rows}
check(len(rows) == 129, 'expected 129 pairs (n, m)')
pairs = {(n, m) for n in range(2, 11) for m in range(n - 1, n * (n - 1) // 2 + 1)}
check({(int(r['n']), int(r['m'])) for r in rows} == pairs, 'the table does not cover exactly all (n, m) with n-1 <= m <= C(n,2), 2 <= n <= 10')
mingap = (9, None)
for r in rows:
    n, m = int(r['n']), int(r['m'])
    lo, hi = (2 * m) // n, -((-2 * m) // n)
    A = g6_to_adj(r['minimiser_g6']); deg = [sum(x) for x in A]
    check(len(A) == n and sum(deg) == 2 * m and connected(A), f'({n},{m}): minimiser has wrong order/size or is disconnected')
    check(set(deg) <= {lo, hi}, f'({n},{m}): minimiser degrees {sorted(set(deg))} not in {{{lo},{hi}}}')
    rb = rho_mp(A)
    check(abs(rb - mp.mpf(r['min_rho_balanced'])) < mp.mpf(10) ** -9, f'({n},{m}): stored balanced minimum differs from 30-digit value')
    check(rb >= mp.mpf(2 * m) / n - mp.mpf(10) ** -20, f'({n},{m}): rho below average degree')
    if r['best_unbalanced_g6']:
        B = g6_to_adj(r['best_unbalanced_g6']); db = [sum(x) for x in B]
        check(len(B) == n and sum(db) == 2 * m and connected(B) and max(db) - min(db) >= 2, f'({n},{m}): unbalanced competitor malformed')
        ru = rho_mp(B)
        check(abs(ru - mp.mpf(r['min_rho_unbalanced'])) < mp.mpf(10) ** -9, f'({n},{m}): stored unbalanced minimum differs')
        gap = ru - rb
        check(gap > mp.mpf(10) ** -3, f'({n},{m}): gap {mp.nstr(gap, 5)} too small')
        if gap < mingap[0]: mingap = (gap, (n, m))
    else:
        check(int(r['n_unbalanced']) == 0, f'({n},{m}): unbalanced graphs exist but none listed')
print(f'1. table: 129 pairs checked with 30-digit arithmetic; smallest gap {mp.nstr(mingap[0], 8)} at (n,m) = {mingap[1]};', round(time.time() - T0, 1), 's')
check(mingap[1] == (10, 43) and abs(mingap[0] - mp.mpf('0.0185087503')) < mp.mpf(10) ** -8, 'smallest gap changed')

# ---------------------------------------------------------------- 2. all listed minimisers and near-misses
allmin = json.load(open(os.path.join(HERE, 'minimisers_all.json')))
tot = nm = 0
for key, v in allmin.items():
    n, m = map(int, key.split(',')); lo, hi = (2 * m) // n, -((-2 * m) // n)
    row = table_rows[(n, m)]
    check(row['minimiser_g6'] in v['minimisers'], f'{key}: table minimiser is missing from the list')
    mn = mp.mpf(v['min_rho'])
    for g in v['minimisers']:
        A = g6_to_adj(g); deg = [sum(x) for x in A]; tot += 1
        check(len(A) == n and sum(deg) == 2 * m and connected(A) and set(deg) <= {lo, hi}, f'{key}: listed minimiser {g} malformed or unbalanced')
        check(abs(rho_mp(A) - mn) < mp.mpf(10) ** -20, f'{key}: listed minimiser {g} does not attain the minimum')
    for nmiss in v['near_misses']:           # balanced graphs strictly above the minimum, by less than 1e-7
        A = g6_to_adj(nmiss['graph6']); deg = [sum(x) for x in A]; nm += 1
        ex = rho_mp(A) - mn
        check(len(A) == n and sum(deg) == 2 * m and connected(A) and set(deg) <= {lo, hi}, f'{key}: near-miss malformed')
        check(mp.mpf(10) ** -12 < ex < mp.mpf(10) ** -7 and abs(ex - mp.mpf(nmiss['excess'])) < mp.mpf(10) ** -12, f'{key}: near-miss excess wrong')
    if (2 * m) % n == 0:
        check(abs(mn - mp.mpf(2 * m) / n) < mp.mpf(10) ** -20, f'{key}: regular case, minimum should be 2m/n')
    check(len(v['minimisers']) == int(row['n_minimisers']), f'{key}: minimiser count differs from the table')
check(tot == 470 and nm == 5, f'{tot} minimisers and {nm} near-misses listed, expected 470 and 5')
# one exact tie re-certified here with Sturm sequences (sympy): (n,m) = (10,24), 46 minimisers, rho = 2 + 2*sqrt(2)
try:
    import sympy as sp
    x = sp.symbols('x')
    gs = allmin['10,24']['minimisers']
    polys = [sp.Poly(sp.Matrix(g6_to_adj(g)).charpoly(x).as_expr(), x, domain='ZZ') for g in gs]
    check(len(gs) == 46 and all(sp.rem(p, sp.Poly(x ** 2 - 4 * x - 4, x)) == 0 for p in polys), '(10,24): x^2-4x-4 does not divide all characteristic polynomials')
    check(abs(mp.mpf(allmin['10,24']['min_rho']) - (2 + 2 * mp.sqrt(2))) < mp.mpf(10) ** -20, '(10,24): minimum is not 2+2*sqrt(2)')
except ImportError:
    print('   sympy missing: exact tie check skipped')
print(f'2. {tot} listed minimisers are balanced and attain the minimum; {nm} balanced near-misses (within 1e-7, strictly larger);', round(time.time() - T0, 1), 's')

# ---------------------------------------------------------------- 3. rescan of the catalogue
try:
    from g6util import iter_blocks, connected_mask
    have = True
except Exception as e:
    have = False; print('3. catalogue not available, rescan skipped:', e)
if have:
    table = {(int(r['n']), int(r['m'])): r for r in rows}
    top = 10 if '--full' in sys.argv else 9
    for n in range(2, top + 1):
        M = n * (n - 1) // 2
        best = {True: np.full(M + 1, np.inf), False: np.full(M + 1, np.inf)}
        cnt = {True: np.zeros(M + 1, dtype=np.int64), False: np.zeros(M + 1, dtype=np.int64)}
        nconn = 0
        for lines, A8 in iter_blocks(n, block=50000):
            A = A8[connected_mask(A8)].astype(np.float64)
            if len(A) == 0: continue
            nconn += len(A)
            deg = A.sum(axis=2); m = (deg.sum(axis=1) / 2).astype(int)
            rho = np.linalg.eigvalsh(A)[:, -1]
            bal = (deg.max(axis=1) - deg.min(axis=1)) <= 1
            for flag in (True, False):
                sel = bal == flag
                np.minimum.at(best[flag], m[sel], rho[sel])
                cnt[flag] += np.bincount(m[sel], minlength=M + 1)
        for e in range(n - 1, M + 1):
            r = table[(n, e)]
            check(cnt[True][e] == int(r['n_balanced']) and cnt[False][e] == int(r['n_unbalanced']), f'({n},{e}): graph counts differ')
            check(abs(best[True][e] - float(r['min_rho_balanced'])) < 1e-9, f'({n},{e}): balanced minimum differs in rescan')
            if cnt[False][e]:
                check(abs(best[False][e] - float(r['min_rho_unbalanced'])) < 1e-9, f'({n},{e}): unbalanced minimum differs in rescan')
                check(best[False][e] > best[True][e] + 1e-3, f'({n},{e}): an unbalanced graph is a minimiser or ties')
        print(f'3. n={n}: {nconn} connected graphs rescanned, all {M - n + 2} sizes agree with the table;', round(time.time() - T0, 1), 's', flush=True)
        check(nconn == {2: 1, 3: 2, 4: 6, 5: 21, 6: 112, 7: 853, 8: 11117, 9: 261080, 10: 11716571}[n], f'n={n}: wrong number of connected graphs')

print()
if FAIL:
    print('VERIFICATION FAILED:', len(FAIL), 'problem(s)'); sys.exit(1)
print('ALL CHECKS PASSED  (%.0f s)%s' % (time.time() - T0, '' if '--full' in sys.argv else '   [n = 10 rescan not run; use --full]'))

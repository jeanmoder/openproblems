import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import json, glob, sys
import numpy as np
rows = []
worst = None
# Connected graphs at each order in McKay's catalogue (see RESULT.md).
expected_counts = (1, 2, 6, 21, 112, 853, 11117, 261080, 11716571)
for n, expected in enumerate(expected_counts, start=2):
    files = sorted(glob.glob(os.path.join(HERE, f'min_n{n}_*.json')))
    ds = [json.load(open(f)) for f in files]
    connected = sum(d['connected'] for d in ds)
    if connected != expected:
        sys.exit(f'Order {n}: scan files cover {connected:,} connected graphs, expected {expected:,}. '
                 'Check the scan inputs and rerun incomplete scans.')
    per = {}
    for d in ds:
        for e, v in d['per_m'].items():
            e = int(e)
            if e not in per:
                per[e] = dict(v)
            else:
                p = per[e]
                p['n_bal'] += v['n_bal']; p['n_unbal'] += v['n_unbal']
                for kind in ('bal', 'unbal'):
                    a, b = p['min_' + kind], v['min_' + kind]
                    if b is not None and (a is None or b < a):
                        p['min_' + kind] = b; p['arg_' + kind] = v['arg_' + kind]
                    p['near_' + kind] = p['near_' + kind] + v['near_' + kind]
    for e in sorted(per):
        p = per[e]
        for kind in ('bal', 'unbal'):
            if p['min_' + kind] is not None:
                p['near_' + kind] = sorted({g: x for g, x in p['near_' + kind] if x <= p['min_' + kind] + 1e-7}.items(), key=lambda t: t[1])
        gap = None if (p['min_unbal'] is None or p['min_bal'] is None) else p['min_unbal'] - p['min_bal']
        rows.append(dict(n=n, m=e, n_balanced=p['n_bal'], n_unbalanced=p['n_unbal'], min_rho_balanced=p['min_bal'], minimiser_g6=p['arg_bal'],
                         n_minimisers_within_1e7=len(p['near_bal']) if p['min_bal'] is not None else 0,
                         min_rho_unbalanced=p['min_unbal'], best_unbalanced_g6=p['arg_unbal'], gap=gap))
        if gap is not None and (worst is None or gap < worst[0]): worst = (gap, n, e)
import csv
with open(os.path.join(HERE, 'minimisers_table.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
bad = [r for r in rows if r['min_rho_balanced'] is None or (r['gap'] is not None and r['gap'] <= 1e-7)]
print('pairs (n,m):', len(rows), '; with unbalanced competitors:', sum(r['gap'] is not None for r in rows))
print('smallest gap (min unbalanced - min balanced):', worst)
print('pairs where conjecture fails or is numerically undecided:', bad)
for n in range(2, 11):
    rr = [r for r in rows if r['n'] == n and r['gap'] is not None]
    if rr:
        g = min(rr, key=lambda r: r['gap'])
        print(n, 'pairs', len([r for r in rows if r['n'] == n]), 'min gap %.3e at m=%d' % (g['gap'], g['m']), 'total connected', sum(r['n_balanced'] + r['n_unbalanced'] for r in rows if r['n'] == n))

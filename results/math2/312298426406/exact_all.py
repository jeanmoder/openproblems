"""Exact verification of every violator found by the exhaustive scans (n=9 and n=10), both methods must agree on the list."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import sys, json, csv, time
from exact import *
t0 = time.time()
rows = []
summary = {}
for n in (9, 10):
    # method 2 lists
    v2 = {}
    for f in ([os.path.join(HERE, f'm2_n{n}_0.json')] if n == 9 else [os.path.join(HERE, f'm2_n{n}_0.json'), os.path.join(HERE, f'm2_n{n}_1.json')]):
        for e in json.load(open(f))['violators']: v2[e['g6']] = e
    # method 1 (eigenvalues): only the counts are kept (scan_summary.json); they must agree with the method-2 list
    n1 = json.load(open(os.path.join(HERE, 'scan_summary.json')))['method1_eigenvalues_and_pinv'][str(n)]['spec_viol_any']
    assert n1 == len(v2), (n1, len(v2))
    c1 = c2 = cb = 0; m1c = m2c = 0
    for g6 in sorted(v2):
        A = g6_to_adj(g6)
        r1, r0, rm = R_spec(A, 1), R_spec(A, 0), R_spec(A, -1)
        mp1, mpm = R_mp(A, 1), R_mp(A, -1)
        f1, f2 = r1 < r0, rm > r0
        assert f1 or f2
        assert f1 == v2[g6]['v1'] and f2 == v2[g6]['v2']
        c1 += f1; c2 += f2; cb += (f1 and f2); m1c += (mp1 < r0); m2c += (mpm > r0)
        deg = sorted(sum(r) for r in A)
        rows.append(dict(graph6=g6, n=n, m=sum(deg) // 2, degrees=' '.join(map(str, deg)),
                         R_plus1=str(r1), R_0=str(r0), R_minus1=str(rm),
                         R_plus1_float='%.10f' % float(r1), R_0_float='%.10f' % float(r0), R_minus1_float='%.10f' % float(rm),
                         first_ineq_fails=int(f1), second_ineq_fails=int(f2),
                         MP_R_plus1='%.10f' % float(mp1), MP_R_minus1='%.10f' % float(mpm), MP_first_fails=int(mp1 < r0), MP_second_fails=int(mpm > r0)))
    summary[n] = dict(counterexamples=len(v2), first_ineq_fails=int(c1), second_ineq_fails=int(c2), both_fail=int(cb),
                      of_these_MP_first_fails=int(m1c), of_these_MP_second_fails=int(m2c))
    print(n, summary[n], round(time.time() - t0, 1), flush=True)
with open(os.path.join(HERE, 'counterexamples_n9_n10.csv'), 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
json.dump(summary, open(os.path.join(HERE, 'exact_summary.json'), 'w'), indent=1)

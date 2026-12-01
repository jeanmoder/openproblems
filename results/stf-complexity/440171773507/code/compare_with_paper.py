#!/usr/bin/env python3
"""Step 1b: print the comparison with the numbers reported in Neely, Park & Baltay (2024), including the
stress drops of their eq. 3 (k = 0.37, beta = 3600 m/s, c = 0.77), from baseline.csv.

Usage: python -I compare_with_paper.py baseline.csv
"""
import sys
import numpy as np
import pandas as pd
d = pd.read_csv(sys.argv[1])
o = d[d.kind == 'opt'].reset_index(drop=True)
rng = np.random.default_rng(1)
def boot_med(x, nb=1000):
    x = np.asarray(x); n = len(x)
    m = np.array([np.median(x[rng.integers(0, n, n)]) for _ in range(nb)])
    return np.median(x), np.percentile(m, 2.5), np.percentile(m, 97.5)
OFF = 0.633
for label, s in (('all events in current archive', o), ('events through 2021 (paper period)', o[o.year <= 2021])):
    print('=====', label, 'n =', len(s))
    print('  Mw range %.3f-%.3f; shifted by -%.3f: %.2f-%.2f' % (s.Mw.min(), s.Mw.max(), OFF, s.Mw.min()-OFF, s.Mw.max()-OFF))
    print('  median BRE  %.3f (%.3f-%.3f)   [paper 0.97 (0.93-1.01)]' % boot_med(s.BRE))
    print('  median BRE(diff) %.3f (%.3f-%.3f)' % boot_med(s.BRE_diff))
    print('  median BRE(cat M0) %.3f (%.3f-%.3f)' % boot_med(s.BRE_catM0))
    print('  median decay %.3f (%.3f-%.3f)  [paper 1.94 (1.93-1.95)]' % boot_med(s.decay))
    print('  median decay(log interp) %.3f (%.3f-%.3f)' % boot_med(s.decay_loginterp))
    print('  BRE range %.2f-%.1f [paper 0.3-152]; decay range %.2f-%.2f [paper 1.2-3.4]' % (s.BRE.min(), s.BRE.max(), s.decay.min(), s.decay.max()))
    q = ((s.decay < 2) & (s.BRE > 1)).sum(), ((s.decay > 2) & (s.BRE > 1)).sum(), ((s.decay < 2) & (s.BRE < 1)).sum(), ((s.decay > 2) & (s.BRE < 1)).sum()
    print('  quadrants: decay<2&BRE>1 %d [paper 1398]; decay>2&BRE>1 %d; decay<2&BRE<1 %d; decay>2&BRE<1 %d' % q)
    # stress drops (eq. 3) k=0.37 beta=3600 c=0.77
    k, beta, c = 0.37, 3600.0, 0.77
    dsT = 7/16 * s.area * (c/(k*beta*s['T']))**3 / 1e6
    dsF = 7/16 * s.area * (s.fc2/(k*beta))**3 / 1e6
    print('  log10 dsT mean %.3f sd %.3f [paper 0.02, 0.81]; log10 dsF mean %.3f sd %.3f [paper -0.06, 0.52]; corr %.3f [paper 0.74]' % (
        np.log10(dsT).mean(), np.log10(dsT).std(), np.log10(dsF).mean(), np.log10(dsF).std(), np.corrcoef(np.log10(dsT), np.log10(dsF))[0, 1]))
    pm = s.Mw - OFF
    centres = np.arange(5.25, 7.76, 0.25)
    paper_bre = [0.8, 0.9, 1.0, 1.1, 1.2, 1.2, 1.3, 1.6, 3.3, 2.4, 3.1]
    paper_dec = [2.1, 2.0, 1.9, 1.8, 1.8, 1.8, 1.7, 1.7, 1.6, 1.6, 1.5]
    paper_dsT = [2.1, 1.7, 2.2, 2.4, 2.8, 4.6, 5.3, 5.3, 1.4, 2.6, 1.7]
    paper_dsF = [0.5, 0.6, 0.9, 1.1, 1.6, 2.2, 3.2, 4.4, 3.1, 5.4, 4.0]
    print('  bin(paper Mw)  SCARDEC Mw    n   decay med (95%% CI)   paper | BRE med (95%% CI)  paper | dsT  paper | dsF paper')
    for j, cc in enumerate(centres):
        b = (pm >= cc - 0.125) & (pm < cc + 0.125)
        if b.sum() < 3: continue
        dm = boot_med(s.decay[b]); bm = boot_med(s.BRE[b])
        print('   %.2f          %.2f      %4d   %.2f (%.2f-%.2f)   %.1f | %.2f (%.2f-%.2f)   %.1f | %.2f %.1f | %.2f %.1f' % (
            cc, cc + OFF, b.sum(), dm[0], dm[1], dm[2], paper_dec[j], bm[0], bm[1], bm[2], paper_bre[j],
            np.median(dsT[b]), paper_dsT[j], np.median(dsF[b]), paper_dsF[j]))

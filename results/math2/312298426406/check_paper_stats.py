"""Reproduce the statistics of Section 5.2 of Estrada-Mugnolo (11,117 connected graphs on 8 vertices)
under both readings of R_alpha, to identify which one the authors computed.
Paper: E_{-1}>1 for 10,640 graphs; E_{1}>1 for 91 graphs; 461 graphs with E_1<1 and E_{-1}<1; 17 graphs with E_1=E_{-1}=1."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import sys, warnings, json
import numpy as np
warnings.filterwarnings('ignore')
from g6util import *
n = 8
res = {}
for lines, A8 in iter_blocks(n, block=20000):
    mask = connected_mask(A8)
    A = A8[mask].astype(float)
    N = len(A)
    k = A.sum(axis=2)
    eye = np.eye(n)[None]
    L0 = k[:, :, None] * eye - A
    R0 = n * (1.0 / np.linalg.eigvalsh(L0)[:, 1:]).sum(axis=1)
    vol = k.sum(axis=1)
    out = {}
    for alpha, name in ((1, '1'), (-1, 'm1')):
        C = A * (k[:, :, None] / k[:, None, :]) ** alpha
        xi = C.sum(axis=2)
        S = xi[:, :, None] * eye - A
        Rs = n * (1.0 / np.linalg.eigvalsh(S)[:, 1:]).sum(axis=1)
        P = np.linalg.pinv(xi[:, :, None] * eye - C, rcond=1e-10)
        Rm = n * np.trace(P, axis1=1, axis2=2) - P.sum(axis=(1, 2))
        vola = xi.sum(axis=1)
        out['Es' + name] = vol / vola * R0 / Rs
        out['Em' + name] = vol / vola * R0 / Rm
    tol = 1e-9
    for tag in ('s', 'm'):
        E1, Em1 = out['E' + tag + '1'], out['E' + tag + 'm1']
        res[tag] = dict(connected=N,
                        E_m1_gt_1=int((Em1 > 1 + tol).sum()), E_1_gt_1=int((E1 > 1 + tol).sum()),
                        both_lt_1=int(((E1 < 1 - tol) & (Em1 < 1 - tol)).sum()),
                        both_eq_1=int(((abs(E1 - 1) <= tol) & (abs(Em1 - 1) <= tol)).sum()),
                        E1_ge_1_implies_Em1_ge_1=bool((Em1[E1 >= 1 - tol] >= 1 - tol).all()))
print('paper   : connected 11117, E_-1>1: 10640, E_1>1: 91, both<1: 461, both=1: 17')
print('spectral:', res['s'])
print('MP      :', res['m'])
json.dump(res, open(os.path.join(HERE, 'paper_stats_n8.json'), 'w'), indent=1)

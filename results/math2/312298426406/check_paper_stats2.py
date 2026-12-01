"""Try several variants of the 'efficiency' E_alpha to see whether any reproduces the paper's n=8 counts
(E_-1>1: 10640; E_1>1: 91; both<1: 461; both=1: 17)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import sys, warnings, itertools
import numpy as np
warnings.filterwarnings('ignore')
from g6util import *
n = 8
blocks = list(iter_blocks(n, block=20000))
A8 = np.concatenate([b[1] for b in blocks]); mask = connected_mask(A8); A = A8[mask].astype(float)
N = len(A); k = A.sum(axis=2); eye = np.eye(n)[None]
L0 = k[:, :, None] * eye - A
R0 = n * (1.0 / np.linalg.eigvalsh(L0)[:, 1:]).sum(axis=1)
vol = k.sum(axis=1)
R = {}; V = {}
for alpha, name in ((1, '1'), (-1, 'm1')):
    C = A * (k[:, :, None] / k[:, None, :]) ** alpha
    xi = C.sum(axis=2)
    S = xi[:, :, None] * eye - A
    R['spec', name] = n * (1.0 / np.linalg.eigvalsh(S)[:, 1:]).sum(axis=1)
    P = np.linalg.pinv(xi[:, :, None] * eye - C, rcond=1e-10)
    R['mp', name] = n * np.trace(P, axis1=1, axis2=2) - P.sum(axis=(1, 2))
    # non-symmetrised Omega = P_vv + P_ww - 2 P_vw summed over v<w
    iu = np.triu_indices(n, 1)
    R['mp_upper', name] = (n - 1) * np.trace(P, axis1=1, axis2=2) - 2 * P[:, iu[0], iu[1]].sum(axis=1)
    R['mp_lower', name] = (n - 1) * np.trace(P, axis1=1, axis2=2) - 2 * P[:, iu[1], iu[0]].sum(axis=1)
    # symmetric conductances (k_v k_w)^(-alpha): the reversible degree-biased walk
    W = A * (k[:, :, None] * k[:, None, :]) ** (-alpha)
    Lw = W.sum(axis=2)[:, :, None] * eye - W
    R['symcond', name] = n * (1.0 / np.linalg.eigvalsh(Lw)[:, 1:]).sum(axis=1)
    # pinv of the transpose-symmetrised Laplacian (L+L^T)/2
    La = xi[:, :, None] * eye - C
    Ls = (La + La.transpose(0, 2, 1)) / 2
    Ps = np.linalg.pinv(Ls, rcond=1e-10)
    R['symm_part', name] = n * np.trace(Ps, axis1=1, axis2=2) - Ps.sum(axis=(1, 2))
    V['hb', name] = xi.sum(axis=1)
    V['symcond', name] = W.sum(axis=(1, 2))
    V['one', name] = vol
tol = 1e-9
print('target: E_-1>1: 10640 ; E_1>1: 91 ; both<1: 461 ; both=1: 17')
for rk in ('spec', 'mp', 'mp_upper', 'mp_lower', 'symcond', 'symm_part'):
    for vk in ('hb', 'symcond', 'one'):
        for inv in (False, True):
            E1 = vol / V[vk, '1'] * R0 / R[rk, '1']; Em1 = vol / V[vk, 'm1'] * R0 / R[rk, 'm1']
            if inv: E1, Em1 = 1 / E1, 1 / Em1
            print(f'{rk:10s} vol={vk:8s} inv={inv!s:5s}: E_-1>1: {(Em1 > 1 + tol).sum():6d}  E_1>1: {(E1 > 1 + tol).sum():6d}  both<1: {((E1 < 1 - tol) & (Em1 < 1 - tol)).sum():6d}  both=1: {((abs(E1 - 1) <= tol) & (abs(Em1 - 1) <= tol)).sum():4d}')

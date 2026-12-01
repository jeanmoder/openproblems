"""Independent second method for the spectral reading: no eigenvalues.
sum_{k>=2} 1/rho_k(L_alpha) = tr( (L_alpha + J/n)^(-1) ) - 1   (rank-one shift moves the eigenvalue 0 to 1, Brauer),
computed with batched LU inverses. Records all violators and the smallest |relative margin| among non-regular graphs.
usage: exhaust2.py n [start step]"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import sys, json, time, warnings
import numpy as np
warnings.filterwarnings('ignore')
from g6util import *

n = int(sys.argv[1]); start = int(sys.argv[2]) if len(sys.argv) > 2 else 0; step = int(sys.argv[3]) if len(sys.argv) > 3 else 1
t0 = time.time()
tol = 1e-7
st = dict(n=n, connected=0, regular=0, viol1=0, viol2=0, viol_any=0, viol_both=0, min_abs_rel_margin_nonregular=1e9, max_resid=0.0)
viol = []
eye = np.eye(n)[None]; Jn = np.ones((n, n))[None] / n
for lines, A8 in iter_blocks(n, block=50000, start=start, step=step):
    mask = connected_mask(A8); idx = np.nonzero(mask)[0]
    if len(idx) == 0: continue
    A = A8[idx].astype(np.float64); k = A.sum(axis=2)
    st['connected'] += len(idx)
    R = {}
    for alpha in (1, 0, -1):
        C = A * (k[:, :, None] / k[:, None, :]) ** alpha
        La = C.sum(axis=2)[:, :, None] * eye - C
        X = np.linalg.inv(La + Jn)
        st['max_resid'] = max(st['max_resid'], float(np.abs(np.matmul(X, La + Jn) - eye).max()))
        R[alpha] = n * (np.trace(X, axis1=1, axis2=2) - 1.0)
    reg = k.max(axis=1) == k.min(axis=1)
    st['regular'] += int(reg.sum())
    rel1 = (R[0] - R[1]) / R[0]      # >0: first inequality R_1 >= R_0 fails
    rel2 = (R[-1] - R[0]) / R[0]     # >0: second inequality R_0 >= R_-1 fails
    v1 = rel1 > tol; v2 = rel2 > tol
    st['viol1'] += int(v1.sum()); st['viol2'] += int(v2.sum()); st['viol_any'] += int((v1 | v2).sum()); st['viol_both'] += int((v1 & v2).sum())
    nr = ~reg
    if nr.any():
        st['min_abs_rel_margin_nonregular'] = min(st['min_abs_rel_margin_nonregular'], float(np.minimum(np.abs(rel1[nr]), np.abs(rel2[nr])).min()))
    for j in np.nonzero(v1 | v2)[0]:
        viol.append(dict(g6=lines[idx[j]].decode(), R1=float(R[1][j]), R0=float(R[0][j]), Rm1=float(R[-1][j]), v1=bool(v1[j]), v2=bool(v2[j])))
st['seconds'] = round(time.time() - t0, 1); st['tol_relative'] = tol
json.dump(dict(stats=st, violators=viol), open(os.path.join(HERE, f'm2_n{n}_{start}.json'), 'w'))
print(json.dumps(st))

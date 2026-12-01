"""Exhaustive test of Conjecture 4.13 (Estrada-Mugnolo) on all connected graphs of order n.
usage: exhaust.py n [start step]   -> writes out_n{n}_{start}.json next to this script
Both readings: spectral (Lemma 4.6) and Moore-Penrose (Lemma 4.2/Def 4.5)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import sys, json, time, warnings
import numpy as np
warnings.filterwarnings('ignore')
from g6util import *

def batch_R(A):
    """A: (N,n,n) float64 adjacency of connected graphs. Returns dict of R arrays."""
    N, n, _ = A.shape
    k = A.sum(axis=2)                       # (N,n)
    out = {}
    eye = np.eye(n)[None]
    L0 = k[:, :, None] * eye - A
    ev0 = np.linalg.eigvalsh(L0)
    out['spec0'] = n * (1.0 / ev0[:, 1:]).sum(axis=1)
    for alpha, name in ((1, '1'), (-1, 'm1')):
        ratio = (k[:, :, None] / k[:, None, :]) ** alpha     # (k_v/k_w)^alpha
        C = A * ratio
        xi = C.sum(axis=2)
        S = xi[:, :, None] * eye - A            # symmetric, similar to L_alpha
        ev = np.linalg.eigvalsh(S)
        out['spec' + name] = n * (1.0 / ev[:, 1:]).sum(axis=1)
        out['minev' + name] = ev[:, 1]
        La = xi[:, :, None] * eye - C           # the non-symmetric hubs-biased Laplacian
        P = np.linalg.pinv(La, rcond=1e-10)
        tr = np.trace(P, axis1=1, axis2=2)
        out['mp' + name] = n * tr - P.sum(axis=(1, 2))
    return out

def main():
    n = int(sys.argv[1])
    start = int(sys.argv[2]) if len(sys.argv) > 2 else 0
    step = int(sys.argv[3]) if len(sys.argv) > 3 else 1
    tol = 1e-7
    t0 = time.time()
    stats = dict(n=n, graphs=0, connected=0, regular=0,
                 spec_viol_1=0, spec_viol_2=0, mp_viol_1=0, mp_viol_2=0,
                 spec_viol_any=0, mp_viol_any=0, both_ineq_fail_spec=0, both_ineq_fail_mp=0,
                 nonregular_equalities_spec=0, nonregular_equalities_mp=0)
    worst = dict(spec1=(0, None), spec2=(0, None), mp1=(0, None), mp2=(0, None))
    examples = []
    for lines, A8 in iter_blocks(n, block=50000, start=start, step=step):
        stats['graphs'] += len(lines)
        mask = connected_mask(A8)
        idx = np.nonzero(mask)[0]
        A = A8[idx].astype(np.float64)
        stats['connected'] += len(idx)
        if len(idx) == 0: continue
        R = batch_R(A)
        k = A.sum(axis=2)
        reg = (k.max(axis=1) == k.min(axis=1))
        stats['regular'] += int(reg.sum())
        d = {
            'spec1': R['spec0'] - R['spec1'],   # >0 (beyond tol) means R1 < R0: violation of first inequality
            'spec2': R['specm1'] - R['spec0'],  # >0 means R-1 > R0: violation of second inequality
            'mp1': R['spec0'] - R['mp1'],
            'mp2': R['mpm1'] - R['spec0'],
        }
        rel = {key: val / R['spec0'] for key, val in d.items()}
        v = {key: rel[key] > tol for key in rel}
        stats['spec_viol_1'] += int(v['spec1'].sum()); stats['spec_viol_2'] += int(v['spec2'].sum())
        stats['mp_viol_1'] += int(v['mp1'].sum()); stats['mp_viol_2'] += int(v['mp2'].sum())
        stats['spec_viol_any'] += int((v['spec1'] | v['spec2']).sum()); stats['mp_viol_any'] += int((v['mp1'] | v['mp2']).sum())
        stats['both_ineq_fail_spec'] += int((v['spec1'] & v['spec2']).sum()); stats['both_ineq_fail_mp'] += int((v['mp1'] & v['mp2']).sum())
        # equality case: nonregular graphs with |difference| tiny
        eq_spec = (~reg) & ((np.abs(rel['spec1']) <= tol) | (np.abs(rel['spec2']) <= tol))
        eq_mp = (~reg) & ((np.abs(rel['mp1']) <= tol) | (np.abs(rel['mp2']) <= tol))
        stats['nonregular_equalities_spec'] += int(eq_spec.sum()); stats['nonregular_equalities_mp'] += int(eq_mp.sum())
        for key in worst:
            j = int(np.argmax(rel[key]))
            if rel[key][j] > worst[key][0]:
                worst[key] = (float(rel[key][j]), lines[idx[j]].decode())
        anyv = v['spec1'] | v['spec2'] | v['mp1'] | v['mp2'] | eq_spec | eq_mp
        for j in np.nonzero(anyv)[0]:
            if len(examples) < 20000:
                examples.append(dict(g6=lines[idx[j]].decode(), m=int(A[j].sum() // 2),
                                     R1=float(R['spec1'][j]), R0=float(R['spec0'][j]), Rm1=float(R['specm1'][j]),
                                     R1mp=float(R['mp1'][j]), Rm1mp=float(R['mpm1'][j])))
    stats['seconds'] = round(time.time() - t0, 1)
    stats['tol_relative'] = tol
    json.dump(dict(stats=stats, worst=worst, examples=examples), open(os.path.join(HERE, f'out_n{n}_{start}.json'), 'w'))
    print(json.dumps(stats)); print(worst)

main()

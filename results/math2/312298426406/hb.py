"""Hubs-biased Kirchhoff indices (Estrada & Mugnolo, arXiv:2101.07103).
L_alpha = Xi_alpha - K^alpha A K^-alpha, c_alpha(v,w)=(k_v/k_w)^alpha.
Two readings of R_alpha:
  'spec': R_alpha = n * sum_{k>=2} 1/rho_k  (Lemma 4.6; rho = eigenvalues of L_alpha, real)
  'mp'  : R_alpha = sum_{v<w} [L+_vv + L+_ww - L+_vw - L+_wv], L+ = Moore-Penrose pseudoinverse (Lemma 4.2 + Def 4.5)
"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import numpy as np

def L_alpha(A, alpha):
    A = np.asarray(A, dtype=float)
    k = A.sum(axis=1)
    C = A * (k[:, None] / k[None, :]) ** alpha   # c_alpha(v,w) on edges
    return np.diag(C.sum(axis=1)) - C

def S_alpha(A, alpha):
    """symmetric matrix Xi_alpha - A, similar to L_alpha"""
    A = np.asarray(A, dtype=float)
    k = A.sum(axis=1)
    C = A * (k[:, None] / k[None, :]) ** alpha
    return np.diag(C.sum(axis=1)) - A

def R_spec(A, alpha):
    n = len(A)
    ev = np.linalg.eigvalsh(S_alpha(A, alpha))
    return n * np.sum(1.0 / ev[1:])

def R_mp(A, alpha):
    n = len(A)
    P = np.linalg.pinv(L_alpha(A, alpha))
    d = np.diag(P)
    Om = d[:, None] + d[None, :] - P - P.T
    return np.triu(Om, 1).sum()

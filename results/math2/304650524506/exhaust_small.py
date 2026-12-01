"""Exhaustive check of Frederickson's Conjecture 1 for ALL labeled loopless digraphs with n = 2..5 vertices
(and at least one arc): H(Gamma) <= H(DC_n), plus the exact coefficient domination used in the proof."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import sys, json, itertools, time
import numpy as np
from math import comb, log, factorial
from vn import *

def all_digraphs(n, chunk=1 << 18):
    pairs = [(i, j) for i in range(n) for j in range(n) if i != j]
    m = len(pairs)
    I = np.array([p[0] for p in pairs]); Jx = np.array([p[1] for p in pairs])
    for start in range(1, 1 << m, chunk):
        codes = np.arange(start, min(start + chunk, 1 << m), dtype=np.int64)
        bits = (codes[:, None] >> np.arange(m)[None, :]) & 1
        A = np.zeros((len(codes), n, n), dtype=np.int64)
        A[:, I, Jx] = bits
        yield codes, A

out = {}
for n in range(2, 6):
    t0 = time.time()
    Hc = float(H_eig(dicycle(n)[None])[0])
    Hc2 = H_dicycle_exact_series(n)
    best = -1; nmax = 0; second = -1; total = 0; viol = 0; dom_viol = 0; eq_all = 0
    target = np.array([comb(n, k) for k in range(n + 1)], dtype=object)
    for codes, A in all_digraphs(n):
        total += len(A)
        H = H_eig(A)
        viol += int((H > Hc + 1e-9).sum())
        ismax = np.abs(H - Hc) <= 1e-9
        nmax += int(ismax.sum())
        if (~ismax).any():
            second = max(second, float(H[~ismax].max()))
        best = max(best, float(H.max()))
        # exact: f_k * n^(n-k) <= C(n,k) * g^(n-k) for k = 1..n ; f_0 = 0
        f = forest_coeffs(A)
        g = A.sum(axis=(1, 2))
        assert (f[:, 0] == 0).all() and (f >= 0).all()
        alleq = np.ones(len(A), dtype=bool)
        for k in range(1, n + 1):
            lhs = f[:, k] * n ** (n - k)
            rhs = comb(n, k) * g ** (n - k)
            dom_viol += int((lhs > rhs).sum())
            alleq &= (lhs == rhs)
        eq_all += int(alleq.sum())
        # digraphs attaining max entropy must be exactly those with equality in all coefficients
        assert (alleq == ismax).all()
    out[n] = dict(labeled_digraphs_with_an_arc=total, H_DCn_bits=Hc, H_DCn_bits_series=Hc2, two_pow_H_DCn=2 ** Hc,
                  max_H=best, violations=viol, n_maximisers_labeled=nmax, expected_labeled_directed_hamilton_cycles=factorial(n - 1) if n >= 3 else None,
                  second_best_H=second, gap_bits=Hc - second, coefficient_domination_violations=dom_viol,
                  digraphs_with_equality_in_all_coefficients=eq_all, seconds=round(time.time() - t0, 1))
    print(n, out[n], flush=True)
json.dump(out, open(os.path.join(HERE, 'exhaust_small.json'), 'w'), indent=1)

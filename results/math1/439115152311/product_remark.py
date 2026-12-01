#!/usr/bin/env python3
"""Side remark: the conjugacy class graph of S_n x S_m (classes C x D, size
|C||D|, non-central unless C = D = {e}) is NOT always complete for n, m >= 5.
Prints, for 5 <= n <= m <= 12, the number of vertices and of missing edges,
and a pair of non-adjacent classes when there is one."""
import warnings
from math import gcd

warnings.filterwarnings('ignore')
import conj  # noqa: E402

for n in range(5, 13):
    cn = {lam: conj.class_size(lam) for lam in conj.partitions(n)}
    for m in range(n, 13):
        cm = {lam: conj.class_size(lam) for lam in conj.partitions(m)}
        verts = [(a, b, cn[a] * cm[b]) for a in cn for b in cm if cn[a] * cm[b] > 1]
        missing = 0
        example = None
        for i in range(len(verts)):
            for j in range(i):
                if gcd(verts[i][2], verts[j][2]) == 1:
                    missing += 1
                    if example is None:
                        example = (verts[j], verts[i])
        print(f'S_{n} x S_{m}: vertices {len(verts)}, non-adjacent pairs {missing}',
              '' if example is None else f'e.g. sizes {example[0][2]} and {example[1][2]}')

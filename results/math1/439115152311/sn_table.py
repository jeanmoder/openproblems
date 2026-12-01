#!/usr/bin/env python3
"""Table of the conjugacy class graph of S_n: number of vertices, edges,
completeness, planarity (networkx, n <= 16), number of even / odd classes.
usage: sn_table.py NMAX out.csv"""
import csv
import sys
import warnings
from math import gcd

warnings.filterwarnings('ignore')
import conj  # noqa: E402

nmax = int(sys.argv[1])
with open(sys.argv[2], 'w', newline='') as fh:
    w = csv.writer(fh)
    w.writerow(['n', 'vertices', 'edges', 'max_edges', 'complete', 'planar',
                'even_classes', 'odd_classes', 'witness_sizes'])
    for n in range(1, nmax + 1):
        cl = conj.sn_noncentral_classes(n)
        sizes = list(cl.values())
        v = len(sizes)
        e = 0
        for i in range(v):
            si = sizes[i]
            for j in range(i):
                if gcd(si, sizes[j]) > 1:
                    e += 1
        planar = ''
        if n <= 16:
            planar = conj.is_planar(conj.class_graph(sizes))
        wit = ''
        if n >= 5:
            wit = ' '.join(str(cl[t]) for t in conj.witness_types(n))
        even = sum(1 for s in sizes if s % 2 == 0)
        w.writerow([n, v, e, v * (v - 1) // 2, e == v * (v - 1) // 2, planar,
                    even, v - even, wit])
        print(n, v, e, e == v * (v - 1) // 2, planar, flush=True)

#!/usr/bin/env python3
"""One-off cross-check, independent of the Pell enumeration: test every pair
2 <= y <= z <= ZMAX directly (numpy, exact 64-bit integer verification) and
compare with the stored list.   usage: brute_pairs_numpy.py [ZMAX<=40000]"""
import csv
import gzip
import os
import sys

import numpy as np

ZMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 40000
assert ZMAX <= 40000          # keeps 3*x*x below 2^64
z = np.arange(2, ZMAX + 1, dtype=np.uint64)
Pz = z * (np.uint64(3) * z - np.uint64(1)) // np.uint64(2)
found = []
for y in range(2, ZMAX + 1):
    Py = np.uint64(y * (3 * y - 1) // 2)
    seg = Pz[y - 2:]
    N = Py * seg                                   # exact: < 2^63
    xc = np.rint((1.0 + np.sqrt(24.0 * N.astype(np.float64) + 1.0)) / 6.0).astype(np.uint64)
    ok = xc * (np.uint64(3) * xc - np.uint64(1)) == np.uint64(2) * N     # exact in uint64
    for i in np.nonzero(ok)[0]:
        found.append((int(xc[i]), y, y + int(i)))
found.sort()
here = os.path.dirname(os.path.abspath(__file__))
stored = []
with gzip.open(os.path.join(here, 'all_triples_y_le_1e6_z_le_1e40.csv.gz'), 'rt') as fh:
    rd = csv.reader(fh)
    next(rd)
    for x, y, zz in rd:
        if int(zz) <= ZMAX:
            stored.append((int(x), int(y), int(zz)))
stored.sort()
print('pairs tested:', (ZMAX - 1) * ZMAX // 2, '| pentagonal products found:', len(found),
      '| equal to stored list:', found == stored,
      '| x values distinct:', len({r[0] for r in found}) == len(found))
sys.exit(0 if found == stored and len({r[0] for r in found}) == len(found) else 1)

import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sys, warnings, json
import numpy as np, networkx as nx
warnings.filterwarnings('ignore')
from hb import R_spec, R_mp
def rr(G):
    A = nx.to_numpy_array(G)
    return [R_spec(A, a) for a in (1, 0, -1)] + [R_mp(A, 1), R_mp(A, -1)]
print('barbell B(a,b): two K_a joined by a path with b interior vertices; entries: (1st fails?, 2nd fails?) spectral reading')
for a in (3, 4, 5, 6, 8):
    row = []
    for b in range(0, 21):
        r1, r0, rm, m1, mm = rr(nx.barbell_graph(a, b))
        row.append(('1' if r1 < r0 * (1 - 1e-9) else '.') + ('2' if rm > r0 * (1 + 1e-9) else '.'))
    print('a=%d' % a, ' '.join(row))
print()
print('B(3,b) for large b: ratio R-1/R0 and R1/R0')
for b in (3, 5, 10, 20, 50, 100, 200, 400):
    r1, r0, rm, m1, mm = rr(nx.barbell_graph(3, b))
    print(b, 6 + b, 'R1/R0=%.6f  R-1/R0=%.6f   | MP: %.6f %.6f' % (r1 / r0, rm / r0, m1 / r0, mm / r0))
print('B(a,2) growing a:')
for a in (4, 6, 8, 12, 16, 24, 32, 48, 64):
    r1, r0, rm, m1, mm = rr(nx.barbell_graph(a, 2))
    print(a, 2 * a + 2, 'R1/R0=%.6f  R-1/R0=%.6f   | MP: %.6f %.6f' % (r1 / r0, rm / r0, m1 / r0, mm / r0))
print('B(a,a) growing a:')
for a in (4, 6, 8, 12, 16, 24, 32):
    r1, r0, rm, m1, mm = rr(nx.barbell_graph(a, a))
    print(a, 3 * a, 'R1/R0=%.6f  R-1/R0=%.6f   | MP: %.6f %.6f' % (r1 / r0, rm / r0, m1 / r0, mm / r0))

"""Constructions of some strongly regular graphs of even order (adjacency as numpy 0/1 arrays), from first principles."""
import itertools
import numpy as np

def srg_params(A):
    """return (n,k,lam,mu) if A is the adjacency matrix of a strongly regular graph, else None."""
    A = np.asarray(A, dtype=np.int64); n = len(A)
    if not ((A == A.T).all() and (np.diag(A) == 0).all() and set(np.unique(A)) <= {0, 1}): return None
    deg = A.sum(axis=1)
    if deg.min() != deg.max(): return None
    k = int(deg[0]); A2 = A @ A
    off = ~np.eye(n, dtype=bool)
    lam = set(A2[(A == 1) & off].tolist()); mu = set(A2[(A == 0) & off].tolist())
    if len(lam) != 1 or len(mu) != 1: return None
    return (n, k, lam.pop(), mu.pop())

def complement(A):
    A = np.asarray(A, dtype=np.int64); n = len(A)
    return 1 - A - np.eye(n, dtype=np.int64)

# ---- GF(4) = {0,1,w,w^2} coded 0,1,2,3 ; addition = xor ; multiplication table
GF4_MUL = [[0, 0, 0, 0], [0, 1, 2, 3], [0, 2, 3, 1], [0, 3, 1, 2]]
def gq53():
    """collinearity graph of GQ(5,3) (dual of T2*(O)): vertices = the 96 lines of AG(3,4) whose direction lies in a
    hyperoval of the plane at infinity; two lines adjacent iff they meet.  SRG(96,20,4,4)."""
    hyperoval = [(1, 0, 0), (1, 1, 1), (1, 2, 3), (1, 3, 2), (0, 0, 1), (0, 1, 0)]     # conic (1,t,t^2), (0,0,1) and nucleus (0,1,0)
    pts = list(itertools.product(range(4), repeat=3))
    lines = set()
    for d in hyperoval:
        for p in pts:
            L = frozenset(tuple(p[i] ^ GF4_MUL[t][d[i]] for i in range(3)) for t in range(4))
            lines.add(L)
    lines = sorted(lines, key=sorted)
    assert len(lines) == 96 and all(len(L) == 4 for L in lines)
    n = len(lines); A = np.zeros((n, n), dtype=np.int64)
    for i in range(n):
        for j in range(i):
            if lines[i] & lines[j]: A[i, j] = A[j, i] = 1
    return A

def symplectic(q=5):
    """points of PG(3,q), adjacent iff distinct and perpendicular for x1y2-x2y1+x3y4-x4y3.  q=5: SRG(156,30,4,6)."""
    pts = []
    for v in itertools.product(range(q), repeat=4):
        nz = [x for x in v if x]
        if nz and nz[0] == 1 and v[[i for i, x in enumerate(v) if x][0]] == 1: pts.append(v)
    n = len(pts); A = np.zeros((n, n), dtype=np.int64)
    for i in range(n):
        x = pts[i]
        for j in range(i):
            y = pts[j]
            if (x[0] * y[1] - x[1] * y[0] + x[2] * y[3] - x[3] * y[2]) % q == 0: A[i, j] = A[j, i] = 1
    return A

def bose_sts(t=3):
    """Bose construction of a Steiner triple system of order v = 6t+3 on Z_{2t+1} x Z_3; returns the blocks."""
    m = 2 * t + 1; half = (m + 1) // 2                      # x o y = (x+y)/2 in Z_m
    blocks = [frozenset((x, i) for i in range(3)) for x in range(m)]
    for i in range(3):
        for x in range(m):
            for y in range(x + 1, m):
                blocks.append(frozenset([(x, i), (y, i), (((x + y) * half) % m, (i + 1) % 3)]))
    return blocks

def block_graph(blocks):
    n = len(blocks); A = np.zeros((n, n), dtype=np.int64)
    for i in range(n):
        for j in range(i):
            if blocks[i] & blocks[j]: A[i, j] = A[j, i] = 1
    return A

def is_sts(blocks, v):
    pairs = set()
    for b in blocks:
        if len(b) != 3: return False
        for p in itertools.combinations(sorted(b), 2):
            if p in pairs: return False
            pairs.add(p)
    return len(pairs) == v * (v - 1) // 2

def nonsingular_points_graph(m=4, elliptic=False, orthogonal=True):
    """vectors x of F_2^(2m) with Q(x)=1 for a nondegenerate quadratic form Q (hyperbolic: sum x_{2i-1}x_{2i};
    elliptic: the same plus x_{2m-1}^2 + x_{2m}^2); x ~ y iff B(x,y)=0 (orthogonal=True) or B(x,y)=1."""
    d = 2 * m
    def Q(x):
        s = 0
        for i in range(m): s ^= x[2 * i] & x[2 * i + 1]
        if elliptic: s ^= x[d - 2] ^ x[d - 1]
        return s
    V = [x for x in itertools.product((0, 1), repeat=d) if Q(x) == 1]
    n = len(V); A = np.zeros((n, n), dtype=np.int64)
    for i in range(n):
        for j in range(i):
            z = tuple(a ^ b for a, b in zip(V[i], V[j]))
            B = Q(z) ^ 1 ^ 1                       # B(x,y) = Q(x+y)+Q(x)+Q(y) = Q(x+y) since Q(x)=Q(y)=1
            if (B == 0) == orthogonal: A[i, j] = A[j, i] = 1
    return A

def catalogue():
    out = {}
    A = gq53(); out['GQ(5,3) collinearity graph'] = A; out['complement of GQ(5,3) graph'] = complement(A)
    A = symplectic(5); out['Sp(4,5) polar graph'] = A; out['complement of Sp(4,5) graph'] = complement(A)
    blocks = bose_sts(3); assert is_sts(blocks, 21)
    A = block_graph(blocks); out['block graph of the Bose STS(21)'] = A; out['complement of the STS(21) block graph'] = complement(A)
    A = nonsingular_points_graph(4, False, True); out['NO+(8,2), orthogonal'] = A; out['NO+(8,2), non-orthogonal'] = complement(A)
    A = nonsingular_points_graph(4, True, True); out['NO-(8,2), orthogonal'] = A; out['NO-(8,2), non-orthogonal'] = complement(A)
    return out

if __name__ == '__main__':
    for name, A in catalogue().items():
        print(name, srg_params(A))

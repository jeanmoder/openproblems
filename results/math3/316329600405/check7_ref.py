"""Third, pure-python confirmation (no numpy) for the 22 seven-vertex tournaments R with inv(R) = 3:
inv(C3 -> R) >= 4, i.e. no assignment of vectors in F_2^3 to the 10 vertices of C3 -> R makes it acyclic.

Method (different from min_order.py): a decycling family of size 3 is an assignment v -> x_v in F_2^3
(membership vector); the arc uv is reversed iff <x_u, x_v> = 1.  Backtracking over the vertices of R
enumerates all assignments that make R transitive; for each one, every triple of vectors for the three
vertices of C3 is tried, and the 10-vertex result is tested for acyclicity (distinct out-degrees).
The tournaments are read from min_order.json (upper-triangle codes)."""
import json, time

PAR = [bin(i).count("1") & 1 for i in range(8)]


def decode(code, n):
    adj = [[0] * n for _ in range(n)]
    t = 0
    for i in range(n):
        for j in range(i + 1, n):
            if code >> t & 1:
                adj[i][j] = 1
            else:
                adj[j][i] = 1
            t += 1
    return adj


def is_transitive(adj, verts):
    return sorted(sum(adj[u][v] for v in verts) for u in verts) == list(range(len(verts)))


def families(adj, n):
    """all x in (F_2^3)^n such that reversing the arcs with <x_u,x_v> = 1 makes the tournament transitive"""
    x = [0] * n
    out = []

    def cur(u, v):                      # arc u -> v after inversion?
        return adj[u][v] ^ PAR[x[u] & x[v]]

    def rec(i):
        if i == n:
            out.append(tuple(x))
            return
        for val in range(8):
            x[i] = val
            degs = sorted(sum(cur(u, v) for v in range(i + 1) if v != u) for u in range(i + 1))
            if degs == list(range(i + 1)):
                rec(i + 1)
        x[i] = 0

    rec(0)
    return out


codes = json.load(open("min_order.json"))["codes_n7"]
t0 = time.time()
all_ok = True
for c in codes:
    R = decode(c, 7)
    n = 7
    # 10-vertex dijoin: vertices 0,1,2 = C3 (0->1->2->0), 3..9 = R
    D = [[0] * 10 for _ in range(10)]
    D[0][1] = D[1][2] = D[2][0] = 1
    for u in range(3):
        for v in range(3, 10):
            D[u][v] = 1
    for u in range(7):
        for v in range(7):
            D[3 + u][3 + v] = R[u][v]
    fams = families(R, 7)
    ext = 0
    for x in fams:
        for a in range(8):
            for b in range(8):
                for cc in range(8):
                    vec = (a, b, cc) + x
                    degs = set()
                    ok = True
                    for u in range(10):
                        d = 0
                        for v in range(10):
                            if v != u and (D[u][v] ^ PAR[vec[u] & vec[v]]):
                                d += 1
                        if d in degs:
                            ok = False
                            break
                        degs.add(d)
                    if ok:
                        ext += 1
    two = [x for x in fams if all(v < 4 for v in x)]          # families using only the first two sets
    good = len(fams) > 0 and ext == 0 and len(two) == 0
    all_ok = all_ok and good
    print("code %d: decycling assignments in F_2^3: %d (none inside F_2^2: %s); extensions to C3 -> R: %d   %.0fs"
          % (c, len(fams), len(two) == 0, ext, time.time() - t0), flush=True)
print("all 22 tournaments: inv(R) = 3 and inv(C3 -> R) >= 4:", all_ok)
raise SystemExit(0 if all_ok else 1)

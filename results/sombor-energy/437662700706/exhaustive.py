"""Exhaustive check, on McKay's catalogue of all graphs with 2..10 vertices, of three conjectures of the form
"no graph has integer-valued X energy":
  sombor      S_uv = sqrt(d_u^2 + d_v^2)                      Ghanbari 2022, Conjecture 3.8
  elliptic    S_uv = (d_u + d_v) sqrt(d_u^2 + d_v^2)          Alikhani, Ghanbari, Dehghanizadeh 2024, Conjecture 3.9
  diminished  S_uv = sqrt(d_u^2 + d_v^2) / (d_u + d_v)        Movahedi 2025, Conjecture 5.1
Usage: python exhaustive.py <dir with graphN.g6 / graph10.g6.gz> [nmax] [kind]

For every graph with at least one edge it builds the weighted matrix (uv an edge), computes its eigenvalues in
double precision, and records the distance of the energy (sum of |eigenvalues|) to the nearest integer.
Anything closer than 1e-6 is recomputed with 60-digit arithmetic (mpmath).
It also records, as a control that the detector works, how many graphs have integer ADJACENCY energy.
"""
import sys, gzip, json, time, math
import numpy as np

def reader(path, n, chunk=40000):
    nb = (n * (n - 1) // 2 + 5) // 6          # payload bytes
    rec = 1 + nb + 1                           # size byte + payload + newline
    op = gzip.open if path.endswith('.gz') else open
    with op(path, 'rb') as f:
        while True:
            buf = f.read(rec * chunk)
            if not buf: break
            a = np.frombuffer(buf, dtype=np.uint8).reshape(-1, rec)
            assert (a[:, 0] == n + 63).all() and (a[:, -1] == 10).all()
            yield a[:, 1:1 + nb] - 63

def decode(pay, n):
    N = pay.shape[0]
    bits = ((pay[:, :, None] >> np.arange(5, -1, -1)[None, None, :]) & 1).reshape(N, -1)[:, :n * (n - 1) // 2]
    A = np.zeros((N, n, n), dtype=np.float64)
    k = 0
    for j in range(1, n):
        for i in range(j):
            A[:, i, j] = bits[:, k]; A[:, j, i] = bits[:, k]; k += 1
    return A

KIND = 'sombor'

def sombor(A):
    d = A.sum(axis=2); a = d[:, :, None]; b = d[:, None, :]
    r = np.sqrt(a ** 2 + b ** 2)
    if KIND == 'elliptic': r = (a + b) * r
    if KIND == 'diminished': r = r / np.maximum(a + b, 1)
    return A * r

def to_g6(A):
    n = A.shape[0]; bits = []
    for j in range(1, n):
        for i in range(j): bits.append(int(A[i, j]))
    while len(bits) % 6: bits.append(0)
    return chr(n + 63) + ''.join(chr(63 + int(''.join(map(str, bits[i:i + 6])), 2)) for i in range(0, len(bits), 6))

def hp_energy(A, dps=60):
    import mpmath as mp
    mp.mp.dps = dps
    n = A.shape[0]; d = [int(x) for x in A.sum(axis=1)]
    M = mp.matrix(n, n)
    for i in range(n):
        for j in range(n):
            if A[i, j]:
                w = mp.sqrt(d[i] ** 2 + d[j] ** 2)
                if KIND == 'elliptic': w = (d[i] + d[j]) * w
                if KIND == 'diminished': w = w / (d[i] + d[j])
                M[i, j] = w
    ev = mp.eigsy(M, eigvals_only=True)
    return sum(abs(x) for x in ev)

def main():
    global KIND
    d = sys.argv[1]; nmax = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    KIND = sys.argv[3] if len(sys.argv) > 3 else 'sombor'
    assert KIND in ('sombor', 'elliptic', 'diminished')
    out = {'per_n': {}, 'near': []}
    t0 = time.time()
    for n in range(2, nmax + 1):
        path = f'{d}/graph{n}.g6' + ('.gz' if n == 10 else '')
        tot = edged = 0; mind = 1.0; minrec = None; adj_int = 0; near = []; maxerr = 0.0
        for pay in reader(path, n):
            A = decode(pay, n); tot += len(A)
            has = A.sum(axis=(1, 2)) > 0
            A = A[has]; edged += len(A)
            if not len(A): continue
            ev = np.linalg.eigvalsh(sombor(A))
            maxerr = max(maxerr, float(np.abs(ev.sum(axis=1)).max()))       # trace is 0: a floating-error gauge
            E = np.abs(ev).sum(axis=1)
            dist = np.abs(E - np.rint(E))
            i = int(dist.argmin())
            if dist[i] < mind: mind = float(dist[i]); minrec = (to_g6(A[i]), float(E[i]))
            for j in np.nonzero(dist < 1e-6)[0]: near.append((to_g6(A[j]), float(E[j])))
            Ea = np.abs(np.linalg.eigvalsh(A)).sum(axis=1)
            adj_int += int((np.abs(Ea - np.rint(Ea)) < 1e-9).sum())
        rec = {'graphs': tot, 'with_edges': edged, 'min_dist_to_integer': mind, 'closest': minrec,
               'n_within_1e-6': len(near), 'adjacency_energy_integer_count': adj_int, 'max_abs_trace': maxerr}
        if near:
            import networkx as nx
            chk = []
            for g6, E in near:
                A = nx.to_numpy_array(nx.from_graph6_bytes(g6.encode()))
                Eh = hp_energy(A)
                chk.append({'g6': g6, 'E_double': E, 'E_60digits': str(Eh)[:40], 'dist_60digits': float(abs(Eh - round(Eh)))})
            rec['near_recheck'] = chk; out['near'] += chk
        out['per_n'][n] = rec
        print(n, json.dumps(rec), f'{time.time() - t0:.0f}s', flush=True)
    out['kind'] = KIND
    json.dump(out, open(f'exhaustive_{KIND}.json', 'w'), indent=1)

if __name__ == '__main__':
    main()

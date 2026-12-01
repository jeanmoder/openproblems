"""Fast vectorised graph6 reading for fixed small n (n<=62)."""
import gzip, numpy as np

import os
# McKay's catalogue of all graphs on 2..10 vertices (graph{n}.g6, graph10.g6.gz); override with the environment variable G6DIR
G6DIR = os.environ.get('G6DIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '.g6'))

def g6path(n):
    return f'{G6DIR}/graph{n}.g6' if n < 10 else f'{G6DIR}/graph10.g6.gz'

def _open(n):
    p = g6path(n)
    return gzip.open(p, 'rb') if p.endswith('.gz') else open(p, 'rb')

def tri_index(n):
    I, J = [], []
    for j in range(1, n):
        for i in range(j):
            I.append(i); J.append(j)
    return np.array(I), np.array(J)

def decode_block(lines, n):
    """lines: list of bytes (no newline), all for the same n. Returns (N,n,n) uint8 adjacency."""
    L = len(lines[0])
    arr = np.frombuffer(b''.join(lines), dtype=np.uint8).reshape(len(lines), L)
    assert (arr[:, 0] == n + 63).all()
    body = arr[:, 1:] - 63
    bits = ((body[:, :, None] >> np.arange(5, -1, -1)[None, None, :]) & 1).reshape(len(lines), -1)
    m = n * (n - 1) // 2
    bits = bits[:, :m]
    I, J = tri_index(n)
    A = np.zeros((len(lines), n, n), dtype=np.uint8)
    A[:, I, J] = bits
    A[:, J, I] = bits
    return A

def iter_blocks(n, block=100000, start=0, stop=None, step=1):
    """Yield (list_of_g6_bytes, A) blocks for all graphs of order n. Optionally only blocks with index % step == start (for parallel splits)."""
    with _open(n) as f:
        buf = []; bi = 0
        for line in f:
            line = line.rstrip(b'\n')
            if not line: continue
            buf.append(line)
            if len(buf) == block:
                if bi % step == start:
                    yield buf, decode_block(buf, n)
                buf = []; bi += 1
        if buf and bi % step == start:
            yield buf, decode_block(buf, n)

def connected_mask(A):
    """A: (N,n,n) 0/1. Boolean mask of connected graphs (reachability by repeated squaring)."""
    N, n, _ = A.shape
    R = (A.astype(np.float32) + np.eye(n, dtype=np.float32)[None]) > 0
    R = R.astype(np.float32)
    s = 1
    while s < n - 1:
        R = (np.matmul(R, R) > 0).astype(np.float32)
        s *= 2
    return R.min(axis=(1, 2)) > 0

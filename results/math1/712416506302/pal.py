#!/usr/bin/env python3
"""Palindromic weight W_m of the recurrence
        a(n) = -a(n-1) + a(n-2) + a(n-3)   (mod m)
(M. T. Pudelko, "The Palindromic Nature of Prime Numbers", Zenodo
10.5281/zenodo.18248528, Definitions 1-4 and Conjecture 1).

Two independent implementations:

  weight_by_definition(m)  -- walks every cycle, writes down its value
        sequence (x_0..x_{L-1}) and applies Definition 3 literally:
        palindromic  <=>  exists j with x_i = x_{(j-i) mod L} for all i.
        Pure Python, used for small m.

  weight_fast(m) -- numpy; labels the orbits of the state map
        F(a0,a1,a2) = (a1,a2,-a2+a1+a0) by pointer doubling and tests whether
        the state of the reversed sequence, (a0, a_{-1}, a_{-2}), lies on the
        same orbit.

Both return exact integers: (number of states on palindromic cycles,
number of palindromic cycles, {cycle length: number of cycles} for all
cycles, {cycle length: number} for the palindromic ones).
"""
import sys
from collections import Counter
from fractions import Fraction
from math import gcd

import numpy as np


def is_prime(n):
    if n < 2:
        return False
    i = 2
    while i * i <= n:
        if n % i == 0:
            return False
        i += 1
    return True


def phi(n):
    r, m, p = n, n, 2
    while p * p <= m:
        if m % p == 0:
            while m % p == 0:
                m //= p
            r -= r // p
        p += 1
    if m > 1:
        r -= r // m
    return r


def weight_by_definition(m):
    seen = set()
    pal_states = 0
    pal_cycles = 0
    all_len = Counter()
    pal_len = Counter()
    for a0 in range(m):
        for a1 in range(m):
            for a2 in range(m):
                s = (a0, a1, a2)
                if s in seen:
                    continue
                # walk the orbit of s; record the value sequence
                xs = []
                t = s
                while True:
                    seen.add(t)
                    xs.append(t[0])
                    t = (t[1], t[2], (-t[2] + t[1] + t[0]) % m)
                    if t == s:
                        break
                L = len(xs)
                all_len[L] += 1
                # Definition 3: exists j with x_i = x_{j-i} (indices mod L)
                pal = any(all(xs[i] == xs[(j - i) % L] for i in range(L))
                          for j in range(L))
                if pal:
                    pal_states += L
                    pal_cycles += 1
                    pal_len[L] += 1
    assert len(seen) == m ** 3          # the state map is a bijection
    return pal_states, pal_cycles, dict(all_len), dict(pal_len)


def weight_fast(m):
    n = m ** 3
    idx = np.arange(n, dtype=np.int64)
    a0 = idx // (m * m)
    a1 = (idx // m) % m
    a2 = idx % m
    a3 = (-a2 + a1 + a0) % m
    F = (a1 * m * m + a2 * m + a3).astype(np.int32)
    # the map must be a bijection
    assert np.array_equal(np.sort(F), np.arange(n, dtype=np.int32))
    am1 = (a2 + a1 - a0) % m          # a_{-1} = a_2 + a_1 - a_0
    am2 = (a1 + a0 - am1) % m         # a_{-2} = a_1 + a_0 - a_{-1}
    rev = (a0 * m * m + am1 * m + am2).astype(np.int32)
    del a0, a1, a2, a3, am1, am2, idx
    lab = np.arange(n, dtype=np.int32)
    cur = F.copy()
    steps = 1
    while True:
        new = np.minimum(lab, lab[cur])
        cur = cur[cur]
        steps *= 2
        if steps > 8 * m and np.array_equal(new, lab):
            break
        lab = new
    # sanity: label is constant along orbits
    assert np.array_equal(lab, lab[F])
    sizes = np.bincount(lab, minlength=n)       # orbit size, stored at the label
    pal = lab[rev] == lab
    pal_states = int(pal.sum())
    roots = np.nonzero(sizes)[0]
    all_len = Counter(int(x) for x in sizes[roots])
    pal_roots = roots[pal[roots]]
    pal_len = Counter(int(x) for x in sizes[pal_roots])
    # palindromicity is a property of the whole orbit
    assert pal_states == int(sizes[pal_roots].sum())
    return pal_states, int(pal_roots.size), dict(all_len), dict(pal_len)


def predicted_states_odd(m):
    """Theorem 2 (odd m): number of palindromic states
       = m * ( m - 1 + sum_{d | m} d*phi(d) )."""
    assert m % 2 == 1
    return m * (m - 1 + sum(d * phi(d) for d in range(1, m + 1) if m % d == 0))


if __name__ == '__main__':
    import json
    M = int(sys.argv[1]) if len(sys.argv) > 1 else 210
    out = sys.argv[2] if len(sys.argv) > 2 else None
    rows = []
    for m in range(2, M + 1):
        ps, pc, al, pl = weight_fast(m)
        W = Fraction(ps, m ** 3)
        rows.append({'m': m, 'prime': is_prime(m), 'pal_states': ps,
                     'W_num': W.numerator, 'W_den': W.denominator,
                     'W': float(W), 'pal_cycles': pc,
                     'n_cycles': sum(al.values()),
                     'all_cycles': {str(k): v for k, v in sorted(al.items())},
                     'pal_cycles_by_len': {str(k): v for k, v in sorted(pl.items())}})
        ok = (W == 1) == is_prime(m)
        print(m, 'prime' if is_prime(m) else 'comp ', str(W), f'{float(W):.6f}',
              'palcycles', pc, 'm^2' if pc == m * m else '!=m^2', 'OK' if ok else 'FAIL',
              flush=True)
        assert ok
    if out:
        json.dump(rows, open(out, 'w'))

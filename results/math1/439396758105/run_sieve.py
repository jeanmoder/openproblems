#!/usr/bin/env python3
"""Check Lopez's Conjecture 1 (Type A or Type B cover) for every prime in
[LO, HI).

usage: run_sieve.py LO HI OUT.json [SEG]

Stage 1: all moduli M = 4dn-1 with dn <= K1 (vectorised over the primes).
Stage 2: survivors of stage 1 against all moduli with dn <= K2.
Stage 3: survivors of stage 2: exhaustive, provably complete search
         (es_ab.has_type_A / has_type_B).  A prime that survives stage 3 is a
         counterexample to the conjecture.
"""
import json
import sys
import time
import numpy as np
import es_ab

K1 = 600
K2 = 20000
THRESH = [1, 2, 3, 5, 10, 20, 50, 100, 200, 400, 600]


def main():
    lo, hi, outp = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
    seg = int(sys.argv[4]) if len(sys.argv) > 4 else 20_000_000
    t0 = time.time()
    sp = es_ab.small_primes(int(hi ** 0.5) + 2)
    table = es_ab.residue_table(K2)
    stage1 = table[:K1]
    stage2 = table[K1:]
    n_primes = 0
    surv_at = {k: 0 for k in THRESH}
    hard = []            # (p, N, type, d, n) for primes that survive stage 1
    counterexamples = []
    n_stage3 = 0
    a = lo
    while a < hi:
        b = min(hi, a + seg)
        P = es_ab.primes_in(a, b, sp)
        n_primes += int(P.size)
        prev = 0
        for k in THRESH:
            P = es_ab.cover_segment(P, stage1[prev:k])
            surv_at[k] += int(P.size)
            prev = k
        # P = survivors of stage 1
        S = P.copy()
        S2 = es_ab.cover_segment(S, stage2)
        s2set = set(int(x) for x in S2)
        for p in S:
            p = int(p)
            if p in s2set:
                continue
            fc = es_ab.first_cover(p, K2)
            assert fc is not None and fc[0] > K1, (p, fc)
            hard.append((p,) + fc)
        for p in S2:
            p = int(p)
            n_stage3 += 1
            ra = es_ab.has_type_A(p)
            rb = es_ab.has_type_B(p)
            if ra is None and rb is None:
                counterexamples.append(p)
                print('COUNTEREXAMPLE', p, flush=True)
            else:
                if ra is not None:
                    d, n = ra
                    assert (p + 4 * d) % (4 * d * n - 1) == 0
                    hard.append((p, d * n, 'A', d, n))
                else:
                    d, n = rb
                    assert (p + n) % (4 * d * n - 1) == 0
                    hard.append((p, d * n, 'B', d, n))
        a = b
        print(f'[{lo},{b}) primes={n_primes} surv_stage1={surv_at[K1]} '
              f'stage3={n_stage3} cex={len(counterexamples)} t={time.time()-t0:.0f}s',
              flush=True)
    hard.sort(key=lambda x: -x[1])
    res = {
        'lo': lo, 'hi': hi, 'n_primes': n_primes,
        'K1': K1, 'K2': K2,
        'survivors_after_dn_le': {str(k): v for k, v in surv_at.items()},
        'n_survive_stage1': surv_at[K1],
        'n_stage3': n_stage3,
        'counterexamples': counterexamples,
        'max_min_dn': hard[0][1] if hard else None,
        'hardest_50': hard[:50],
        'seconds': round(time.time() - t0, 1),
    }
    json.dump(res, open(outp, 'w'), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != 'hardest_50'}))
    print('hardest 10:', hard[:10])


if __name__ == '__main__':
    main()

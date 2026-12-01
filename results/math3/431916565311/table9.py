"""Reproduces Table 9 of Cooper's paper: c(p) = #{1 <= n <= 1000 : T(pn) = T(n) mod p^2}, p <= 101,
and compares with the count predicted by the law  T(pn) = T(n) + n T(n-1) (T(p) - 4)  (mod p^2).
Memory-light: only the last three T(n) are kept exactly."""
import json, time
PAPER = {2: 1000, 3: 333, 5: 200, 7: 750, 11: 875, 13: 274, 17: 222, 19: 286, 23: 129, 29: 62, 31: 32, 37: 27, 41: 48,
         43: 87, 47: 87, 53: 18, 59: 1000, 61: 49, 67: 136, 71: 56, 73: 27, 79: 63, 83: 24, 89: 11, 97: 10, 101: 9}
t0 = time.time()
N = 101 * 1000
small = [1]                       # exact T(n), n <= 1000
res = {p: {} for p in PAPER}      # p -> {n: T(pn) mod p^2}
Tm2, Tm1, T = 0, 0, 1
for n in range(N):
    v = 2 * (2 * n + 1) * (5 * n * n + 5 * n + 2) * T
    if n >= 1:
        v -= 8 * n * (7 * n * n + 1) * Tm1
    if n >= 2:
        v += 22 * n * (2 * n - 1) * (n - 1) * Tm2
    Tm2, Tm1, T = Tm1, T, v // (n + 1) ** 3
    m = n + 1
    if m <= 1000:
        small.append(T)
    for p in PAPER:
        if m % p == 0 and m // p <= 1000:
            res[p][m // p] = T % (p * p)
ok = True
rows = {}
for p, c_paper in PAPER.items():
    p2 = p * p
    cp = (res[p][1] - 4) % p2
    direct = sum(1 for n in range(1, 1001) if (res[p][n] - small[n]) % p2 == 0)
    law = sum(1 for n in range(1, 1001) if (n * small[n - 1] * cp) % p2 == 0)
    rows[p] = (c_paper, direct, law)
    ok = ok and c_paper == direct == law
    print("p = %3d   Table 9: %4d   recomputed: %4d   predicted by the law: %4d" % (p, c_paper, direct, law))
print("Table 9 reproduced and explained by the law:", ok, "(%.0fs)" % (time.time() - t0))
json.dump({str(p): {"paper": a, "recomputed": b, "law": c} for p, (a, b, c) in rows.items()}, open("table9.json", "w"), indent=1)

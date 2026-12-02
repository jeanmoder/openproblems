"""verify.py for problem 431916565311 (Cooper's level-11 sequence, arXiv:2302.00757).

Re-derives quickly (about 1.5 minutes, exact integer arithmetic, standard library only):
 (a) T(n) from the four-term recurrence, n <= NV = 20000, all values kept in memory (simple direct code);
     integrality; first terms as printed in the paper;
 (b) T(n) for n <= 130 again by a method that does not use the recurrence: expand the modular form
     Z = (sum_{j,k} q^(j^2+jk+3k^2))^2 in powers of X = eta(q)^2 eta(q^11)^2 / Z   (paper, Section 5);
     also T = t * t (convolution square of the weight-one sequence t11 of Conjecture 11.3);
 (c) T(pn) = T(n) (mod p^2) for p = 2, 59, 5581 and every n with p n <= NV;
 (d) for every other prime p < 10^4:  T(p) != T(1) (mod p^2), so the supercongruence fails at n = 1;
     => the clause "for no other primes p < 10^4" of the abstract is a true finite statement;
 (e) the law  T(pn) = T(n) + n T(n-1) (T(p) - T(1))  (mod p^2)  for all primes p and all n >= 2, p n <= NV;
 (f) (c), (d), (e) again up to 100000 with the memory-light routines of t11.py and t11_law.py
     (these keep only residues of T(n)), which reproduces Cooper's own test range p n <= 10^5.
Reads the two published long-run summaries. Exits non-zero on failure."""
import sys, time, json
from pathlib import Path

t0 = time.time()
FAIL = []
NV = 20000

try:
    here = Path(__file__).resolve().parent
    big = json.loads((here / "t11_N500000.json").read_text())
    law = json.loads((here / "law_N300000.json").read_text())
except FileNotFoundError as exc:
    sys.exit(f"VERIFICATION FAILED: missing long-run summary {Path(exc.filename).name}")


def check(cond, msg):
    print(("ok   " if cond else "FAIL ") + msg, flush=True)
    if not cond:
        FAIL.append(msg)


# (a) recurrence
T = [1]
integral = True
for n in range(NV):
    num = 2 * (2 * n + 1) * (5 * n * n + 5 * n + 2) * T[n]
    if n >= 1:
        num -= 8 * n * (7 * n * n + 1) * T[n - 1]
    if n >= 2:
        num += 22 * n * (2 * n - 1) * (n - 1) * T[n - 2]
    q, r = divmod(num, (n + 1) ** 3)
    integral = integral and r == 0
    T.append(q)
check(integral, "T(n) is an integer for all n <= %d (recurrence divides exactly)" % NV)
check(T[:11] == [1, 4, 28, 268, 3004, 36784, 476476, 6418192, 88986172, 1261473136, 18200713168],
      "first eleven terms as printed in Section 5 of the paper")

# (b) independent of the recurrence: q-expansions
K = 131
def mul(a, b):
    c = [0] * K
    for i, x in enumerate(a):
        if x:
            for j in range(K - i):
                y = b[j]
                if y:
                    c[i + j] += x * y
    return c
def inverse(a):
    b = [0] * K
    b[0] = 1
    for n in range(1, K):
        b[n] = -sum(a[k] * b[n - k] for k in range(1, n + 1))
    return b
theta = [0] * K
for j in range(-12, 13):
    for k in range(-7, 8):
        e = j * j + j * k + 3 * k * k
        if e < K:
            theta[e] += 1
Z = mul(theta, theta)
def eta_sq(step):
    a = [0] * K
    a[0] = 1
    for n in range(step, K, step):
        for _ in range(2):
            for i in range(K - 1, n - 1, -1):
                a[i] -= a[i - n]
    return a
f = mul(eta_sq(1), eta_sq(11))            # f / q, i.e. eta^2 eta_11^2 = q * f
Xq = mul(f, inverse(Z))                   # X / q
# solve Z = sum_n Tq(n) X^n :  peel off coefficients, X^n = q^n (X/q)^n
Tq = []
rem = Z[:]
power = [1] + [0] * (K - 1)               # (X/q)^n
for n in range(K):
    c = rem[n]
    Tq.append(c)
    for i in range(K - n):
        rem[n + i] -= c * power[i]
    power = mul(power, Xq)
check(Tq == T[:K], "T(0..%d) recomputed from the modular forms Z and X (no recurrence) agrees" % (K - 1))
t = [1]
for n in range(K):
    num = 2 * (10 * n * n + 5 * n + 1) * t[n]
    if n >= 1:
        num -= 8 * (7 * n * n - 7 * n + 2) * t[n - 1]
    if n >= 2:
        num += 22 * (n - 1) * (2 * n - 3) * t[n - 2]
    t.append(num // (n + 1) ** 2)
check(all(T[n] == sum(t[j] * t[n - j] for j in range(n + 1)) for n in range(K)), "T = t11 * t11 (convolution) for n <= %d" % (K - 1))
check((Tq[59] - 4) % 59 ** 2 == 0 and (Tq[118] - 28) % 59 ** 2 == 0,
      "from the modular-form values alone: T(59) = T(1) and T(118) = T(2) (mod 59^2)")

# primes
sieve = bytearray([1]) * (NV + 1)
sieve[0:2] = b"\x00\x00"
for i in range(2, int(NV ** 0.5) + 1):
    if sieve[i]:
        sieve[i * i::i] = bytearray(len(range(i * i, NV + 1, i)))
primes = [i for i in range(NV + 1) if sieve[i]]

# (c)
for p in (2, 59, 5581):
    m = NV // p
    ok = all((T[p * n] - T[n]) % (p * p) == 0 for n in range(1, m + 1))
    check(ok, "p = %d: T(pn) = T(n) (mod p^2) for all 1 <= n <= %d" % (p, m))

# (d)
good = [p for p in primes if (T[p] - 4) % (p * p) == 0]
check([p for p in good if p < 10 ** 4] == [2, 59, 5581],
      "primes p < 10^4 with T(p) = T(1) (mod p^2): %s  -> every other prime p < 10^4 fails at n = 1" % [p for p in good if p < 10 ** 4])
check(good == [2, 59, 5581], "the same list for all primes p <= %d" % NV)

# (e) the law
pairs = 0
bad = 0
for p in primes:
    if 2 * p > NV:
        break
    cp = T[p] - 4
    p2 = p * p
    for n in range(2, NV // p + 1):
        pairs += 1
        if (T[p * n] - T[n] - n * T[n - 1] * cp) % p2:
            bad += 1
check(bad == 0, "law T(pn) = T(n) + n T(n-1) (T(p) - 4) (mod p^2): %d pairs (p, n >= 2) with p n <= %d, %d failures" % (pairs, NV, bad))

# (f) larger range with the memory-light routines
import t11, t11_law
N2 = 100000
pr2, first_fail, tested, secs = t11.run(N2, progress=False)
goodp = [p for p in pr2 if p not in first_fail]
check(goodp == [2, 59, 5581] and [tested[p] for p in goodp] == [50000, 1694, 17] and all(first_fail[p] == 1 for p in pr2 if p not in goodp),
      "t11.py, N = %d: only p = 2, 59, 5581 pass (n tested: 50000, 1694, 17); each of the other %d primes fails at n = 1" % (N2, len(pr2) - 3))
res = t11_law.run(N2)
check(res["failures"] == [] and res["primes_with_T(p)=4_mod_p^2"] == [2, 59, 5581],
      "t11_law.py, N = %d: law holds for all %d pairs (p, n >= 2)" % (N2, res["pairs_p_n_tested_n_ge_2"]))

# consistency with the stored results of the long runs
check([d["p"] for d in big["primes_without_failure"]] == [2, 59, 5581] and law["num_failures"] == 0,
      "stored long runs: N = 500000 gives the same three primes (n tested: %s); law run N = 300000: %d pairs, 0 failures"
      % ([d["n_tested"] for d in big["primes_without_failure"]], law["pairs_p_n_tested_n_ge_2"]))

print("seconds: %.1f" % (time.time() - t0))
if FAIL:
    print("VERIFICATION FAILED:", FAIL)
    sys.exit(1)
print("VERIFIED.")

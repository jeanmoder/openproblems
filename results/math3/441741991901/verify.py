"""verify.py for problem 441741991901 (Gatzweiler-Krattenthaler Conjecture 1):
   if [n choose k]_q / [n choose l]_q is a polynomial, its coefficients are >= 0.

Re-derives quickly (about 1-2 minutes; exact integer arithmetic):
 (1) for every n <= 70 and all 1 <= l < k <= n/2: polynomiality decided twice (cyclotomic count
     and exact polynomial division with remainder); every polynomial quotient computed in full
     by a slow independent routine (Python lists, long division) has non-negative coefficients
     and agrees with the truncated routine used in the long runs;
 (2) negative controls: the same slow routine DOES find the negative coefficients in the four
     non-binomial examples of Remark 2(5) of the paper, in Stanton's example of Remark 2(3), and
     in two counterexamples to the (different) Conjecture 4 found on GitHub;
 (3) a random sample of triples from the long runs (n up to 500, and k up to 60 with n up to the
     Gatzweiler-Levican-Yoshida bound) is recomputed directly, not incrementally;
 (4) all six stored long-run summaries match the published ranges and counts
     and report no negative coefficient.
Exits non-zero on failure."""
import sys, json, random, time
from pathlib import Path
import numpy as np
from qbin import polynomial_ls, is_polynomial, quotient_half
from qscan import exact_scan_nk, select, gly_bound

t0 = time.time()
FAIL = []


def check(cond, msg):
    print(("ok   " if cond else "FAIL ") + msg, flush=True)
    if not cond:
        FAIL.append(msg)


# ---------- independent slow arithmetic (plain lists) ----------------------
def pmul_one_minus(a, e):              # a * (1 - q^e)
    c = a + [0] * e
    for i, x in enumerate(a):
        c[i + e] -= x
    return c


def divide(N, D):
    """exact long division of integer polynomials (D monic at degree 0, i.e. D[0] = 1).
    Returns (quotient, remainder_is_zero)."""
    deg = len(N) - len(D)
    if deg < 0:
        return [], False
    q = [0] * (deg + 1)
    rem = N[:]
    for t in range(deg + 1):
        q[t] = rem[t]
        if q[t]:
            for s, dv in enumerate(D):
                rem[t + s] -= q[t] * dv
    return q, all(v == 0 for v in rem)


def ratio(nums, dens):
    N = [1]
    for e in nums:
        N = pmul_one_minus(N, e)
    D = [1]
    for e in dens:
        D = pmul_one_minus(D, e)
    return divide(N, D)


def qbin_quotient(n, k, l):
    return ratio(list(range(n - k + 1, n - l + 1)), list(range(l + 1, k + 1)))


# (1)
NMAX = 70
npoly = 0
ok_crit = ok_pos = ok_agree = True
for n in range(2, NMAX + 1):
    for k in range(2, n // 2 + 1):
        ls = set(polynomial_ls(n, k).tolist())
        for l in range(1, k):
            Q, exact = qbin_quotient(n, k, l)
            if exact != (l in ls) or exact != is_polynomial(n, k, l):
                ok_crit = False
            if exact:
                npoly += 1
                D = (k - l) * (n - k - l)
                if len(Q) != D + 1 or Q != Q[::-1] or min(Q) < 0:
                    ok_pos = False
                c, D2 = quotient_half(n, k, l)
                if D2 != D or list(c) != Q[:D // 2 + 1]:
                    ok_agree = False
        lsl = sorted(ls)
        if lsl:
            inc = {l: mn for l, mn, nz in exact_scan_nk(n, k, lsl)}
            for l in lsl:
                Q, _ = qbin_quotient(n, k, l)
                if inc[l] != min(Q[:(k - l) * (n - k - l) // 2 + 1]):
                    ok_agree = False
check(ok_crit, "n <= %d: cyclotomic polynomiality criterion = exact divisibility (all 1 <= l < k <= n/2)" % NMAX)
check(ok_pos, "n <= %d: all %d polynomial quotients are palindromic of the expected degree with coefficients >= 0 (slow full division)" % (NMAX, npoly))
check(ok_agree, "n <= %d: truncated routines (direct and incremental) agree with the slow full division" % NMAX)

# (2) negative controls
def qfact(m):                         # exponents e such that [m]_q! = prod (1-q^e)/(1-q)^m ; return list 1..m
    return list(range(1, m + 1))
def fact_ratio(num, den):
    """prod [a]_q! / prod [b]_q!  as polynomial (the powers of (1-q) cancel when sum a = sum b)"""
    nums = [e for a in num for e in qfact(a)]
    dens = [e for b in den for e in qfact(b)]
    return ratio(nums, dens)
ex = [(([12, 2, 2], [11, 4, 1]), [1, 0, -1, 1, 1, -1, 0, 1]),
      (([10, 4, 3, 1], [9, 5, 2, 2]), [1, 0, 1, -1, 1, 0, 1]),
      (([12, 2, 2, 2], [11, 4, 1, 1, 1]), [1, 1, -1, 0, 2, 0, -1, 1, 1]),
      (([12, 2, 2, 2, 2, 2], [11, 4, 1, 1, 1, 1, 1, 1, 1]), [1, 3, 2, -1, 1, 4, 1, -1, 2, 3, 1])]
okc = True
for (num, den), expect in ex:
    Q, exact = fact_ratio(num, den)
    okc = okc and exact and Q == expect
check(okc, "control: the four q-factorial ratios of Remark 2(5) of the paper are reproduced, negative coefficients included")
a = [1, 3, 1, 1, 1, 1, 1, 1, 2, 1, 1, 1, 1, 1, 1, 1, 1]
Q, exact = ratio([1 + i for i, m_ in enumerate(a, 1) for _ in range(m_)], [i for i, m_ in enumerate(a, 1) for _ in range(m_)])
check(exact and Q[7] == -1, "control: Stanton's example (m = 1, n = 17) is a polynomial with coefficient -1 at q^7 (Remark 2(3))")
Q1, e1 = ratio([25, 36, 40, 42], [3, 14, 18, 20])
d2 = [6, 21, 14, 14, 18, 18, 20, 20]
Q2, e2 = ratio([d + 22 for d in d2], d2)
check(e1 and Q1[25] == -1 and e2 and Q2[43] == -1,
      "control: two published counterexamples to Conjecture 4 (not Conjecture 1) have coefficient -1 at q^25 resp. q^43")

# (3) random sample from the long-run regions, direct computation
random.seed(441741991901)
sample = []
tries = 0
budget = 6e8
while budget > 0 and tries < 20000:
    tries += 1
    if random.random() < 0.5:
        n = random.randint(200, 500)
        k = random.randint(8, n // 2)
    else:
        k = random.randint(21, 60)
        n = random.randint(2 * k, gly_bound(k, 3))
    ls = select(n, k, False)
    if not ls:
        continue
    l = random.choice(ls)
    cost = 2 * (k - l) * ((k - l) * (n - k - l) // 2 + 1)
    if cost > 1.2e8:
        continue
    budget -= cost
    sample.append((n, k, l))
oks = True
for (n, k, l) in sample:
    c, D = quotient_half(n, k, l)
    if min(c) < 0:
        oks = False
        print("NEGATIVE", n, k, l)
check(oks, "random sample: %d triples (3 <= l <= k-4, n up to 500 or k up to 60) recomputed directly: no negative coefficient; largest n = %d"
      % (len(sample), max(s[0] for s in sample)))

# (4) stored summaries
expected = [
    ("A", 2, 400, 22988),
    ("A", 401, 455, 7498),
    ("A", 456, 500, 6175),
    ("B", 21, 50, 24644),
    ("B", 51, 56, 11121),
    ("B", 57, 60, 12455),
]
for region, start, end, count in expected:
    path = Path(__file__).with_name(f"scan_{region}_{start}_{end}_unproved_only.json")
    if not path.is_file():
        check(False, f"missing stored long run: {path.name}")
        continue
    d = json.loads(path.read_text(encoding="utf-8"))
    minimum = d["min_coefficient_found"]
    check(
        (d["region"], d["from"], d["to"], d["polynomial_triples_checked"]) == (region, start, end, count)
        and d["mode"] == "unproved_only"
        and d["negative"] == []
        and minimum is not None and minimum >= 0,
        f"stored long run {region} {start}–{end}: {count} polynomial triples, no negative coefficient",
    )

print("seconds: %.1f" % (time.time() - t0))
if FAIL:
    print("VERIFICATION FAILED:", FAIL)
    sys.exit(1)
print("VERIFIED.")

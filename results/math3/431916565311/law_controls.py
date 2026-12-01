"""Two side checks quoted in RESULT.md.
 (1) The law T(pn) = T(n) + n T(n-1) (T(p) - T(1)) (mod p^2) is specific: it fails for the central
     Delannoy numbers and for the weight-one level-11 sequence t11 (whose convolution square is T11).
 (2) Z * (q dX/dq) / X  =  (121 E_4(q^11) - E_4(q)) / 120  =  1 - 2 sum_n (sigma_3(n) - 121 sigma_3(n/11)) q^n
     for the first 400 coefficients (Z, X as in Section 5 of Cooper's paper), and X*Z = eta(q)^2 eta(q^11)^2."""
import json

def primes_upto(n):
    s = [True] * (n + 1); s[0] = s[1] = False
    for i in range(2, int(n ** 0.5) + 1):
        if s[i]:
            for j in range(i * i, n + 1, i): s[j] = False
    return [i for i in range(n + 1) if s[i]]

def law_failures(T, N):
    fails = pairs = 0
    for p in primes_upto(N):
        cp = T[p] - T[1]
        for n in range(2, N // p + 1):
            pairs += 1
            if (T[p * n] - T[n] - n * T[n - 1] * cp) % (p * p):
                fails += 1
    return fails, pairs

N = 1500
D = [1, 3]
for n in range(2, N + 1):
    D.append((3 * (2 * n - 1) * D[n - 1] - (n - 1) * D[n - 2]) // n)
t = [1]
for n in range(N):
    v = 2 * (10 * n * n + 5 * n + 1) * t[n]
    if n >= 1: v -= 8 * (7 * n * n - 7 * n + 2) * t[n - 1]
    if n >= 2: v += 22 * (n - 1) * (2 * n - 3) * t[n - 2]
    t.append(v // (n + 1) ** 2)
T = [sum(t[j] * t[n - j] for j in range(n + 1)) for n in range(60)]
T11 = [1]
for n in range(N):
    v = 2 * (2 * n + 1) * (5 * n * n + 5 * n + 2) * T11[n]
    if n >= 1: v -= 8 * n * (7 * n * n + 1) * T11[n - 1]
    if n >= 2: v += 22 * n * (2 * n - 1) * (n - 1) * T11[n - 2]
    T11.append(v // (n + 1) ** 3)
assert T == T11[:60]
res = {"N": N, "delannoy": law_failures(D, N), "t11_weight_one": law_failures(t, N), "T11": law_failures(T11, N)}
print("law failures / pairs tested (p n <= %d):" % N, res)

# (2)
M = 420
def mul(a, b):
    c = [0] * M
    for i, x in enumerate(a):
        if x:
            for j in range(M - i):
                if b[j]: c[i + j] += x * b[j]
    return c
def inv(a):
    b = [0] * M; b[0] = 1
    for n in range(1, M):
        b[n] = -sum(a[k] * b[n - k] for k in range(1, n + 1))
    return b
theta = [0] * M
for j in range(-25, 26):
    for k in range(-14, 15):
        e = j * j + j * k + 3 * k * k
        if e < M: theta[e] += 1
Z = mul(theta, theta)
def eta_sq(step):
    a = [0] * M; a[0] = 1
    for n in range(step, M, step):
        for _ in range(2):
            for i in range(M - 1, n - 1, -1): a[i] -= a[i - n]
    return a
f_over_q = mul(eta_sq(1), eta_sq(11))
X_over_q = mul(f_over_q, inv(Z))                       # X = q * X_over_q
thetaX_over_q = [(n + 1) * c for n, c in enumerate(X_over_q)]     # (q dX/dq)/q
G = mul(Z, mul(thetaX_over_q, inv(X_over_q)))
sig3 = lambda n: sum(d ** 3 for d in range(1, n + 1) if n % d == 0)
ok = G[0] == 1 and all(G[n] == -2 * sig3(n) + (242 * sig3(n // 11) if n % 11 == 0 else 0) for n in range(1, 401))
print("G = Z*(q dX/dq)/X equals (121 E4(q^11) - E4(q))/120 for the coefficients of q^0..q^400:", ok)
res["eisenstein_identity_400_coefficients"] = ok
json.dump(res, open("law_controls.json", "w"), indent=1)

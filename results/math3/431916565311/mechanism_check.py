# EXPLORATORY (not part of any proof): numerical test of the heuristic formula (*) of RESULT.md:
#   (T(pn)-T(n))/(p n)  ==  [X^{pn}] ( h_q + Z(X^p) * delta )   (mod p),  p not dividing n,
# with  h_q = sum_{p does not divide m} gamma_m q^m / m,  G = Z*theta(X)/X = sum gamma_m q^m,
#       delta = (X(q^p) - X(q)^p) / (p X(q)^p).
from fractions import Fraction
import sys
p = int(sys.argv[1]); NN = int(sys.argv[2])       # test n = 1..NN
M = p * (NN + 2) + 5      # generous truncation order; only n <= NN is reported
def mul(a, b):
    c = [0]*M
    for i, x in enumerate(a):
        if x:
            for j in range(M - i):
                y = b[j]
                if y: c[i+j] += x*y
    return c
def inv(a):
    b = [0]*M; b[0] = Fraction(1, 1) / a[0]
    for n in range(1, M):
        b[n] = -sum(a[k]*b[n-k] for k in range(1, n+1)) / a[0]
    return b
theta = [0]*M
R = int(M**0.5) + 2
for j in range(-R, R+1):
    for k in range(-R, R+1):
        e = j*j + j*k + 3*k*k
        if e < M: theta[e] += 1
Z = mul(theta, theta)
def eta_sq(step):
    a = [0]*M; a[0] = 1
    for n in range(step, M, step):
        for _ in range(2):
            for i in range(M-1, n-1, -1): a[i] -= a[i-n]
    return a
f = mul(eta_sq(1), eta_sq(11))                 # f/q
Xq = mul(f, [int(x) for x in inv(Z)])          # X/q  (integer coefficients)
X = [0] + Xq[:-1]
# G = Z * theta(X)/X
thX = [n*c for n, c in enumerate(X)]
G = mul(Z, mul(thX[1:] + [0], [int(x) for x in inv(Xq)]))
sig3 = lambda n: sum(d**3 for d in range(1, n+1) if n % d == 0)
assert all(G[n] == -2*sig3(n) + (242*sig3(n//11) if n % 11 == 0 else 0) for n in range(1, M-2)), "G is not the Eisenstein series"
hq = [Fraction(G[m], m) if m % p else Fraction(0) for m in range(1, M)]
hq = [Fraction(0)] + hq
# delta
Xp_of_q = [0]*M
for i, c in enumerate(X):
    if i*p < M: Xp_of_q[i*p] = c                # X(q^p)
Xpow = [1] + [0]*(M-1)
for _ in range(p): Xpow = mul(Xpow, X)          # X(q)^p  (starts at q^p)
num = [a - b for a, b in zip(Xp_of_q, Xpow)]
assert all(v % p == 0 for v in num)
num = [v // p for v in num]
# divide by X^p = q^p * (X/q)^p
Xqp = [1] + [0]*(M-1)
for _ in range(p): Xqp = mul(Xqp, Xq)
delta = mul(num[p:] + [0]*p, [int(x) for x in inv(Xqp)])
# Z(X^p) as a q-series: sum T(n) X^{pn}
T = [1]
for n in range(0, NN + 4):
    v = 2*(2*n+1)*(5*n*n+5*n+2)*T[n]
    if n >= 1: v -= 8*n*(7*n*n+1)*T[n-1]
    if n >= 2: v += 22*n*(2*n-1)*(n-1)*T[n-2]
    T.append(v // (n+1)**3)
ZXp = [0]*M
pw = [1] + [0]*(M-1)
for n in range(NN + 4):
    ZXp = [a + T[n]*b for a, b in zip(ZXp, pw)]
    pw = mul(pw, Xpow)
S = [a + b for a, b in zip(hq, mul(ZXp, delta))]     # q-series with rational (p-integral) coefficients
# expand S in powers of X:  peel off
coef = []
rem = S[:]
pw = [1] + [0]*(M-1)          # (X/q)^n
for n in range(M - 1):
    c = rem[n]
    coef.append(c)
    for i in range(M - n):
        rem[n+i] -= c * pw[i]
    pw = mul(pw, Xq)
def modp(fr):
    return fr.numerator * pow(fr.denominator, -1, p) % p
# true values
def Texact(N):
    t = [1]
    for n in range(N):
        v = 2*(2*n+1)*(5*n*n+5*n+2)*t[n]
        if n >= 1: v -= 8*n*(7*n*n+1)*t[n-1]
        if n >= 2: v += 22*n*(2*n-1)*(n-1)*t[n-2]
        t.append(v // (n+1)**3)
    return t
TT = Texact(p*NN)
lam = (TT[p] - 4)//p % p
ok = True
for n in range(1, NN + 1):
    if n % p == 0: continue
    lhs = ((TT[p*n] - TT[n]) // p) * pow(n, -1, p) % p
    rhs = modp(coef[p*n])
    law = lam * TT[n-1] % p
    print("p=%d n=%d  (T(pn)-T(n))/(pn) = %d   [X^{pn}](h_q + Z(X^p) delta) = %d   lambda_p T(n-1) = %d" % (p, n, lhs, rhs, law))
    ok = ok and lhs == rhs == law
print("formula (*) and the law agree for p =", p, ":", ok)

# 431916565311 — supercongruence T(pn) ≡ T(n) (mod p²) for Cooper's level-11 sequence, p = 2, 59, 5581 only

## Problem

**Map sentence (verbatim).** "Moreover, the sequence is conjectured to satisfy the supercongruence $$ T(pn)
\equiv T(n) \pmod{p^2} \quad\text{for all positive integers $n$} $$ if $p=2,\;59$ or $5581$, and for no other
primes $p<10^4$."

**Paper.** S. Cooper, *Apéry-like sequences defined by four-term recurrence relations*, arXiv:2302.00757v2
(8 May 2024; read in this version); Contemporary Mathematics 818 (2025), doi:10.1090/conm/818/16373.

**Exact statement recovered from the source.** T = T_11 is defined by T(0) = 1 and
(n+1)³ T(n+1) = 2(2n+1)(5n²+5n+2) T(n) − 8n(7n²+1) T(n−1) + 22n(2n−1)(n−1) T(n−2)
(first terms 1, 4, 28, 268, 3004, 36784, …). Section 5 of the paper: T(n) are the coefficients of
Z = (Σ_{j,k∈Z} q^{j²+jk+3k²})² expanded in powers of X = η(τ)²η(11τ)²/Z.
**Conjecture 11.1.** "For all positive integers n, we have T_11(pn) ≡ T_11(n) (mod p²) if p ∈ {2, 59, 5581}."
The text adds: "I have tested the primes p < 10000 and did not find any others with this property, apart from
p = 2"; tested "for 1 ≤ n ≤ 1694 in the case p = 59, and for 1 ≤ n ≤ 17 in the case p = 5581" (that is,
pn ≤ 10^5; the paper prints 10^6).

## Status

`partly solved` — the case p = 2 is proved; the clause "no other primes p < 10^4" is confirmed by exact
computation (and extended to p ≤ 5·10^5); the cases p = 59 and p = 5581 remain open, with more evidence and a
new empirical law that would imply them.

## Result

**Headline.** (a) For p = 2 the congruence is a theorem: T(n) ≡ 0 (mod 4) for every n ≥ 1. (b) Among the 41 538
primes p ≤ 500 000, exactly p = 2, 59, 5581 satisfy T(p) ≡ T(1) (mod p²); every other prime already fails at
n = 1, so "for no other primes p < 10^4" is true. (c) For p = 59 and p = 5581 the congruence holds for all n with
pn ≤ 500 000 (n ≤ 8474 and n ≤ 89; the paper: 1694 and 17); not proved. (d) New: for **every** prime p and every
n ≥ 1 tested, **T(pn) ≡ T(n) + n·T(n−1)·(T(p) − T(1)) (mod p²)** — 801 712 pairs (p, n ≥ 2) with pn ≤ 300 000,
no exception. If this law is true, Conjecture 11.1 for p = 59, 5581 follows from the two verified congruences
T(59) ≡ 4 (mod 59²), T(5581) ≡ 4 (mod 5581²), and the three primes are exactly the "Wieferich-type" primes
p² | T(p) − 4.

### (a) Proof for p = 2

Let Θ = Σ_{(j,k)∈Z²} q^{j²+jk+3k²}. The map (j,k) ↦ (−j,−k) preserves the exponent and fixes only (0,0), so
Θ = 1 + 2A with A ∈ Z[[q]], and Z = Θ² = 1 + 4(A + A²) ≡ 1 (mod 4). X = η(τ)²η(11τ)²/Z = q + … has integer
coefficients and leading coefficient 1, so every element of Z[[q]] has a unique expansion Σ c_n X^n with integer
c_n, and c_n is [q^n] of the series minus Σ_{m<n} c_m X^m. By Section 5 of the paper Z = Σ T(n) X^n. Since
Z − 1 ≡ 0 (mod 4), induction on n gives T(n) ≡ 0 (mod 4) for all n ≥ 1. Hence T(2n) ≡ T(n) ≡ 0 (mod 4) for all
n ≥ 1. ∎ (The only input not proved here is the paper's identification of the recurrence sequence with the
expansion coefficients; `verify.py` confirms it for n ≤ 130.)

### (b), (c) Exact computation (`t11.py`, N = 500 000, 989 s)

T(n) was computed exactly for n ≤ 500 000 (T(500 000) has 2 036 345 bits). For each prime p ≤ N the least n with
T(pn) ≢ T(n) (mod p²), pn ≤ N, was recorded: none for p = 2 (250 000 values of n), p = 59 (8474), p = 5581 (89);
n = 1 for each of the other 41 535 primes.

### (d) The law (`t11_law.py`, `law_other_sequences.py`, `table9.py`)

* N = 300 000: all 801 712 pairs (p, n) with n ≥ 2, pn ≤ N (13 848 primes, including 2, 3, 5, 7, 11) satisfy it.
* It reproduces Table 9 of the paper exactly: for each of the 26 primes p ≤ 101 the number of n ≤ 1000 with
  T(pn) ≡ T(n) (mod p²) equals the number of n ≤ 1000 with p² | n·T(n−1)·(T(p) − 4), and both equal the printed value.
* With the Lucas congruences (proved by Beukers–Tsai–Ye) it gives the paper's Conjecture 11.2:
  T(3) − 4 = 264 ≡ 3 (mod 9) and T ≡ 1 (mod 3), so T(3n) ≡ T(n) + 3n (mod 9); T(5) − 4 ≡ 5 (mod 25) and
  T(m) ≢ 0 (mod 5) for all m, so T(5n) ≡ T(n) (mod 25) iff 5 | n.
* The same law, with T(1) in place of 4, holds for the five other integer sequences of Table 7 (T14A, T14B,
  T15A, T15B, T24; 47 864 pairs each, pn ≤ 20 000, no exception), and the primes p ≤ 20 000 with
  T(p) ≡ T(1) (mod p²) are exactly those of Conjectures 11.4–11.6: {2, 17, 263}, {2, 7, 17, 263}, {2}, {2, 5},
  {2, 89, 179, 643}.
* It is specific: for pn ≤ 1500 it fails for the central Delannoy numbers (1462 of 3041 pairs) and for the
  weight-one sequence t_11 with T = t_11 * t_11 (884 of 3041 pairs), while T itself has no failure (`law_controls.py`).

*Where it may come from (heuristic, not a proof).* XZ = η(τ)²η(11τ)² is the weight-2 cusp form of level 11 and
Σ n T(n−1) Xⁿ = X d/dX (XZ), so the law says Σ_n (T(pn) − T(n)) Xⁿ dX/X ≡ (T(p) − T(1))·d(XZ) (mod p²).
Numerically (coefficients up to q^400, `law_controls.py`) Z·dX/X = G·dq/q with G = (121·E_4(q^11) − E_4(q))/120, an Eisenstein series, whose
coefficients satisfy γ_{pn} ≡ γ_n (mod p³); so the defect comes only from passing from the coordinate q to the
coordinate X. A formal computation gives (T(pn) − T(n))/(pn) ≡ [X^{pn}](h + Z(X^p)·δ) (mod p) for p ∤ n, with
h = Σ_{p∤m} γ_m q^m/m and δ = (X(q^p) − X(q)^p)/(p·X(q)^p); `mechanism_check.py` confirms this for p = 5, 7, 13
and small n. Turning this into a proof of the law is not done.

## How it was checked

* `verify.py` (40 s): recurrence with exact integers; T(0..130) recomputed from the modular forms Z and X without
  the recurrence; T = t_11 * t_11; (b), (c), (d) for pn ≤ 20 000 with simple direct code and for pn ≤ 100 000
  (the paper's range) with the memory-light routines; stored long-run summaries re-read.
* The first eleven terms equal those printed in Section 5 of the paper; Table 9 is reproduced.
* All arithmetic is exact; every division by (n+1)³ in the recurrence is checked to be exact.

## What is not done, and known limits

* p = 59 and p = 5581: no proof. The law in (d) is an observation, not a theorem.
* Possible route, not carried out: if T satisfies the Dwork congruence F(x)·F_{<p}(x^p) ≡ F(x^p)·F_{<p²}(x)
  (mod p²) for F = Σ T(n)xⁿ, then comparing coefficients of x^{pm} shows that T(pn) ≡ T(n) (mod p²) for all n
  follows from the cases n < p (done for p = 59; for p = 5581 it needs n ≤ 5580, i.e. T up to index 3.1·10^7).
  Whether T satisfies this congruence is not known to me.
* The primes between 5·10^5 and infinity were not searched; heuristically such primes are very rare.
* The stronger 2-adic statement of Conjecture 11.1 (modulo 2^6 with listed exceptions) was not examined.

## Prior and related work

Checked: the 8 OpenAlex citing works, two web searches, arXiv and Zenodo searches, GitHub issue/repository search
(`2302.00757`; `Apery-like "four-term" supercongruence Cooper conjecture`; `Cooper "four-term recurrence"
Apery-like conjecture`; `supercongruence Cooper Apery-like level 11`; two repository queries). **Nothing found
that proves or explains Conjecture 11.1, the p = 2 remark, or the law in (d).**

* F. Beukers, W.-L. Tsai, D. Ye, *Lucas congruences using modular forms*, Bull. London Math. Soc. (2024),
  doi:10.1112/blms.13182 (abstract via OpenAlex): proves the Lucas congruences conjectured by Cooper, including
  for this sequence; not the supercongruence.
* doi:10.1007/s00605-024-01994-8, *On sporadic sequences* (abstract via OpenAlex; a web-search snippet says it
  calls Cooper's supercongruences "rare"): different sequences.
* arXiv:2301.12248, *Gessel–Lucas congruences for sporadic sequences* (snippet only): congruences
  A(pn+k) ≡ A(k)A(n) + p·n·A′(k)A(n) (mod p²) for the 15 sporadic sequences — similar in shape, different sequences.
* arXiv:2610.00551, doi:10.1007/s00025-025-02451-0, doi:10.5281/zenodo.23980342 (abstracts): unrelated to
  Conjecture 11.1.

## How to reproduce

```
VENV="$PWD/results/.venv"
cd results/math3/431916565311
"$VENV/bin/python" verify.py                      # ~40 s, exits 0
"$VENV/bin/python" t11.py 500000                  # ~17 min, writes t11_N500000.json
"$VENV/bin/python" t11_law.py 300000              # ~4 min, writes law_N300000.json
"$VENV/bin/python" law_other_sequences.py 20000   # ~1 min
"$VENV/bin/python" table9.py                      # ~15 s
"$VENV/bin/python" law_controls.py                # ~1 min: Delannoy / t11 controls, Eisenstein identity
"$VENV/bin/python" mechanism_check.py 7 5         # exploratory
```
Standard library only.

## Draft note to the author

(Draft only — not sent. Produced by an AI agent; not reviewed by a specialist.)

Dear Professor Cooper, on Conjecture 11.1 of arXiv:2302.00757: (1) p = 2 is immediate, since the theta series is
≡ 1 mod 2, so Z ≡ 1 mod 4 and T(n) ≡ 0 mod 4 for n ≥ 1. (2) Exact computation to pn ≤ 5·10^5 confirms p = 59
(n ≤ 8474) and p = 5581 (n ≤ 89), and no other prime p ≤ 5·10^5 satisfies T(p) ≡ 4 mod p². (3) Numerically, for
all primes p and all n, T(pn) ≡ T(n) + n·T(n−1)·(T(p) − T(1)) (mod p²); it reproduces your Table 9 and
Conjecture 11.2, and holds for T14A, T14B, T15A, T15B and T24 as well, with exactly your exceptional primes.
Note that Σ n T(n−1)Xⁿ = X d/dX(η²η₁₁²). We have no proof. Code is available.

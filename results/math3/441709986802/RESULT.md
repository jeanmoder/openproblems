# 441709986802 — every integer n > 23 is a sum of at most five prime powers p^k, k ≥ 2

## Problem

**Map sentence (verbatim).** "Based on extensive computational verification, we conjecture that every integer
n > 23 can be expressed as a sum of at most five prime powers p^k, where p is a prime number and k is an integer
greater than or equal to 2."

**Paper.** Julius Stricker, *On the Representation of Integers as Sums of Limited Prime Powers*,
arXiv:2508.01686v1 [math.GM], 3 August 2025, https://arxiv.org/abs/2508.01686 .

**Exact statement recovered from the source.** Section 2: "A prime power is a positive integer of the form p^k,
where p is a prime number and k is an integer such that k ≥ 2 … a prime number p itself (i.e., p^1) is not
considered a prime power under this definition." Conjecture 1: "Every natural number n > 23 can be expressed as a
sum of m prime powers P_i^{k_i}, where P_i is a prime number and k_i ≥ 2 is an integer for each i, and the number
of summands m satisfies 2 ≤ m ≤ 5." (The abstract says "at most five".) The author reports an exhaustive check
up to 10^7 and sampling up to 10^10.

Notation below: P = {4, 8, 9, 16, 25, 27, 32, 49, …}; B_m = integers that are a sum of at least one and at most m
elements of P (repetitions allowed). Conjecture 1 says: every n ≥ 24 lies in B_4 + P.

## Status

`evidence added` (no counterexample; verification range extended from 10^7 to about 1.46 · 10^13).

## Result

**Headline.** Conjecture 1, in its stronger form 2 ≤ m ≤ 5, holds for every n with
24 ≤ n < N* = 14 638 421 388 385 (≈ 1.46·10^13). In the fully sieved range n < 10^9 much more is true: every
integer n ≥ 24 is a sum of at most **four** prime powers, with exactly two exceptions, **340473 and 3881313**,
which need five. No counterexample exists below N*.

Details.

1. *Full sieve on [0, 10^9)* (`ppsieve.py`, bitset sumsets, 3689 prime powers below 10^9, 396 s).
   * Integers in [1, 10^9) that are **not** a sum of 1..4 prime powers:
     1, 2, 3, 5, 6, 7, 10, 11, 14, 15, 19, 23, 340473, 3881313 — and no others.
   * Integers in [0, 10^9) that are **not** a sum of 2..5 prime powers: 0–7, 9, 10, 11, 14, 15, 19, 23 — so
     23 is the last exception, as the conjecture says. (4 and 9 are prime powers but are not sums of two or more.)
   * 340473 = 2^2 + 7^2 + 2^15 + 83^2 + 67^3 and 3881313 = 2^2 + 2^9 + 23^2 + 1093^2 + 139^3.
2. *Extension to N** (`far_range.py`). Let p < p' be consecutive primes and I_p = [p^2 + 24, p'^2 + 24); these
   intervals partition [28, ∞). For n ∈ I_p put r = n − p^2 ∈ [24, p'^2 − p^2 + 24). If p'^2 − p^2 + 24 ≤ 10^9
   then r < 10^9, so by step 1 r ∈ B_4 unless r ∈ {340473, 3881313}, and then n = p^2 + r is a sum of 2..5 prime
   powers. For the 515 501 integers n = p^2 + 340473 or p^2 + 3881313 that occur, an earlier prime q < p with
   n − q^2 < 10^9 and n − q^2 ∉ {340473, 3881313} was found in every case. The first pair of consecutive primes
   with p'^2 − p^2 + 24 > 10^9 is (3826019, 3826157) (difference of squares 1 056 000 288), which gives
   N* = 3826019^2 + 24 = 14 638 421 388 385. Beyond N* the method needs a larger sieve; nothing is claimed there.
3. *Sharper observation suggested by the data* (not proved, not claimed by the paper): four prime powers already
   suffice for every n with 3881313 < n < 10^9.

## How it was checked

* `verify.py` (7 s): re-runs the sieve to 10^8; recomputes B_4 and B_4 + P on [0, 2^23) by a different
  method (FFT sumset of the set of sums of at most two prime powers) and compares bit by bit; proves by direct
  exhaustive search that 23 is not a sum of ≤ 5, and that 340473 and 3881313 are not sums of ≤ 4 but are sums of
  5; recomputes N* from the saved exception list of the 10^9 run; finds explicit sums of 2..5 prime powers for
  500 random n (300 in [10^9, N*), 200 in [10^7, 10^9)) and checks them by plain arithmetic and trial-division
  primality.
* The 10^7 sieve reproduces the paper's own exhaustive range and its threshold 23.
* Two of the paper's examples were recomputed: 24 = 8 + 16; 26 = 9 + 9 + 4 + 4.

## What is not done, and known limits

* Not a proof; the conjecture is open for n ≥ N*. Sums of five squares of primes are covered by Hua-type
  theorems only for large n in one residue class mod 24 (snippet only; not opened), so a proof would need the
  mixed-power circle method.
* The 10^9 sieve itself is not re-run by `verify.py` (it takes about 7 minutes); `verify.py` re-derives the
  result to 10^8 and uses the saved list `X4_M1000000000.npy` for the step to N*.
* The statement "four suffice above 3881313" is only verified up to 10^9.
* The paper's GitHub data (github.com/PrimePowers/PrimePowers) was not opened.

## Prior and related work

Searched: OpenAlex citing works (1: "The Pulickal Conjecture…", ResearchGate, doi:10.13140/rg.2.2.10849.88161 —
abstract only; it concerns signed representations by powers of finitely many primes, a different problem);
web search (three queries: the conjecture's wording; mixed Waring–Goldbach results; the two exceptional
integers "340473" "3881313"); arXiv title/abstract search;
Zenodo title search; GitHub issue and repository search (queries: `2508.01686`; `Stricker "prime powers"
conjecture five summands`; `"sum of at most five prime powers"`; `"prime powers" 340473 OR 3881313`;
`PrimePowers Stricker`; `sums of prime powers conjecture Stricker`) — no relevant hit. **Nothing found that
proves, refutes or extends the verification of this conjecture.**

* https://arxiv.org/abs/2508.01686 (source; opened).
* https://arxiv.org/abs/2003.12731 and the Wikipedia article on the Waring–Goldbach problem appeared in search
  results (snippets only): classical results concern sums of like powers of primes with congruence conditions,
  not mixed powers with five terms.

## How to reproduce

```
VENV="$PWD/results/.venv"
cd results/math3/441709986802
"$VENV/bin/python" verify.py            # ~7 s, exits 0
"$VENV/bin/python" ppsieve.py 1e9       # ~7 min, ~400 MB RAM; writes X4_M1000000000.npy
"$VENV/bin/python" far_range.py 1e9 2e7 # ~1 min; prints N*
```
numpy only.

## Draft note to the author

(Draft only — not sent. Produced by an AI agent; not reviewed by a specialist.)

Dear Mr Stricker, an exhaustive bitset computation confirms your Conjecture 1 (2 ≤ m ≤ 5 prime powers p^k,
k ≥ 2) for all 24 ≤ n < 10^9, and a short argument with prime squares extends this to all
n < 14 638 421 388 385. In the sieved range the picture is sharper than the conjecture: every n ≥ 24 below 10^9
is a sum of at most four such prime powers except exactly 340473 and 3881313, which need five
(340473 = 2^2 + 7^2 + 2^15 + 83^2 + 67^3). So one may ask whether four summands suffice for all n > 3881313.
Code and a verification script are available.

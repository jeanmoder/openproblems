# 441741991901 — positivity of polynomial quotients of q-binomial coefficients

## Problem

**Map sentence (verbatim).** "We conjecture that, if the quotient of two q -binomial coefficients with the same top
argument is a polynomial, then it has non-negative coefficients."

**Paper.** M. Gatzweiler, C. Krattenthaler, *A positivity conjecture for a quotient of q-binomial coefficients*,
The Ramanujan Journal (2025), doi:10.1007/s11139-025-01285-2; arXiv:2502.06032v3 (read in this version).

**Exact statement recovered from the source.** With [n]_q = (1−q^n)/(1−q), [n]_q! = [n]_q…[1]_q and
[n choose k]_q = [n]_q!/([k]_q![n−k]_q!):
**Conjecture 1.** Let n, k, l be non-negative integers. If
[n choose k]_q / [n choose l]_q = [l]_q![n−l]_q! / ([k]_q![n−k]_q!) is a polynomial in q, then it has
non-negative coefficients.
Remark 2 of the paper: it is enough to consider 1 ≤ l < k ≤ n/2; the conjecture is proved there for
l = 0, 1, 2 and l = k, k−1, k−2, k−3, and "we have verified Conjecture 1 for all n ≤ 400 with the help of
Mathematica".

For 1 ≤ l < k ≤ n/2 the quotient is Q_{n,k,l}(q) = ∏_{i=n−k+1}^{n−l}(1−q^i) / ∏_{j=l+1}^{k}(1−q^j), of degree
(k−l)(n−k−l).

## Status

`evidence added` — the conjecture remains open in general. No counterexample. The exactly verified range is
extended, and together with a 2026 theorem this settles all cases with k ≤ 60.

## Result

**Headline.** By exact integer arithmetic, Conjecture 1 holds (a) for every n ≤ 500 (the authors: n ≤ 400), and
(b) for every k ≤ 60 and every n up to the bound 2k⌊(k−1)/2⌋ + k − l below which the theorem of Gatzweiler,
Levicán-Santibáñez and Yoshida does not apply. Combined with that theorem (arXiv:2603.22226, Corollary 3.10:
the conjecture is true whenever 2k⌊(k−1)/2⌋ + k − l < n) and with the cases proved in the source paper, this gives:
**Conjecture 1 is true for all triples (n, k, l) with 1 ≤ l < k ≤ n/2 and k ≤ 60** (previously this followed
only for k ≤ 20). 84 881 polynomial quotients were examined; the smallest coefficient found is 0.

Details of the computation (`qscan.py`; only triples not covered by a published proof were examined:
3 ≤ l ≤ k − 4 and n ≤ 2k⌊(k−1)/2⌋ + k − l):

| run | range | (n,k) pairs with a candidate | polynomial quotients checked | negative coefficients | largest degree | time |
|---|---|---|---|---|---|---|
| A | 2 ≤ n ≤ 400, all k ≤ n/2 | 12 988 | 22 988 | 0 | 38 760 | 596 s |
| A | 401 ≤ n ≤ 455 | 4 007 | 7 498 | 0 | 50 398 | 605 s |
| A | 456 ≤ n ≤ 500 | 3 490 | 6 175 | 0 | 60 960 | 747 s |
| B | 21 ≤ k ≤ 50, 2k ≤ n ≤ bound | 13 583 | 24 644 | 0 | 112 330 | 397 s |
| B | 51 ≤ k ≤ 56 | 5 997 | 11 121 | 0 | 159 212 | 437 s |
| B | 57 ≤ k ≤ 60 | 5 923 | 12 455 | 0 | 196 992 | 621 s |

(For k ≤ 20 the bound is at most 377, so run A covers those k completely.) In addition all polynomial quotients
with n ≤ 70 (1536 of them, every l, including the cases already proved) were computed in full by a second, slow
routine: all are palindromic with non-negative coefficients.

*Polynomiality test.* 1 − q^m = ∏_{d|m} Φ_d(q) with the Φ_d irreducible and distinct, so Q_{n,k,l} is a polynomial
iff for every d ≥ 2 the interval (n−k, n−l] contains at least as many multiples of d as (l, k].
*Positivity test.* For fixed (n, k), S_k = 1 and S_l = S_{l+1}·(1−q^{n−l})/(1−q^{l+1}) as power series with
integer coefficients, truncated at the largest half-degree needed; whenever Q_{n,k,l} is a polynomial it equals
S_l, it is palindromic (a product of Φ_d with d ≥ 2), and its coefficients of degree ≤ ⌊deg/2⌋ are inspected.

## How it was checked

* All arithmetic is exact (Python integers in numpy object arrays); no floating point.
* `verify.py` (about 80 s): for n ≤ 70 the cyclotomic criterion is compared with exact division with remainder,
  and the truncated routines (direct and incremental) with full long division on plain lists; a random sample of
  282 triples from the long runs (largest n = 3332) is recomputed directly rather than incrementally; the stored
  run summaries are re-read.
* Negative controls, to show the checker can see a negative coefficient: it reproduces coefficient by coefficient
  the four q-factorial ratios of Remark 2(5) of the paper (each has negative coefficients), Stanton's example of
  Remark 2(3) (coefficient −1 at q^7), and two counterexamples to the paper's *Conjecture 4* found on GitHub
  (see below).

## What is not done, and known limits

* No proof. Open cases: k ≥ 61 with 500 < n ≤ 2k⌊(k−1)/2⌋ + k − l and 3 ≤ l ≤ k − 4.
* Statement (b) ⇒ "true for k ≤ 60" relies on Corollary 3.10 of arXiv:2603.22226, a 2026 preprint that I did not
  check line by line, and on the cases l ≤ 2, l ≥ k − 3 proved in the source paper.
* The proved cases (l ≤ 2, l ≥ k − 3, n above the bound) were re-examined only for n ≤ 70.
* The paper's Conjectures 3 and 4 (fake Gaussian sequences) were not studied.

## Prior and related work

Searched: OpenAlex citing works (5), two web searches, arXiv and Zenodo title searches, GitHub issue and
repository search (queries: `q-binomial quotient positivity Krattenthaler`; `2502.06032`;
`Gatzweiler Krattenthaler conjecture`; `q-binomial quotient positivity` (repositories);
`Gatzweiler Krattenthaler` (repositories)). **Conjecture 1 itself is not settled anywhere I could find.**

* arXiv:2603.22226, Gatzweiler, Levicán-Santibáñez, Yoshida, *Cyclotomic generating functions, empty weighted
  complete intersections and positivity* (opened): Corollary 3.10 proves Conjecture 1 when
  2k⌊(k−1)/2⌋ + k − l < n, in particular for n ≥ k^2 — "except perhaps for finitely many choices of l, n for each k".
  This is what turns the finite computation (b) into a statement for all n.
* doi:10.5281/zenodo.21542465 (J. A. Schreib, July 2026; archive opened): Lean 4 formalization of the case
  l = k − 4, relying on a named axiom that encodes Propositions 3.3 and 3.6 of arXiv:2603.22226. Unrefereed.
* github.com/the-omega-institute/trureturing issue 20131 (22 Oct 2026; read through the public API): a registered
  attempt on Conjecture 1 that "ended without a complete proof, target counterexample, or verified prior whole
  solution". Issue 8323 there: a finite search on the symmetric Conjecture 3, no counterexample.
* The paper's **Conjecture 4** (a different, more general statement) has been refuted on GitHub:
  github.com/1337isnot1337/solved-conjectures issue 78 (20 Nov 2026) credits an earlier counterexample in the
  repository qqliu/CoPEER (public commit of 24 Oct 2026: n = 21, m = 22, a_6 = a_21 = 1, a_14 = a_18 = a_20 = 2,
  coefficient −1 at q^43), and github.com/aliromman/math pull request 36 (25 Nov 2026) gives
  (1−q^25)(1−q^36)(1−q^40)(1−q^42)/((1−q^3)(1−q^14)(1−q^18)(1−q^20)) with coefficient −1 at q^25. Both were
  recomputed here exactly and are correct. They do not touch Conjecture 1, where the exponents form intervals.
* arXiv:2610.19249 and arXiv:2610.26878 (abstracts via OpenAlex): related positivity conjectures
  (Guo–Krattenthaler; Prellberg–Stanton), not this one.

## How to reproduce

```
VENV="$PWD/results/.venv"
cd results/math3/441741991901
"$VENV/bin/python" verify.py             # ~80 s, exits 0
"$VENV/bin/python" qscan.py A 2 400      # ~10 min   (then: A 401 455, A 456 500)
"$VENV/bin/python" qscan.py B 21 50      # ~7 min    (then: B 51 56, B 57 60)
"$VENV/bin/python" qscan.py A 2 60 all   # every polynomial quotient, proved cases included
```
Each run writes `scan_<region>_<from>_<to>_<mode>.json`. numpy only.

## Draft note to the authors

(Draft only — not sent. Produced by an AI agent; not reviewed by a specialist.)

Dear Dr Gatzweiler, dear Professor Krattenthaler, an exact integer computation finds no negative coefficient in
any polynomial quotient [n,k]_q/[n,l]_q with n ≤ 500 (36 661 quotients with 3 ≤ l ≤ k−4 below the bound of
Corollary 3.10 of arXiv:2603.22226), nor in any with 21 ≤ k ≤ 60 and n up to that bound (48 220 quotients). If
that corollary is used as stated, Conjecture 1 therefore holds for all k ≤ 60 and all n. The smallest coefficient
met is 0. A verification script, with your examples from Remark 2(5) as negative controls, is available. We also
note that two counterexamples to Conjecture 4 circulate on GitHub (e.g. m = 22, exponents 3, 14, 18, 20); we
recomputed them and they are correct.

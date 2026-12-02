# 712416506302 — palindromic weight of a(n) = −a(n−1) + a(n−2) + a(n−3) mod m equals 1 iff m is prime

## Problem

**Sentence in the map (verbatim):** "We conjecture that the normalized sumof lengths of palindromic cycles equals 1 if and only if m ≥ 2 is prime."

**Paper:** M. T. Pudelko, *The Palindromic Nature of Prime Numbers*, Zenodo, concept DOI 10.5281/zenodo.18248528 (v1 of 14 Jan 2026: 10.5281/zenodo.18248529; latest version of 1 Jul 2026: 10.5281/zenodo.21115613). Both PDFs were read in full. (The map lists the source as arXiv; no arXiv record with this title was found. OpenAlex lists the paper as W7223774781; the map's id W7124165063 now resolves to the author's companion paper arXiv:2510.24882.)

**Exact statement, from the paper (identical in v1 and in the latest version).**
* Recurrence R: a_n = −a_{n−1} + a_{n−2} + a_{n−3}, computed modulo m, from every initial condition (a_0, a_1, a_2) ∈ (Z/mZ)³.
* Definition 2: every initial condition "eventually enters a periodic cycle. The period is the sequence of values that repeat."
* Definition 3: "A cycle (x_0, x_1, …, x_{p−1}) is palindromic if its reverse (x_{p−1}, …, x_0) is cyclically equivalent to the original cycle, i.e., there exists an integer j such that (x_0, x_1, …, x_{p−1}) = (x_j, x_{j−1}, …, x_{j−(p−1)}) where indices are taken modulo p."
* Definition 4: W_m = (Σ over palindromic cycles C of |C|) / m^k, with k = 3 the order of the recurrence.
* **Conjecture 1 (Main Conjecture):** for m ≥ 2, W_m = 1 ⟺ m is prime. (Verified by the author for m ≤ 101 in v1 and m ≤ 199 in the latest version.)

## Status

`solved`

## Result

The conjecture is true. More is true: there is a closed formula for W_m for every m,

    W_m = ( m − 1 + Σ_{d | m} d·φ(d) ) / m²        (φ = Euler's function),

and W_m = 1 exactly when m is prime (or m = 1). The same parametrisation proves the other modular conjectures of the paper's latest version (cycle structure at prime powers, the semiprime and prime-power weight formulas, weight preservation) and its observation that there are always exactly m² palindromic cycles.

### Proof

Fix m ≥ 1 and write Z_m = Z/mZ.

**Step 0 (what W_m counts).** The state map F(x, y, z) = (y, z, −z + y + x) on Z_m³ is a bijection, with inverse (y, z, w) ↦ (w + z − y, y, z). So every state lies on a cycle of F, every initial condition extends uniquely to a two-sided sequence (a_n), n ∈ Z, satisfying R, and that sequence is purely periodic. The cycle of Definition 2 through an initial condition is the F-orbit of its state; its length |C| is the number of states on it, which is the least period L of (a_n) (states repeat with period L iff values do). Hence the cycles partition the m³ states, Σ_{all cycles} |C| = m³, and

    W_m = #{ initial conditions whose cycle is palindromic } / m³.

By L-periodicity, Definition 3 for the cycle of (a_n) says: there is an integer j with a_i = a_{j−i} for all i ∈ Z. (Starting the cycle at another of its states replaces j by j − 2s, so this is a property of the cycle.)

**Lemma 1 (all solutions).** For (P, Q, R) ∈ Z_m³ put

    a_{2k} = P + Qk,     a_{2k+1} = R − Qk      (k ∈ Z).

This sequence satisfies R, and (P, Q, R) ↦ (a_n) is a bijection from Z_m³ onto the set of all two-sided solutions.

*Proof.* a_{n+3} + a_{n+2} − a_{n+1} − a_n for n = 2k: (R − Q(k+1)) + (P + Q(k+1)) − (R − Qk) − (P + Qk) = 0; for n = 2k+1: (P + Q(k+2)) + (R − Q(k+1)) − (P + Q(k+1)) − (R − Qk) = 0. The initial state is (a_0, a_1, a_2) = (P, R, P + Q), and (P, Q, R) ↦ (P, R, P + Q) is a bijection of Z_m³. By Step 0 solutions correspond bijectively to initial states. ∎

**Lemma 2 (which solutions are palindromic).** The solution with parameters (P, Q, R) is palindromic iff Q = 0 or gcd(Q, m) divides R − P.

*Proof.* We test a_i = a_{j−i} for all i.
* j = 2s even. For i = 2k: P + Qk = a_{2(s−k)} = P + Q(s − k), i.e. Q(2k − s) = 0 for all k; k = 0 gives Qs = 0. For i = 2k+1: R − Qk = a_{2(s−k−1)+1} = R − Q(s − k − 1), i.e. Q(s − 2k − 1) = 0 for all k; k = 0 gives Q(s − 1) = 0. Together Q = 0. Conversely Q = 0 satisfies everything. So an even j works iff Q = 0.
* j = 2s+1 odd. For i = 2k: P + Qk = a_{2(s−k)+1} = R − Q(s − k), i.e. Qs = R − P. For i = 2k+1: R − Qk = a_{2(s−k)} = P + Q(s − k), i.e. again Qs = R − P. So j = 2s+1 works iff Qs = R − P in Z_m.

Hence the solution is palindromic iff Q = 0 or R − P ∈ Q·Z_m. The subgroup Q·Z_m of Z_m is g·Z_m with g = gcd(Q, m), so the second condition says g | (R − P). ∎

**Theorem 1 (formula).** The number of initial conditions with palindromic cycle is m·(m − 1 + Σ_{d|m} dφ(d)); so W_m = (m − 1 + Σ_{d|m} dφ(d))/m².

*Proof.* Count triples (P, Q, R) with Lemma 2. Q = 0: m² triples. Q ≠ 0 with gcd(Q, m) = g (a divisor of m, g < m): there are φ(m/g) such Q, m choices of P and m/g choices of R ≡ P mod g. Total m² + m·Σ_{g|m, g<m} φ(m/g)·(m/g) = m² + m·Σ_{d|m, d>1} dφ(d) = m(m − 1 + Σ_{d|m} dφ(d)). ∎

**Theorem 2 (the conjecture).** For m ≥ 2: W_m = 1 ⟺ m is prime.

*Proof.* W_m = 1 iff every triple (P, Q, R) is palindromic. By Lemma 2 (take R − P = 1) this holds iff gcd(Q, m) = 1 for every Q ≢ 0 mod m, i.e. iff m is prime. Explicitly, if m is composite and 1 < g < m, g | m, the solution a_{2k} = gk, a_{2k+1} = 1 − gk (initial condition (0, 1, g)) lies on a non-palindromic cycle, so W_m < 1; if m is prime every Q ≠ 0 is a unit and every cycle is palindromic. ∎

### Consequences (all for every m ≥ 1; numbering of conjectures as in the latest version of the paper)

* **Periods.** From a_{n+j} = a_n: an even shift j = 2s is a period iff Qs = 0; an odd shift is a period only if Q = 0 and R = P. So the least period is 1 if Q = 0, R = P; 2 if Q = 0, R ≠ P; and 2m/gcd(Q, m) if Q ≠ 0.
* **Cycle structure.** There are m cycles of length 1, m(m−1)/2 of length 2, and, for each divisor d > 1 of m, m²φ(d)/(2d) cycles of length 2d. For m = p^k this is p^k, p^k(p^k−1)/2 and (p−1)p^{2k−1}/2 cycles of length 2p^j for each j = 1..k, for every prime p including 2 — the paper's Conjecture 2.
* **Number of palindromic cycles = m².** Of the cycles of length 2d (d > 1), exactly mφ(d)/2 are palindromic, and all cycles of length 1 and 2 are; m + m(m−1)/2 + (m/2)Σ_{d|m,d>1}φ(d) = m². (Stated as an observation in the paper.)
* **Semiprimes (Conjecture 3).** For distinct primes p, q: W_{pq} = (pq + p(p−1) + q(q−1) + pq(p−1)(q−1))/(pq)², which equals the paper's 1 − [(q(q+p−1)/p − 1)(p−1)]/(pq²) (both give (pq)²(1 − W) = (p−1)(q² + pq − q − p)).
* **Prime powers (Conjecture 4).** W_{p^k} = (p^k + (p−1)Σ_{j=1..k} p^{2j−1})/p^{2k}, which equals 1 − ((p−1)²/p^{2k−1})·[k choose 2]_p with the Gaussian binomial [k choose 2]_p = (1−p^k)(1−p^{k−1})/((1−p)(1−p²)), and tends to p/(p+1). (The PDF text layer of the paper loses the fraction bar in its formula (4); this reading reproduces the paper's stated limit and its tabulated values.)
* **Weight preservation (Conjecture 5).** For d | m, reduction mod d maps solutions mod m onto solutions mod d, commutes with the shift, and every fibre has (m/d)³ elements. The cycles mod m that reduce to a given cycle C_d are exactly the shift-orbits inside the preimage of C_d, which has ℓ_d·(m/d)³ elements; so their lengths add up to ℓ_d (m/d)³, i.e. Σ ℓ_m^{(i)}/m³ = ℓ_d/d³. The argument uses only that the state map is a bijection, so it holds for every linear recurrence of order k whose last coefficient is a unit mod m (with m^k in place of m³).

Table of W_m, the number of cycles and the cycle structure for 2 ≤ m ≤ 256: `table_m2_256.csv` (computed by brute force, independent of the formulas).

## How it was checked

`verify.py` (about 30 s) exits 0 only if all of the following hold:

1. Definition 3 applied literally to the value sequence of every cycle (pure Python), m = 2..36: W_m = 1 iff m prime; the paper's Table 1 values (7/8, 13/18, 25/32, 23/27, 18/25, 11/18 for m = 4, 6, 8, 9, 10, 12) are reproduced;
2. a second, numpy implementation (orbit labels by pointer doubling; palindromic iff the reversed state (a_0, a_{−1}, a_{−2}) is on the same orbit) agrees with 1 for m ≤ 36 and gives W_m = 1 iff m prime for all m ≤ 128;
3. Lemma 1 for all m ≤ 40 (recurrence on a window, bijection onto all m³ states);
4. Lemma 2 and the period formula for every triple (P, Q, R), all m ≤ 30, against Definition 3 applied to the explicit sequence;
5. Theorem 1 against the brute-force counts for m ≤ 128 and against the stored table for m ≤ 256;
6. the cycle structure, the m² palindromic cycles, and the paper's formulas of Conjectures 2, 3, 4;
7. the explicit non-palindromic sequence for every composite m ≤ 2000;
8. weight preservation for all 23 pairs d | m with m ≤ 18.

The separate run `pal.py 256` (7.6 min) computed W_m for all 2 ≤ m ≤ 256 by brute force: W_m = 1 for the 54 primes and W_m < 1 for the 201 composites (largest composite value 2053/2197 ≈ 0.934 at m = 169, smallest 4793/11025 ≈ 0.435 at m = 210).

## What is not done, and known limits

* The paper's Conjecture 6 (reflection symmetry P(n) = P(2 − n) of the distribution of minima for real initialisations) and its questions about fractal boundaries are about a different object and were not studied.
* The paper's open question whether R is the only recurrence with this property was not studied.
* The proof is elementary and short but has not been read by a specialist.

## Prior and related work

Searches run: OpenAlex `cites:W7223774781` (0 citing works) and `cites:W7124165063` (resolves to the companion paper; its only citing work is the paper itself); OpenAlex title search (1 hit: the paper); arXiv `ti:"Palindromic Nature of Prime Numbers"`, `all:palindromic AND all:prime AND all:recurrence`, `ti:palindromic AND abs:recurrence AND abs:prime` (0 hits each); Zenodo title search (1 hit: the paper); web searches "palindromic cycles linear recurrence modulo m prime characterization a(n) = -a(n-1) + a(n-2) + a(n-3) Pudelko" and "recurrence x^3+x^2-x-1 modulo m cycles reversal palindromic if and only if m is prime". **Nothing found** that proves or refutes the conjecture.

* M. T. Pudelko, *Modular Periodicity of Random Initialized Recurrences*, arXiv:2510.24882 (https://arxiv.org/abs/2510.24882; abstract read) — the companion paper on second-order recurrences; does not treat R.

**GitHub** (unauthenticated `api.github.com/search`, generic User-Agent, 27 Nov 2026). Issue/PR searches: `"Palindromic Nature of Prime Numbers"` (1 hit), `zenodo.18248528` (2), `Pudelko palindromic conjecture` (1), `Pudelko "palindromic" prime "order-three"` (1), `palindromic-cycle primality recurrence` (1), `"palindromic weight" recurrence prime` (1, unrelated), `"palindromic cycles" recurrence modulo prime conjecture` (2, unrelated), `"palindromic weight"` (34; first 10 read, unrelated), `"a(n) = -a(n-1) + a(n-2) + a(n-3)" palindromic` (1, unrelated), `"Modular Periodicity of Random Initialized Recurrences"` (8), `Pudelko` (721; first 10 read), `repo:the-omega-institute/trureturing Pudelko` (9, all read by title), `repo:the-omega-institute/trureturing palindromic` (82; first 10 read, about palindromes in words). Repository searches: `"Palindromic Nature of Prime Numbers"`, `Pudelko palindromic`, `palindromic weight recurrence prime`, `palindromic cycles linear recurrence modulo prime`, `2510.24882` (0 relevant hits each).
* The only items that mention this paper are in the repository the-omega-institute/trureturing: issue #22936, "Preregister: Pudelko Conjecture 1 cyclotomic recurrence period count" (https://github.com/the-omega-institute/trureturing/issues/22936, opened 27 Oct 2026; body read). It concerns Conjecture 1 of the *companion* paper arXiv:2510.24882 and cites the palindromic paper only as background ("their Conjecture 1 concerns palindromic-cycle primality"); it does not claim to settle it. The other items of that repository about this author (issue #22925 on the companion paper's weight-preservation Conjecture 7; issue #8469 and PRs #8548, #8562, #8579 on its Conjecture 8) are likewise about arXiv:2510.24882. **No earlier settlement of the Main Conjecture was found on GitHub.** (Only titles and one issue body were read; comments were not.)

## How to reproduce

```
VENV="$PWD/results/.venv"
cd results/math1/712416506302
"$VENV/bin/python" verify.py          # all checks, ~30 s
"$VENV/bin/python" pal.py 60          # brute-force table of W_m for m <= 60 (seconds); pal.py 256 took 7.6 min here (memory use not measured; arrays of 256^3 states)
```
Needs Python 3.9+ and numpy.

## Draft note to the author

(Draft only; not sent. Produced by an AI agent; not reviewed by a specialist.)

Dear Dr Pudelko — an AI system examined the Main Conjecture of "The Palindromic Nature of Prime Numbers" (W_m = 1 iff m is prime) and believes it has a short proof. Every solution of a_n = −a_{n−1} + a_{n−2} + a_{n−3} mod m is a_{2k} = P + Qk, a_{2k+1} = R − Qk, uniquely. Checking a_i = a_{j−i} for even and odd j shows the cycle is palindromic iff Q = 0 or gcd(Q, m) | (R − P). Counting gives W_m = (m − 1 + Σ_{d|m} dφ(d))/m² for all m, which is 1 exactly for primes. The same parametrisation gives your prime-power cycle structure, the semiprime and prime-power weight formulas, weight preservation, and the count m² of palindromic cycles. Brute force for m ≤ 256 agrees. This has not been checked by a human expert.

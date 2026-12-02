# 440092191603 — no pentagonal number is a product of two pentagonal numbers in two different ways (positive integers)

## Problem

**Sentence in the map (verbatim):** "Finally, we conjecture that if the domain is restricted to positive integers, then there do not exist such two different decompositions."

**Paper:** F. Wu, D. Chen, *The Decomposition of Pentagonal Numbers*, Transactions on Computational and Applied Mathematics 4 (2024) 113–118, doi:10.23977/tracam.2024.040115 (open access; PDF read in full).

**Exact statement, from the paper.** P(n) = n(3n−1)/2 (the paper's formula (2); the PDF text layer garbles it, but the paper's identity 1 + 24P(c) = (6c−1)² and its examples, e.g. P(3267) = P(15)P(180), fix it). The paper proves that P(x) = P(y)P(z) has infinitely many positive integer solutions with y, z > 1 (Theorem 1, with y = 2) and that two different decompositions exist infinitely often over the positive rationals (Theorem 2). Then:

> "Conjecture: There is no pentagonal number which has two different ways to be decomposed as the product of two non-1 pentagonal numbers, with the domain being in positive integers, i.e. there is no (x, y, z, u, v) ∈ Z₊⁵ such that P(x) = P(y)P(z) = P(u)P(v) where y, z, u, v > 1, {y, z} ≠ {u, v}."

The authors write that they "performed some numerical calculations but did not find such examples"; no search bound is given.

## Status

`evidence added`

The conjecture is neither proved nor refuted here. An exhaustive search found no counterexample in a range far beyond anything stated in the paper.

## Result

**No counterexample exists with x ≤ 1,224,746,912,634 (about 1.22·10¹²).** In that range exactly 1505 pentagonal numbers P(x) are products of two pentagonal numbers larger than 1, and each of them is so in exactly one way (up to the order of the factors). Beyond that range, all decompositions P(x) = P(y)P(z) with 2 ≤ y ≤ 10⁶ and y ≤ z ≤ 10⁴⁰ were enumerated: 27,308 of them (x up to 47 digits), and no value of x occurs twice.

Consequently any counterexample P(x) = P(y)P(z) = P(u)P(v), written with y ≤ z, u ≤ v, y < u (so that y < u ≤ v < z), must have **u > 10⁶ or z > 10⁴⁰**; in particular P(x) ≥ P(u)² forces x > 1.22·10¹².

Number of pentagonal numbers that are products of two pentagonal numbers > 1 (complete counts):

| x ≤ | 10² | 10³ | 10⁴ | 10⁵ | 10⁶ | 10⁸ | 10¹⁰ | 10¹² | 1,224,746,912,634 |
|---|---|---|---|---|---|---|---|---|---|
| count | 2 | 5 | 14 | 48 | 84 | 220 | 621 | 1456 | 1505 |

The smallest are P(82) = P(5)P(14), P(87) = P(2)P(39), P(187) = P(4)P(40), P(392) = P(7)P(47), P(477) = P(18)P(22). Side fact from the same list: no pentagonal number in the range is the square of a pentagonal number > 1 (y = z never occurs).

Files: `products_complete_x_le_1224746912634.csv` (the 1505 complete rows x, y, z) and `all_triples_y_le_1e6_z_le_1e40.csv.gz` (all 27,308 rows).

### Method, and why the enumeration is complete

24P(n) + 1 = (6n−1)². For fixed y put D = P(y), X = 6x − 1, Z = 6z − 1. Then

    P(x) = P(y)P(z)   ⟺   X² − D·Z² = 1 − D,   X ≡ Z ≡ 5 (mod 6), X, Z > 0.

For each y ≤ 10⁶ all positive solutions (X, Z) with Z ≤ 6·10⁴⁰ − 1 of this Pell-type equation are found as follows (D not a square).

1. If g = gcd(X, Z) then g² | D − 1 and (x, z) = (X/g, Z/g) is a primitive solution of x² − Dz² = m with m = −(D − 1)/g².
2. Let (x, z) be primitive with x, z > 0, and Q₀ = |m|. A common prime factor of z and Q₀ would divide x, so gcd(z, Q₀) = 1 and r ≡ −x·z⁻¹ (mod Q₀), 0 ≤ r < Q₀, is defined; r² ≡ D ≡ 1 (mod Q₀). A = (x + rz)/Q₀ is an integer, and gcd(A, z) = 1 because x = Q₀A − rz. With ω = (r + √D)/Q₀,
   |A/z − ω| = |x − z√D|/(Q₀z) = 1/(z(x + z√D)) < 1/(2z²), since √D > 2.
   By Legendre's theorem A/z is a convergent of the continued fraction of ω.
3. So: for every g with g² | D − 1 and every square root r of 1 modulo Q₀ = (D − 1)/g², expand ω = (r + √D)/Q₀ with the exact integer recurrences (P_{i+1} = a_iQ_i − P_i, Q_{i+1} = (D − P_{i+1}²)/Q_i, a_i = ⌊(P_i + √D)/Q_i⌋), and for each convergent A_i/B_i with gB_i within the bound test x = Q₀A_i − rB_i, z = B_i in x² − Dz² = m. Every solution is produced by step 2; every reported triple is re-verified as P(x) = P(y)P(z) in exact integers.
4. D − 1 = (3y + 2)(y − 1)/2 is factored by trial division; the square roots of 1 mod Q₀ come from the Chinese remainder theorem.
5. D is a perfect square for y = 81, 7921 and 776161 in the range (P(81) = 99², P(7921) = 9701², P(776161) = 950599²); then X² − s²Z² = 1 − s² factors as (sZ − X)(sZ + X) = s² − 1 and is solved by listing divisors.

A collision search on x over all rows then looks for two different decompositions.

**Why the first claim is complete.** If P(x) = P(u)P(v) with 2 ≤ u ≤ v, then P(u)² ≤ P(x). So for P(x) < P(10⁶ + 1)², i.e. x ≤ 1,224,746,912,634, every decomposition has smaller index u ≤ 10⁶ and larger index v ≤ x < 10⁴⁰, hence is in the list.

### Why a proof was not attempted

The set of solutions is the intersection of infinitely many Pell-type conics; I know of no method that would bound it. Heuristically the pentagonal numbers that are products are very sparse (1505 among the first 1.2·10¹² pentagonal numbers, growing roughly like x^0.2 in the table above), so a coincidence of two decompositions at large x is unlikely; this is a heuristic, not an argument.

## How it was checked

`verify.py` (4 s) exits 0 only if:

* **A. direct division (no Pell theory):** for every x ≤ 1,500,000 and every y ≥ 2 with P(y)² ≤ P(x), test P(y) | P(x) and whether the quotient is pentagonal: 91 decompositions, no x twice, identical to the stored list on that range;
* **B. all pairs:** every pair 2 ≤ y ≤ z ≤ 2500 tested with Python integers: 62 pentagonal products, identical to the stored list;
* **C. Pell enumeration re-run** for y ≤ 1500, z ≤ 10⁴⁰: 3182 decompositions, identical to the stored list;
* **D. stored lists:** all 27,308 rows satisfy P(x) = P(y)P(z) with 2 ≤ y ≤ z; all x are distinct; the "complete" file is exactly the part with x ≤ 1,224,746,912,634, and that number is the largest x with P(x) < P(10⁶+1)²;
* the paper's three examples with positive indices are in the list.

One-off larger cross-check (`brute_pairs_numpy.py 40000`, 3 s): all 799,980,000 pairs 2 ≤ y ≤ z ≤ 40,000 tested directly with exact 64-bit arithmetic: 201 pentagonal products, identical to the stored list restricted to z ≤ 40,000.

Production run: `pent.py` over y = 2..10⁶ in five chunks (y ≤ 50,000; ≤ 100,000; ≤ 400,000; ≤ 700,000; ≤ 1,000,000), run in parallel; the three large chunks each took roughly 20 minutes (not timed precisely).

## What is not done, and known limits

* **The conjecture is not proved.** Only the absence of counterexamples in the stated range is established.
* Completeness of the large enumeration rests on the argument above (Legendre's theorem) and on the implementation; it is cross-validated against brute force only for x ≤ 1.5·10⁶, for pairs up to 40,000, and by re-running a sub-range. An implementation error affecting only large y would not be caught by these checks.
* Only positive indices are treated, as in the conjecture; the paper's examples with negative indices (generalised pentagonal numbers) are outside it.
* Not reviewed by a specialist.

## Prior and related work

Searches run: OpenAlex `cites:W4400921916` (0 citing works); web searches "product of two pentagonal numbers is a pentagonal number two different ways decomposition pentagonal numbers Chen Cai triangular numbers analog conjecture Wu" and "pentagonal numbers product of two pentagonal numbers pentagonal Pell equation P(x) = P(y)P(z) two decompositions"; arXiv `ti:"pentagonal numbers"` (23 hits, none about products of pentagonal numbers); Zenodo title search (1 unrelated hit); GitHub issue/PR searches `"Decomposition of Pentagonal Numbers"` and `pentagonal numbers product "two different" decompositions conjecture Wu Chen`, repository search `pentagonal numbers product decomposition conjecture` (0 hits each). Nothing found that proves or refutes the conjecture.

* The web searches returned two OEIS entries (**snippets only**: oeis.org answered HTTP 403 to automated access, so the entries were not opened and their terms were not compared with the list here): A188663, "Pentagonal numbers that are the product of two pentagonal numbers greater than 1", with the example 11310 = pen(87) = pen(2)·pen(39); and A374372, pentagonal numbers that are products of smaller pentagonal numbers, whose snippet mentions 10045 = 35 × 287 and the generalized Pell equation obtained by fixing one factor — the same first term and the same method as here. Neither snippet addresses two different decompositions.
* D. Chen, T. Cai, *The decomposition of triangular numbers*, Rocky Mountain J. Math. (2013), is the triangular-number analogue cited by the paper (not opened in this session; cited from the paper's reference list).

## How to reproduce

```
VENV="$PWD/results/.venv"
cd results/math1/440092191603
"$VENV/bin/python" verify.py                       # 4 s
"$VENV/bin/python" brute_pairs_numpy.py 40000      # 3 s
# full run (roughly one CPU-hour, not timed precisely; writes y,z,x lines; can be split by y-range):
"$VENV/bin/python" pent.py 2 1000000 40 /path/to/triples.csv
```
Needs Python 3.9+ and numpy.

## Draft note to the authors

(Draft only; not sent. Produced by an AI agent; not reviewed by a specialist.)

Dear Dr Wu and Dr Chen — an AI system tested the conjecture at the end of "The Decomposition of Pentagonal Numbers" (no pentagonal number is a product of two pentagonal numbers > 1 in two different ways, in positive integers). It did not find a proof. An exhaustive search found no counterexample: for every x ≤ 1,224,746,912,634 the number P(x) has at most one such decomposition (1505 pentagonal numbers in that range have exactly one), and among all 27,308 decompositions P(x) = P(y)P(z) with 2 ≤ y ≤ 10⁶, y ≤ z ≤ 10⁴⁰ no x repeats. The search solves X² − P(y)Z² = 1 − P(y) for each y by continued fractions and was cross-checked by brute force on smaller ranges. The list of decompositions is available. This has not been checked by a human expert.

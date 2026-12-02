# 713361938007 — iterated harmonic numbers are never integers (except h_j(1) = 1)

## Problem

**Sentence in the map (verbatim):** "After reviewing the proof that only the first harmonic number is an integer and providing some numeric evidence, we conjecture the same result holds for all iterated harmonic numbers."

**Paper:** J. M. Ash, M. Ash, R. Ash, N. G. McNew, Á. Plaza, *Iterated Harmonic Numbers*, College Mathematics Journal (2026), doi:10.1080/07468342.2026.2621673 (paywalled; not opened). Read instead: the arXiv version arXiv:2303.02832v2 (11 Apr 2023; authors J. M. Ash, M. Ash, R. Ash, Á. Plaza), in full. The published version may differ from it in details I could not see.

**Exact statement, from arXiv:2303.02832v2.** h_1(n) = Σ_{k=1}^n 1/k, and for every integer j ≥ 2

    h_j(n) = Σ_{k=1}^{n} 1 / ( k · h_1(k) · h_2(k) ⋯ h_{j−1}(k) ).

**Conjecture 3:** "For each integer j ≥ 2, the only jth iterated harmonic number that is an integer is h_j(1)."

The paper's evidence: for j = 2, p-adic valuations of the denominator of h_2(n) for n ≤ 27,477; for j = 3, the 2-adic valuation for n ≤ 2000.

**These are not the hyperharmonic numbers.** The hyperharmonic numbers of Conway and Guy are iterated *partial sums*, H_n^{(r)} = Σ_{k≤n} H_k^{(r−1)}; for those, integers do exist (D. C. Sertbaş, *Hyperharmonic integers exist*, C. R. Math. 358 (2020) 1179–1185, doi:10.5802/crmath.137). The paper discusses this in its Section 6 and treats the two families as different. Sertbaş's examples say nothing about h_j.

## Status

`evidence added`

The conjecture is not proved (for any j). What is established is its truth for all j ≥ 2 on explicit, very large finite ranges of n, by rigorous computer-assisted bounds, plus a reduction for j = 2.

## Result

**Theorem (finite ranges).**
1. j = 2: h_2(n) is not an integer for 2 ≤ n < 197,024,156,667,185,969,386,432,241 (≈ 1.97·10²⁶). In this range h_2 passes the integers 2, 3, 4 without hitting them: h_2(11) < 2 < h_2(12), h_2(2196) < 3 < h_2(2197), h_2(3,271,539,376) < 4 < h_2(3,271,539,377), and h_2(n) < 5.
2. j = 3: h_3(n) is not an integer for 2 ≤ n < 10⁴³⁰ (h_3(768) < 2 < h_3(769), and h_3(n) < 3 for n < 10^430.11).
3. Every j ≥ 4: 1 < h_j(n) < 2 for 2 ≤ n < 10^105.7. (Individually: h_5(n) < 2 for n < 10^(4.27·10⁷¹), and the bound for h_6 is a triple exponential.)

So for every j ≥ 2 there is no integer value h_j(n) with 2 ≤ n ≤ 1.97·10²⁶. The paper's ranges were n ≤ 27,477 (j = 2) and n ≤ 2000 (j = 3).

**Where a counterexample could still be.** h_j is strictly increasing in n, so each integer m is reached at most once; an integer value can occur only at the single index where h_j passes m. For j = 2 the next candidate is m = 5 at one index n between 1.9702415666·10²⁶ and 1.9702415695·10²⁶; for j = 3, m = 3 near n ≈ 10⁴³⁰; for j = 4, m = 2 near n ≈ 10^105.7.

**By-products.**
* lim_{n→∞} (h_2(n) − ln ln n) lies in [0.88711857458834, 0.88711857460874] (rigorous enclosure; the abstract of the published version quotes 0.887118…). Likewise every limit point of h_3(n) − ln ln ln n lies in [0.94770066, 0.94770073].
* **Reduction for j = 2 (Lemma A below).** If v_p(h_2(p−1)) < 0 for every odd prime p, then Conjecture 3 holds for j = 2. This p-adic condition was verified in exact arithmetic for all 3244 odd primes p < 30,000 (the valuation is −2 except for p = 3, where it is −1, and p = 16843, where it is −3), which gives a second, purely arithmetic proof that h_2(n) ∉ Z for 2 ≤ n ≤ 59,977.

### Proofs

**Basic facts.** (F1) h_j(n) − h_j(n−1) = 1/(n h_1(n)⋯h_{j−1}(n)) > 0, so h_j is strictly increasing in n and h_j(n) > h_j(1) = 1 for n ≥ 2. (F2) Since every h_i(k) ≥ 1, the k-th term of h_{j+1} is the k-th term of h_j divided by h_j(k) ≥ 1; hence h_{j+1}(n) ≤ h_j(n). (F3) h_j(2) = (j+2)/(j+1), by induction: h_j(2) = 1 + 1/(2·∏_{i<j}(i+2)/(i+1)) = 1 + 1/(j+1).

**Step A (n ≤ 10⁶, j ≤ 8; `harm.small_range`).** All h_j(n) are enclosed between two integers scaled by 2²⁵⁶, using only integer additions and floor/ceiling divisions: 1/k ∈ [⌊2²⁵⁶/k⌋, ⌈2²⁵⁶/k⌉]·2⁻²⁵⁶, and the k-th term of level j+1 is the k-th term of level j divided by h_j(k), with the lower bound obtained from (lower)/(upper) rounded down and the upper bound from (upper)/(lower) rounded up. At n = 10⁶ the enclosures have width below 3·10⁻⁷¹. For every 2 ≤ n ≤ 10⁶ and 2 ≤ j ≤ 8 the enclosure contains no integer; the only integers passed are 2 (n = 12) and 3 (n = 2197) for j = 2 and 2 (n = 769) for j = 3. The closest approach to an integer is 2.2·10⁻⁵ (j = 2, n = 2196) and 4.6·10⁻⁶ (j = 3, n = 768). Values at n = 10⁶: h_2 = 3.5538415670…, h_3 = 2.2157298427…, h_4 = 1.7654177280…, h_5 = 1.5487653335…

**Lemma E (envelopes for n ≥ a).** Let γ be Euler's constant, a ≥ 1, and define on [a, ∞)

    l_1(x) = ln x + γ,              u_1(x) = ln x + γ + 1/(2a),
    l_j(x) = ln l_{j−1}(x) + C_j,   u_j(x) = ln u_{j−1}(x) + D_j      (j ≥ 2),
    C_j = h_j(a) − ln u_{j−1}(a+1),   D_j = h_j(a) − ln l_{j−1}(a).

If l_j(a) > 0 for all j considered, then l_j(n) ≤ h_j(n) ≤ u_j(n) for all integers n ≥ a.

*Proof.* j = 1: the sequence H_n − ln n decreases and H_n − ln n − 1/(2n) increases (because 1/(n+1) < ln(1+1/n) < (1/n + 1/(n+1))/2, the second inequality being the trapezoid bound for the convex function 1/x), and both tend to γ; so ln n + γ < H_n < ln n + γ + 1/(2n) ≤ ln n + γ + 1/(2a). Induction: all l_i, u_i are positive and increasing on [a, ∞), l_i ≤ u_i (because C_i ≤ D_i), and by the chain rule l_j′ = 1/(x l_1 ⋯ l_{j−1}), u_j′ = 1/(x u_1 ⋯ u_{j−1}). For k > a the k-th term t of h_j satisfies 1/(k u_1(k)⋯u_{j−1}(k)) ≤ t ≤ 1/(k l_1(k)⋯l_{j−1}(k)) by the induction hypothesis. Both bounding functions are positive and decreasing, so comparing sums with integrals,
h_j(n) − h_j(a) ≤ ∫_a^n dx/(x l_1⋯l_{j−1}) = ln l_{j−1}(n) − ln l_{j−1}(a) ≤ ln u_{j−1}(n) − ln l_{j−1}(a), and
h_j(n) − h_j(a) ≥ ∫_{a+1}^{n+1} dx/(x u_1⋯u_{j−1}) = ln u_{j−1}(n+1) − ln u_{j−1}(a+1) ≥ ln l_{j−1}(n) − ln u_{j−1}(a+1). ∎

Since u_j is increasing and explicit, "u_j(x) = m" is solved by j−1 exponentials; for a ≤ n < x one gets h_j(n) < m. With a = 10⁶ and the enclosures of Step A (constants evaluated with 60-digit arithmetic and a safety margin of 10⁻⁴⁰): h_2(n) < 4 for n < 10^9.5147 = 3.2715·10⁹; h_3(n) < 3 for n < 10^430.11; h_4(n) < 2 for n < 10^105.707; h_5(n) < 2 for n < 10^(4.2759·10⁷¹). Parts 2 and 3 of the theorem follow with Step A, (F1) and (F2): e.g. for j ≥ 4 and 2 ≤ n < 10^105.7, 1 < h_j(n) ≤ h_4(n) < 2.

**Step C (the passage of h_2 through 4; `harm.crossing_j2`).** Lemma E alone leaves a window 3,271,535,029 < n < 3,271,544,332 in which h_2 passes 4. It is resolved by an exact computation up to that point, using no logarithms:
* 1/k = q1/2⁵⁸ + q2/2⁸⁸ + q3/2¹¹⁸ + ρ with integers q1, q2, q3 obtained by exact 64-bit divisions and 0 ≤ ρ < 2⁻¹¹⁸; the three limb sums are exact 64-bit integers (no overflow for n < 2³³), so H_k is known up to k·2⁻¹¹⁸ < 2⁻⁸⁵;
* the double t̃_k = 1 ⊘ (k ⊗ H̃_k), where H̃_k is the limb sum converted to double, differs from t_k = 1/(k H_k) by a relative error below 8·10⁻¹⁶: three integer-to-double conversions (each at most 2⁻⁵² relative, even if the conversion truncated), two additions, one multiplication and one division (each at most 2⁻⁵³), all other operations being exact scalings by powers of two; this gives at most 6.9·10⁻¹⁶;
* ⌊t̃_k·2⁸⁶⌋ is summed exactly in integers for 10⁶ < k ≤ n; with h_2(10⁶) from Step A this yields a rigorous enclosure of h_2(n) of width below 10⁻¹⁵.

Result: n* = 3,271,539,377 is the first n with h_2(n) ≥ 4, with 4 − h_2(n*−1) ≥ 1.292·10⁻¹¹ and h_2(n*) − 4 ≥ 6.69·10⁻¹³, i.e. about 17,000 and 880 times the enclosure width 7.6·10⁻¹⁶. Applying Lemma E with base point a = n* gives h_2(n) < 5 for all n < 197,024,156,667,185,969,386,432,241, and the enclosure of the limit constant. This proves part 1.

**Lemma A (j = 2, p-adic).** Let p be an odd prime and p − 1 ≤ n ≤ 2p − 1. Then h_2(n) − h_2(p−1) is p-integral. Hence if v_p(h_2(p−1)) < 0, then h_2(n) ∉ Z for all such n.

*Proof.* For p ≤ k ≤ 2p − 1, H_k = 1/p + (sum of 1/i over i ≤ k, i ≠ p), and the second part is p-integral; so v_p(H_k) = −1 and v_p(kH_k) ≤ 0, i.e. 1/(kH_k) is p-integral. ∎

By Bertrand's postulate every n ≥ 2 satisfies p − 1 ≤ n ≤ 2p − 2 for the largest prime p ≤ n + 1 (which is odd). So Conjecture 3 for j = 2 follows from: (S) v_p(h_2(p−1)) < 0 for every odd prime p. Only the k < p for which p divides the numerator of H_k contribute to the negative part of h_2(p−1) = Σ_{k<p} 1/(kH_k); k = p − 1 always does (with p² | numerator for p ≥ 5, Wolstenholme), and (S) fails only if these finitely many p-adic contributions cancel. `padic.py` evaluates them modulo p⁸: (S) holds for all odd p < 30,000; 1244 of these primes have further such k < p − 1, and no cancellation occurs (`padic_table.csv`). I could not prove (S) in general.

## How it was checked

`verify.py` (11 s; `--full` adds the complete Step C, about 100 s) exits 0 only if:

1. exact rationals (j ≤ 7, n ≤ 9 and j ≤ 4, n ≤ 24): no integer for n ≥ 2, (F1)–(F3);
2. Step A is recomputed for n ≤ 10⁶, j ≤ 8 and agrees with the exact rationals, with an independent 50-digit mpmath computation for n ≤ 3000, and with the stored `harm_results.json`;
3. the bounds on H_n and Lemma E are tested on data: envelopes built at the base point 10³ enclose the rigorous values at 10⁴, 10⁵, 10⁶ for all j ≤ 8;
4. the quoted exponents 9.51, 430.1, 105.7 and 4.27·10⁷¹ are recomputed;
5. the error model of Step C: the exact-limb enclosure at n = 1.2·10⁶ contains the Step A value; on 3000 values of k the observed relative error of t̃_k is at most 2.4·10⁻¹⁶ (bound used: 8·10⁻¹⁶);
6. **independent method for the passage through 4:** the Euler–Maclaurin formula with 40-digit arithmetic (digamma function, numerical quadrature) gives 4 − h_2(n*−1) = 1.2924·10⁻¹¹ and h_2(n*) − 4 = 6.698·10⁻¹³ at n* = 3,271,539,377, consistent with the exact computation; the bound 1.97·10²⁶ and the constant are recomputed;
7. (S) for all 302 odd primes p < 2000, with an exact rational cross-check for p < 140.

Production runs: `run_harm.py` (108 s: Step A 9 s, Step C 99 s) and `padic.py 30000` (40 s).

## What is not done, and known limits

* **Conjecture 3 remains open for every j.** The results are finite-range statements; they do not exclude an integer value at the (single) later index where h_j passes the next integer.
* The published journal version was not accessible; the conjecture and definitions are from arXiv v2. If the published version restricts or changes the conjecture, this report does not reflect it.
* Rigour of the computer-assisted parts: Step A uses only integer arithmetic. Lemma E's constants and the final exponents are evaluated with mpmath at 60 digits with a 10⁻⁴⁰ safety margin, not with interval arithmetic (**UNSURE:** this assumes mpmath's log, exp and Euler constant are correct to 40 digits, which I did not prove). Step C assumes IEEE-754 behaviour of numpy's float64 operations and exactness of its uint64 operations on this machine; it is confirmed independently by the (non-rigorous but 40-digit) Euler–Maclaurin computation.
* The passage of h_2 through 5 (one index near 1.97·10²⁶) was not resolved; it would need about 30 significant digits of h_2 at that size.
* (S) is verified only for p < 30,000 and not proved.
* Not reviewed by a specialist.

## Prior and related work

Searches run: OpenAlex `cites:W7133619380` (0 citing works); web searches "iterated harmonic numbers Ash Plaza McNew integer conjecture h_2(n) / second iterated harmonic never an integer" and "iterated harmonic numbers College Mathematics Journal 2026 Ash McNew Plaza h_j(n) integer conjecture proof OR counterexample"; arXiv `ti:"iterated harmonic"` (3 hits: the paper itself and two unrelated) and `ti:"harmonic numbers" AND abs:"never an integer"` (0); Zenodo title search (0); GitHub issue/repository searches `"iterated harmonic numbers"`, `2303.02832`, `iterated harmonic numbers` (0 hits each). Nothing found that proves, refutes or extends the conjecture.

* arXiv:2303.02832v2 (https://arxiv.org/abs/2303.02832) — the source; PDF read.
* D. C. Sertbaş, *Hyperharmonic integers exist*, C. R. Math. 358 (2020) 1179–1185, doi:10.5802/crmath.137 (Crossref record with abstract opened): infinitely many hyperharmonic integers exist, refuting a conjecture of Mező — about the Conway–Guy hyperharmonic numbers, a different family (see above).
* A repository record of the published version (accedacris.ulpgc.es, handle 10553/160175) appeared in the web search (**snippet only**).

## How to reproduce

```
VENV="$PWD/results/.venv"
cd results/math1/713361938007
"$VENV/bin/python" verify.py            # 11 s
"$VENV/bin/python" verify.py --full     # also repeats the exact search for the passage through 4 (about 2 min)
"$VENV/bin/python" run_harm.py /path/harm_results.json    # all numbers of this report, about 2 min
"$VENV/bin/python" padic.py 30000 /path/padic_table.csv   # 40 s
```
Needs Python 3.9+, numpy and mpmath.

## Draft note to the authors

(Draft only; not sent. Produced by an AI agent; not reviewed by a specialist.)

Dear authors of "Iterated Harmonic Numbers" — an AI system worked on your Conjecture 3 (arXiv:2303.02832v2). It has no proof. It can report rigorous finite-range results: h_2(n) is not an integer for 2 ≤ n < 1.97·10²⁶ (it passes 2, 3, 4 between n = 11/12, 2196/2197 and 3271539376/3271539377); h_3(n) is not an integer for 2 ≤ n < 10⁴³⁰; and 1 < h_j(n) < 2 for all j ≥ 4 and 2 ≤ n < 10¹⁰⁵. The method is interval arithmetic up to 10⁶ plus explicit two-sided bounds of the form h_j(n) ≈ ln(…ln(ln n + γ)…) + constants. A by-product is lim(h_2(n) − ln ln n) = 0.88711857459…; also, for j = 2 the conjecture would follow from v_p(h_2(p−1)) < 0 for all odd primes p, checked for p < 30,000. This has not been checked by a human expert.

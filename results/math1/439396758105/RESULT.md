# 439396758105 — every prime has an Erdős–Straus solution of "Type A" or "Type B"

## Problem

**Sentence in the map (verbatim):** "Finally we conjecture that every prime number has at least one solution of Type A or B and we associate a congruence and a general polynomial to each Type of solution."

**Paper:** M. A. Lopez, *A Complete Congruence System for the Erdos-Straus Conjecture*, arXiv:2404.01508v3 (15 Apr 2024); PDF read in full.

**Exact statement, from the paper.**
* Definition 3 (Type A): a ∈ N has a solution of Type A if there are d, u, v ∈ N with 4/a = 1/(du) + 1/(dv) + 1/(duv).
* Definition 4 (Type B): a ∈ N has a solution of Type B if there are d, u, v ∈ N with 4/a = 1/(duv) + 1/(dua) + 1/(dva).
* Theorem 7: a prime p has a Type A solution iff there are d, n ∈ N with p ≡ −4d (mod 4dn − 1). Theorem 4: a prime p has a Type B solution iff there are d, n ∈ N with p ≡ −n (mod 4dn − 1).
* **Conjecture 1:** "Let be p ∈ N prime, then exists d, n ∈ N such that p ≡ −4d (mod 4dn − 1) or p ≡ −n (mod 4dn − 1). If this result is true, then this congruence system covers all primes and the Erdos-Straus conjecture is true."
* The paper reports a verification "for any prime number less than or equal to 104729", i.e. the first 10,000 primes.

## Status

`evidence added`

A proof is **not feasible here**: Conjecture 1 implies the Erdős–Straus conjecture (open since 1948), as the paper itself says. No counterexample exists below 10¹¹.

## Result

**Every prime p < 10¹¹ (all 4,118,054,813 of them) satisfies Conjecture 1.** For each of them a pair (d, n) with p ≡ −4d or p ≡ −n (mod 4dn − 1) exists with dn ≤ 18,270. The paper's verification covered the first 10⁴ primes (p ≤ 104,729); this extends it by a factor of about 10⁶ in p.

Details:

* The largest value of the *smallest* product dn that works is 18,270, attained at p = 55,513,585,339 (Type B, d = 290, n = 63, modulus 73,079). Among primes p ≡ 1 (mod 24), the only class that is not trivial (see below), the largest is 13,234 at p = 45,894,591,961 (Type A, d = 26, n = 509). `hardest_primes.csv` lists the 100 hardest primes.
* Number of primes below 10¹¹ **not** covered by any pair with dn ≤ K (file `sieve_summary.json`):

| K | 1 | 2 | 3 | 5 | 10 | 20 | 50 | 100 | 200 | 400 | 600 | 18,270 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| not covered | 2,059,018,669 | 1,029,500,143 | 720,643,900 | 300,255,283 | 113,727,594 | 53,150,854 | 10,408,661 | 3,119,517 | 739,126 | 157,676 | 59,929 | 0 |

* The exhaustive fallback search (a complete decision procedure for one prime, see below) was never needed: every prime was covered by a small modulus.

**Easy classes (rigorous, elementary).** The conjecture holds for every prime p ≢ 1 (mod 24), with explicit pairs:
* p = 2: d = n = 1 (2 ≡ −4 mod 3);
* p ≡ 3 (mod 4): (d, n) = ((p+1)/4, 2), because 4dn − 1 = 2p + 1 = p + 4d;
* p ≡ 2 (mod 3): d = n = 1, because 3 | p + 4;
* p ≡ 5 (mod 8): (d, n) = ((p+3)/8, 1), because p + 4d = 3(p+1)/2 = 3(4dn − 1).

These four cases leave exactly p ≡ 1 (mod 8) and p ≡ 1 (mod 3), i.e. p ≡ 1 (mod 24). So Conjecture 1 is equivalent to its restriction to primes p ≡ 1 (mod 24) — the same residue class in which the Erdős–Straus conjecture itself is open. (The paper states the p ≢ 1 (mod 24) case with reference to its predecessor arXiv:2206.10319; the explicit pairs above were derived and machine-checked here.)

**Checks of the paper's own statements** (complete searches): among the first 10⁴ primes, exactly 193, 2521 and 66529 have no Type A solution (the paper names these three); 23929 and 83449 have no Type B solution (as stated; in all, 15 of the first 10⁴ primes have none: 3, 7, 31, 79, 127, 199, 409, 577, 2719, 5569, 8191, 9601, 23929, 83449, 102001); 2521 has a single Type B solution with moduli 87 and 1275 (as stated). One small discrepancy: the paper says 83449 "has only two Type A solutions"; the complete search finds four pairs (d, n) = (13, 146), (17, 10), (53, 5), (321, 6), giving four different triples (du, dv, duv). This does not affect the conjecture.

### Method

*Bulk sieve.* For N = dn = 1, 2, 3, … the modulus is M = 4N − 1 and the admissible residues are −n and −4d for all factorisations N = dn. All primes of a segment are held in a numpy array; for each M the covered primes are removed. Stage 1 uses N ≤ 600, stage 2 (on the survivors) N ≤ 20,000.

*Complete single-prime search* (used for validation; provably decides existence).
* Type B: (4dn − 1) | (p + n). With q = (p + n)/(4dn − 1) one has p + q = n(4dq − 1), so n and q play symmetric roles and one may assume n ≤ q; then p + n ≥ n(4n − 1), i.e. 4n² − 2n ≤ p. For each such n, look for a divisor M ≡ −1 (mod 4n) of p + n.
* Type A: (4dn − 1) | (p + 4d). With M = 4dn − 1, q = (p + 4d)/M and 4d ≤ M + 1: M(q − 1) ≤ p + 1. So either q ≤ Q := ⌊√p⌋ + 1, in which case p + q = 4d(qn − 1) and one looks for a divisor D ≡ −1 (mod q) of (p + q)/4; or M ≤ (p + 1)/Q, a finite list of pairs (d, n).

## How it was checked

`verify.py` (2 s) exits 0 only if:

1. the complete searches agree with naive brute force over all (d, n) for every integer 2 ≤ a < 400;
2. **definition check:** for all 430 primes p < 3000, the congruence criteria agree with a direct search, in exact rational arithmetic, for solutions of the two shapes 4/p = 1/(du) + 1/(dv) + 1/(duv) and 4/p = 1/(duv) + 1/(dup) + 1/(dvp);
3. the paper's statements about the first 10⁴ primes listed above;
4. the explicit pairs for p ≢ 1 (mod 24), all primes < 10⁶;
5. **second method on a reduced range:** for each of the 216,816 primes p < 3·10⁶ a plain per-prime loop over dn = 1, 2, … finds a cover, the vectorised sieve leaves no survivor, and both identify the same hardest prime (p = 2,031,121, dn = 1403);
6. the 40 hardest stored primes are prime, their stored (d, n) is a cover and no smaller dn is; the four production runs add up to π(10¹¹) = 4,118,054,813 primes with no counterexample.

Production runs (`run_sieve.py`): [2, 10¹⁰) in 69 s, and [10¹⁰, 4·10¹⁰), [4·10¹⁰, 7·10¹⁰), [7·10¹⁰, 10¹¹) in 458 s, 476 s and 484 s. The total number of primes found, 4,118,054,813, is the standard tabulated value of π(10¹¹) (quoted from memory, not re-fetched in this session).

## What is not done, and known limits

* **No proof.** A proof would prove the Erdős–Straus conjecture. Nothing here bears on primes ≥ 10¹¹.
* The headline rests on one implementation of the bulk sieve; it was re-derived by a second method only for p < 3·10⁶ and spot-checked on the hardest primes.
* I did not determine whether the published verifications of the Erdős–Straus conjecture itself (up to 10¹⁷, Salez, arXiv:1406.6307; 10¹⁸ according to a search snippet for arXiv:2509.00128) already imply Conjecture 1 in that range; this would require matching their modular identities with Types A and B, which was not done.
* Not reviewed by a specialist.

## Prior and related work

Searches run: OpenAlex `cites:W4393967581` (1 citing work, abstract read); arXiv `ti:"Erdos-Straus"` (9 hits, abstracts of the recent ones read); Zenodo title search (4 hits, descriptions read); web searches "Erdős–Straus conjecture Type A Type B solutions Lopez complete congruence system 4dn-1 conjecture every prime verification" and "Erdős-Straus prime p ≡ −n (mod 4dn − 1) … type II solutions with a=1 or c=1 every prime computational verification 10^11"; GitHub issue/PR searches `2404.01508` (2 hits) and `Erdos-Straus "Type A" "Type B" Lopez conjecture` (2 hits), repository search `Erdos-Straus Type A Type B congruence` (0). Nothing found that proves or refutes Conjecture 1, or verifies it beyond small ranges.

* Citing work: *Sieve dimension and search depth for the Erdős-Straus conjecture, n ≡ 1 (mod 24)*, arXiv:2608.24035 (abstract read via OpenAlex). It studies primes for which no coprime pair 1 ≤ u, a ≤ J admits a divisor s | an + u with s ≡ −1 (mod 4ua); in that language Type B is a = 1 and Type A is u = 1 (my reading, from the congruences). It gives density bounds for bounded J and states that the conjecture itself remains open; it does not settle Conjecture 1.
* M. A. Lopez, arXiv:2206.10319 (the predecessor; listed, not opened).
* S. E. Salez, arXiv:1406.6307 (abstract read): Erdős–Straus verified up to 10¹⁷ with seven modular equations.
* E. Dyachenko, arXiv:2511.07465 (abstract read): claims a constructive representation 4/P = 1/A + 1/(bP) + 1/(cP) for every prime P ≡ 1 (mod 4), which would be a proof of the Erdős–Straus conjecture; I did not assess it and it is not about Types A/B.
* B. Ghermoul, arXiv:2508.07383 and X. Jiang, arXiv:2609.09204 (abstracts read): related parametrisations and counts of Type I/II solutions; neither addresses Conjecture 1.
* Zenodo records 10.5281/zenodo.18229826, 22883469, 22883470, 22131880 (descriptions read): general Erdős–Straus material, not Conjecture 1.
* GitHub, hidenori-endo/science-researcher, issue #117 and pull request #134 (https://github.com/hidenori-endo/science-researcher/pull/134, opened 22 Aug 2026; bodies read): an AI-agent research log on Erdős–Straus that identifies its own divisor condition with Lopez's congruence (B), lists the primes below 20,000 without it as 3, 7, 31, 79, 127, 199, 409, 577, 2719, 5569, 8191, 9601 — the same twelve primes found here — remarks that Lopez's conjecture is strictly stronger than Erdős–Straus, and reports that it is "not refuted" for p < 20,000 within its search limits. It does not settle the conjecture. The second hit of the other query (1337isnot1337/solved-conjectures, issue #156; body and all 148 comments scanned for "Straus", "Lopez", "2404.01508") is unrelated (a different López).
* From the web searches (**snippets only**, not opened): arXiv:2509.00128, *Further verification and empirical evidence for the Erdős-Straus conjecture* (verification of Erdős–Straus itself up to 10¹⁸ by residue-class filtering), and arXiv:2605.23601 (X. Xu, congruence classes and "tame" solutions). Neither snippet mentions Types A/B.

## How to reproduce

```
VENV="$PWD/results/.venv"
cd results/math1/439396758105
"$VENV/bin/python" verify.py                                   # 2 s
"$VENV/bin/python" run_sieve.py 2 10000000000 /path/out.json   # all primes below 10^10, about 70 s
"$VENV/bin/python" run_sieve.py 10000000000 40000000000 /path/out2.json   # about 8 min; similarly up to 10^11
```
Needs Python 3.9+ and numpy.

## Draft note to the author

(Draft only; not sent. Produced by an AI agent; not reviewed by a specialist.)

Dear Dr Lopez — an AI system tested Conjecture 1 of arXiv:2404.01508 (every prime p satisfies p ≡ −4d or p ≡ −n mod 4dn − 1 for some d, n). It found no proof, as expected since the statement implies Erdős–Straus. It did extend your verification from the first 10⁴ primes to all 4,118,054,813 primes below 10¹¹: no counterexample, and a pair with dn ≤ 18,270 always suffices (worst case p = 55,513,585,339; among p ≡ 1 mod 24, p = 45,894,591,961 with dn = 13,234). Your lists of primes without Type A (193, 2521, 66529) and examples without Type B were reproduced. One small difference: for 83449 a complete search gives four Type A pairs (d, n) = (13,146), (17,10), (53,5), (321,6), not two. This has not been checked by a human expert.

# 440404279405 — pseudopalindromic prefixes of generalized pseudostandard sequences have a string attractor of size ≤ 4

## Problem

**Map sentence (verbatim).** "We conjecture that the pseudopalindromic prefixes of any binary generalized
pseudostandard sequence have a minimal string attractor of size at most four."

**Paper.** Ľ. Dvořáková, V. Hendrychová, *String attractors of Rote sequences*, Discrete Mathematics & Theoretical
Computer Science 26:3 (2024) #2, doi:10.46298/dmtcs.12385, arXiv:2308.00850v5.

**Exact statement recovered from the source.**

* A string attractor of w = w_0 w_1 … w_{n−1} is a set Γ ⊂ {0,…,n−1} such that every non-empty factor of w has an
  occurrence in w containing an element of Γ ("minimal" = of minimum size).
* R(w) is the mirror image of w; E(w) is the mirror image with 0 and 1 exchanged; w^R (w^E) is the shortest
  palindrome (antipalindrome, i.e. word fixed by E) having w as a prefix.
* Definition 3: for Δ = δ_1δ_2… ∈ {0,1}^N and Θ = ϑ_1ϑ_2… ∈ {E,R}^N, the generalized pseudostandard sequence
  u(Δ,Θ) has the prefixes w_0 = ε, w_{n+1} = (w_n δ_{n+1})^{ϑ_{n+1}}.
* Section 7: "Based on computer experiments, we conjecture that the size of minimal string attractors of
  pseudopalindromic prefixes of binary generalized pseudostandard sequences is of size at most four."

## Status

`already solved elsewhere` — the conjecture is **false**; a counterexample of length 36 was posted in October 2026
(P. Graham, GitHub 22 Oct 2026, Zenodo doi:10.5281/zenodo.23751684; unrefereed, produced with AI models). It is
reproduced here independently, and two things are added: 36 is the shortest possible length, and five positions
do not suffice either.

## Result

**Headline.** For Δ = 00101…, Θ = EEEER… the prefix w_5 = 010110010101100101101001101010011010 (length 36, a
palindrome) has no string attractor of size 4; {3, 7, 15, 21, 25} is one of size 5 (Graham 2026; re-derived here
by three independent arguments). New here: (i) an exhaustive search over **all** pseudopalindromic prefixes of
**all** binary generalized pseudostandard sequences shows that none of length < 36 needs more than four
positions, and that w_5 and its letter-exchanged copy are the only ones of length 36 that do; (ii) the bound
five fails too: the prefix of length 49 below needs six positions, and it is the shortest such; (iii) up to
length 200 no prefix needs more than six.

Details.

1. *The published counterexample.* w_1..w_5 = 01, 0101, 0101100101, 010110010101100101, w_5 (two closure routines
   agree). Lower bound 5: (A) none of the 66 711 position sets of size ≤ 4 meets the occurrence set of every
   factor; (B) the seven-factor argument of the Zenodo note, re-checked: 001010, 101011, 1100 occur only inside
   [3,14] and no position lies in an occurrence of all three; 101101 occurs only at [15,20]; 010100, 110101, 0011
   occur only inside [21,32] with no common position; so 2 + 1 + 2 = 5 positions are forced; (C) exact branch and
   bound on the hitting-set formulation gives 5.
2. *Shortest length* (`search.py`). Every w_n is a prefix of u(Δ,Θ) and |w_{n+1}| > |w_n|, and the words below a
   node of the tree of directive prefixes depend only on the word at that node. Walking this tree until the word
   reaches the length bound therefore lists every pseudopalindromic prefix up to that bound (δ_1 = 0 without
   loss of generality, by exchanging letters). Result for length ≤ 130: 91 050 distinct words w_n visited, 25 214
   distinct pseudopalindromic prefixes; exact minimum attractor sizes:

   | minimum attractor size | 1 | 2 | 3 | 4 | 5 | 6 |
   |---|---|---|---|---|---|---|
   | number of prefixes of length ≤ 130 (δ_1 = 0) | 130 | 9629 | 5440 | 8555 | 964 | 496 |

   By length: no prefix of length ≤ 35 needs 5; lengths 36–48: 15 prefixes need 5, none 6; lengths 49–80: 130
   need 5 and 43 need 6; lengths 81–130: 819 and 453. The complete list is in `search_L130.json`.
3. *Six positions.* For Δ = 0011001…, Θ = RRRERER… the palindromic prefix
   w_7 = 0010011011001000111011001001101110001001101100100 (length 49) has minimum attractor size 6:
   {4, 11, 16, 21, 28, 33} is an attractor, and all C(49,5) = 1 906 884 position sets of size 5 fail.
4. *Lengths 131–200* (`search_big.py`, three runs: 17 770 + 16 772 + 16 499 prefixes): all 51 041
   pseudopalindromic prefixes in this range have an attractor of size ≤ 6 (each one found by branch and bound and
   then re-checked directly from the definition).

Whether six is a bound for the whole family, or the sizes are unbounded, is not decided by this.

## How it was checked

* `verify.py` (3 s) re-implements closures, factors and attractors from the definitions without importing the
  search code, reproduces Examples 2 and 4 of the source paper and its attractor {1,3} of 010010 as controls,
  re-derives 1 (arguments A, B, C), re-runs the exhaustive search up to length 49 and re-derives 3 by brute force.
* Bitmask tests are compared with a definition-level test on 400 random position sets.
* Minimum sizes come from an exact branch and bound (`pseudo.min_attractor_bb`); every reported witness is
  re-checked as an attractor by the definition.

## What is not done, and known limits

* The lengths 50–200 are not re-run by `verify.py` (the full runs take about 3.5 minutes and 23 CPU-minutes).
* For lengths 131–200 only "≤ 6" was established, not the exact sizes.
* No upper bound for the whole family and no proof of unboundedness. The second example of the Zenodo note
  (length 43) was re-checked (size 5) but its hand proof was not attempted.
* The counterexample itself is not mine; the Zenodo note is unrefereed.

## Prior and related work

Checked: OpenAlex citing works (5), two web searches (no hit), arXiv title/abstract search (only the source),
Zenodo title search, GitHub issue/repository search (`pseudostandard string attractor`; `"string attractors"
Rote sequences conjecture`; `2308.00850`; `pseudostandard attractor "size six" OR "six positions" OR shortest`;
`pseudostandard attractor` (repositories)).

* P. Graham, *A generalized pseudostandard prefix with no string attractor of size four*, Zenodo,
  doi:10.5281/zenodo.23751684 (version 3, 28 Oct 2026; PDF opened; concept DOI 10.5281/zenodo.23562187);
  GitHub github.com/6/clank-lab, pull requests 55 (22 Oct 2026) and 188 (search listing only) and 66 (opened), and the
  README of results/pseudostandard-attractors (opened). Gives w_5,
  the seven-factor proof and a second example of length 43; states "We do not claim that 36 is the shortest
  length, and whether some constant bounds the attractor sizes for the whole family remains open."
  **This settles the conjecture.** Points (i)–(iii) above are not in it.
* github.com/the-omega-institute/trureturing issue 27242 (6 Nov 2026; opened via the API): a registered attempt
  that found the prior refutation above and did no new mathematics.
* arXiv:2602.16152 and arXiv:2610.10950 (abstracts opened): all smallest attractors of Thue–Morse words (size 4),
  the extremal case known before.

## How to reproduce

```
VENV="$PWD/results/.venv"
cd results/math3/440404279405
"$VENV/bin/python" verify.py               # ~3 s, exits 0
"$VENV/bin/python" search.py 130           # ~3.5 min, writes search_L130.json
"$VENV/bin/python" search_big.py 130 160 6 # ~5 min;  then 160 182 6 (~7 min) and 182 200 6 (~11 min)
                                         # each writes search_big_<from>_<to>_cap6.json
```
Standard library only.

## Draft note to the authors

(Draft only — not sent. Produced by an AI agent; not reviewed by a specialist.)

Dear Dr Dvořáková, dear Ms Hendrychová, your conjecture that pseudopalindromic prefixes of binary generalized
pseudostandard sequences have attractors of size at most four was refuted in October 2026 by a 36-letter example
(P. Graham, doi:10.5281/zenodo.23751684: Δ = 00101, Θ = EEEER). We re-derived it independently and can add two
facts from an exhaustive search over all directive bi-sequences: no pseudopalindromic prefix shorter than 36
needs five positions, and five is not a bound either — for Δ = 0011001, Θ = RRRERER the palindromic prefix of
length 49 needs six positions ({4, 11, 16, 21, 28, 33} works; no five do). Up to length 200 we found nothing
needing seven. Code and a verification script are available.

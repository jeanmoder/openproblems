# 438627020011 — "Every even ternary word is a dihedral shuffle square"

## Problem

**Map sentence (verbatim).** "For instance, we conjecture that every even ternary word is a dihedral shuffle
square, which means that it splits into two subwords, one of which can be obtained from the other by a
permutation corresponding to the~symmetry of a~regular polygon."

**Paper.** J. Grytczuk, B. Pawlik, M. Pleszczyński, *Variations on shuffle squares*, arXiv:2308.13882v2
(30 June 2024), https://arxiv.org/abs/2308.13882 . (The map's OpenAlex id W4386270200 now resolves to the
record of a different paper by the same authors, *More Variations on Shuffle Squares*, Symmetry 15 (2023) 1982,
doi:10.3390/sym15111982; the sentence above is from the abstract of arXiv:2308.13882.)

**Exact statement recovered from the source (Sections 2.1 and 2.3 of arXiv:2308.13882v2).**

* A *subword* of W is obtained by deleting letters; a word is *even* if every letter occurs an even number of times.
* For a permutation γ = γ1γ2…γn of [n] and a word W = w1…wn, γ(W) = w_{γ1} w_{γ2} … w_{γn}.
* U and V (both of length n) are *γ-similar* if U = γ(V) or V = γ(U).
* W is a *shuffle γ-square* if it can be split into two subwords that are γ-similar.
* D_n ⊂ S_n is "a subgroup of S_n consisting of all permutations corresponding to symmetries of a regular
  polygon with n vertices. In particular, |D_n| = 2n. Notice also that D_3 = S_3."
* "A dihedral shuffle square of length 2n is any shuffle γ-square, where γ ∈ D_n."
* **Conjecture 2.** "Every even ternary word is a shuffle γ-square for a dihedral permutation γ."

So W (length 2n) is a dihedral shuffle square iff its positions can be split into two sets of size n whose
subwords U, V satisfy: V is a cyclic rotation of U, or a cyclic rotation of the reversal of U.

## Status

`already solved elsewhere` — the conjecture is **false**, and somebody had said so a week earlier. Smallest
counterexamples have length 8.

*Correction added after a second pass on 27 November 2026.* This was first filed as `solved`. A search of GitHub,
which the first search had not covered, found a personal site's "Conjecture Ledger" (repository
`mylesparslow-collab/mylesparslow-collab.github.io`, pull request 98, 20 November 2026) recording the same thing:
"Disproved: Grytczuk–Pawlik–Pleszczyński dihedral shuffle-square conjecture (arXiv 2308.13882), minimal
counterexample 00011022", produced with an AI coding agent. Only the pull-request text was read, not the page. The
counterexample below was found here independently; it is not new. What I did not find anywhere: the infinite family
W_m with a proof by hand, the census up to length 14, the failure of the abelian-square special case, and m_3(4) = 7.

## Result

**Headline.** The even ternary word **00011022** (length 8) is not a dihedral shuffle square, so Conjecture 2
fails. More generally W_m = 0^(2m+1) 1 1 0 2 2 (length 2m+6) is a counterexample for every m ≥ 1, i.e. there is a
counterexample of every even length ≥ 8; lengths ≤ 6 have none. The failure is not marginal: 48 of the 1641
even ternary words of length 8 fail, and the failing fraction grows with the length (table below).

**Proof for W_m (by hand, m ≥ 1; W_1 = 00011022).** Put n = m+3. W_m consists of the zeros at positions
1..2m+1, the two 1s at positions 2m+2, 2m+3, a single zero at position 2m+4 and the two 2s at positions
2m+5, 2m+6. If W_m is split into γ-similar subwords U, V then V is a rearrangement of U, so each of U, V
contains m+1 zeros, one 1 and one 2. In U the letters appear in the order: its zeros among positions
1..2m+1, then its 1, then the zero at position 2m+4 if U contains it, then its 2. Exactly one of U, V
contains position 2m+4. Hence, whatever the split,

  {U, V} = { A, B },  A = 0^(m+1) 1 2,  B = 0^m 1 0 2.

For a word with exactly one letter 1 and one letter 2, let d be the cyclic distance between their positions
(min(|i−j|, n−|i−j|)). A rotation i ↦ i+c and a reflection i ↦ c−i of Z/n both preserve cyclic distance, so d
is the same for X and γ(X), γ ∈ D_n. But d(A) = 1 and d(B) = min(2, n−2) = min(2, m+1) = 2 for m ≥ 1. So A and B
are not γ-similar for any γ ∈ D_n, and W_m is not a dihedral shuffle square. ∎

(For m = 0 the word 011022 has n = 3, D_3 = S_3, and there is no contradiction — consistent with the proof,
where d(B) = min(2,1) = 1.)

For W_1 = 00011022 explicitly: every balanced split gives {U,V} = {0012, 0102}; the D_4-orbit of 0012 is
{0012, 0120, 1200, 2001, 2100, 1002, 0021, 0210}, which does not contain 0102.

**Lengths ≤ 6.** For n ≤ 3, D_n is all of S_n, so every even word of length ≤ 6 is trivially a dihedral shuffle
square (also checked by exhaustion).

**Exhaustive census** (file `census_L14.json`; words counted up to renaming of the three letters):

| length | even ternary words (up to renaming) | not dihedral shuffle squares | fraction | of which abelian squares UV |
|---|---|---|---|---|
| 2 | 1 | 0 | 0 | 0 |
| 4 | 4 | 0 | 0 | 0 |
| 6 | 31 | 0 | 0 | 0 |
| 8 | 274 | 8 | 2.9 % | 0 |
| 10 | 2461 | 170 | 6.9 % | 18 |
| 12 | 22144 | 2176 | 9.8 % | 182 |
| 14 | 199291 | 24472 | 12.3 % | 1864 |

Without identifying renamings: 48 of 1641 even ternary words of length 8, and 1020 of 14763 of length 10, fail.
The eight failing words of length 8 (up to renaming) are 00011022, 00110220, 00111221, 00122111, 01100022,
01102200, 01112210, 01221110 (`counterexamples_length8.json`). The paper suggests proving the conjecture first for
abelian squares (W = UV with V a rearrangement of U); that special case also fails, from length 10 on
(e.g. 0011201210 = 00112·01210).

**What survives.** The paper's Conjecture 3 (a covering set of c_k·n permutations exists) is *not* refuted by
this. For k = 3, n = 4 an exhaustive computation (`covering.py`, `covering.json`) gives minimum covering-set size
m_3(4) = 7 (counting a permutation and its inverse once), attained e.g. by
{1234, 1342, 2143, 2314, 2431, 3241, 3421}. This equals the bound (3/2)n + 1 = 7 that Conjecture 2 would have
implied; the dihedral set itself (also 7 classes up to inverse) simply is not a covering set.

## How it was checked

* Hand proof above (uses only the definitions).
* Two independent programs: `dss.is_dss_bruteforce` (all splits, explicit orbit) and `dss.is_dss_dfs`
  (for each of the 2n dihedral permutations, depth-first assignment of letters with constraint checks). They
  agree on every even ternary word (up to renaming) of length ≤ 12.
* `verify.py` re-implements the definitions a third time from scratch (permutations in one-line notation,
  γ(X) = x_{γ1}…x_{γn}, all 70 splits × 8 permutations) and re-derives the headline, the family W_m for
  m ≤ 9, and the census for lengths ≤ 10.
* Reading of the definitions validated against the paper: the program reproduces Table 3 of the paper
  (permutation neighbourhoods of all 15 canonical words of length 6) exactly, gives m_3(3) = 5 as in the
  paper's Proposition 2, confirms that 012210 is a dihedral but not a cyclic shuffle square (paper, Section 2.3),
  and confirms the paper's Theorem 2 (every even binary word is a cyclic shuffle square) for all lengths ≤ 10.

## What is not done, and known limits

* I could not open the full text of *More Variations on Shuffle Squares* (MDPI returned HTTP 403 to automated
  access; only its abstract via Crossref/OpenAlex was read), so I cannot rule out that the authors already
  withdrew or corrected Conjecture 2 there. Its abstract does not mention dihedral permutations.
* The conjecture as *literally stated* is refuted. If the authors intended a different (larger) class of
  permutations than D_n, that statement is not addressed here.
* No asymptotic statement is proved about the fraction of counterexamples; the table stops at length 14.
* m_3(n) was computed only for n = 3, 4.

## Prior and related work

Checked: OpenAlex citing works of the record (6 works), web searches ("dihedral shuffle square" counterexample;
"Variations on shuffle squares" "every even ternary word" disproved), arXiv title/abstract search
(ti:"shuffle square(s)"; "dihedral shuffle square"), Zenodo title search. Those found nothing that settles or
discusses Conjecture 2. A later search of GitHub issues and pull requests found one prior refutation:

* `mylesparslow-collab/mylesparslow-collab.github.io`, pull request 98, "Conjecture Ledger: dihedral disproof +
  hypermatrix re-proof", 20 Nov 2026, https://github.com/mylesparslow-collab/mylesparslow-collab.github.io/pull/98
  (pull-request text read through the public API). Lists the conjecture as disproved with minimal counterexample
  00011022. Not a paper; no proof was read.

* arXiv:2308.13882v2 (source; opened) — states the conjecture "based on intuition and some numerical experiments".
* doi:10.3390/sym15111982, *More Variations on Shuffle Squares* (abstract only; full text blocked) — different topic
  (constraint graphs, cutting distance).
* arXiv:2503.22043 (Grytczuk, Pawlik, Ruciński, *Shuffle squares and ordered nest-free graphs*; opened, searched
  for "dihedral"/"ternary") — binary words; does not mention Conjecture 2.
* doi:10.5281/zenodo.24372234 (Jandhyala, *Shuffle anti-squares of every even length from 24*, 2026; opened) —
  settles the paper's Conjecture 1 (binary anti-squares), not Conjecture 2.
* arXiv:2512.12077, arXiv:2610.07828, arXiv:2610.02262, arXiv:2109.12455 (abstracts opened) — binary shuffle squares.

## How to reproduce

```
VENV="$PWD/results/.venv"
cd results/math3/438627020011
"$VENV/bin/python" verify.py            # ~7 s, exits 0
"$VENV/bin/python" enumerate_dss.py 14  # census table, ~1 min
"$VENV/bin/python" covering.py          # m_3(3) = 5, m_3(4) = 7, ~5 s
```
Only the Python standard library is used.

## Draft note to the authors

(Draft only — not sent. Produced by an AI agent; not reviewed by a specialist.)

Dear authors, (a note on a personal site, github.com/mylesparslow-collab, 20 November 2026, already lists the
counterexample 00011022; what follows was found independently and adds a family and a census.) In "Variations on
shuffle squares" (arXiv:2308.13882v2) Conjecture 2 says every even ternary word
is a shuffle γ-square for some γ ∈ D_n. With the definitions of Sections 2.1 and 2.3 this seems to fail already
for n = 4: every balanced split of 00011022 gives the pair {0012, 0102}, and these are not related by a symmetry
of the square (the letters 1 and 2 are adjacent in one, opposite in the other). The same argument works for
0^(2m+1)110 22, m ≥ 1. By exhaustive search 48 of the 1641 even ternary words of length 8 fail, and about 12 % at
length 14. The same code reproduces your Table 3 and m_3(3) = 5, and gives m_3(4) = 7. We may have misread a
definition; code and details are available.

# 438803684204 — degrees of a graph of minimum spectral radius are as equal as possible

## Problem

**Map sentence (verbatim).** "We conjecture that vertex degrees of a minimizer are as equal as possible, i.e.
belong to {⌊2m/n⌋,⌈2m/n⌉}."

**Paper.** K. Kostić, Z. Dražić, A. Savić, Z. Stanić, *Variable neighbourhood search for connected graphs of fixed
order and size with minimal spectral radius*, Kuwait Journal of Science 51, article 100142 (published online 2023;
cited with this volume and number by Cioabă–Gupta–Marques), DOI 10.1016/j.kjs.2023.10.009 (OpenAlex W4388036842).

**Exact statement.** From the abstract (OpenAlex record; the publisher's site refuses scripted access, 403, so the
full text was **not** read): "we consider connected graphs of fixed order n and size m that minimize the largest
eigenvalue of the adjacency matrix, also known as the spectral radius. Such graphs are called minimizers. […] We
conjecture that vertex degrees of a minimizer are as equal as possible, i.e. belong to {⌊2m/n⌋,⌈2m/n⌉}. The
conjecture is confirmed for graphs with at most 10 vertices by the total enumeration, and some classes of graphs
are resolved theoretically."

So: for all n and all m with n − 1 ≤ m ≤ C(n,2), every connected graph G with n vertices and m edges that minimises
ρ(G) (largest adjacency eigenvalue) over all such graphs has all degrees in {⌊2m/n⌋, ⌈2m/n⌉}. Since the degrees
average 2m/n, this is the same as Δ(G) − δ(G) ≤ 1. I read "a minimizer" as "every minimizer".

The statement is fully recoverable from the abstract; nothing below depends on the unread body of the paper.

## Status

`evidence added` — independent confirmation of the authors' own enumeration (n ≤ 10), with the complete list of
minimisers and safety margins. The conjecture is **open in general**; it is the affirmative answer to a question
of Hong from 1993, for which several partial results exist (see "Prior and related work").

## Result

**Headline.** For each of the 129 pairs (n, m) with 2 ≤ n ≤ 10 and n − 1 ≤ m ≤ C(n,2), all graphs of minimum
spectral radius among connected graphs with n vertices and m edges have Δ − δ ≤ 1. The best graph with Δ − δ ≥ 2
is never closer than 0.0185 to the minimum (the smallest gap occurs at n = 10, m = 43). This agrees with the
authors' claim; I found no discrepancy.

| n | pairs (n,m) | connected graphs | smallest gap ρ(best unbalanced) − ρ_min | at m |
|---|---|---|---|---|
| 4 | 4 | 6 | 0.1140 | 3 |
| 5 | 7 | 21 | 0.0797 | 7 |
| 6 | 11 | 112 | 0.0529 | 11 |
| 7 | 16 | 853 | 0.0392 | 19 |
| 8 | 22 | 11,117 | 0.0294 | 26 |
| 9 | 29 | 261,080 | 0.0230 | 34 |
| 10 | 37 | 11,716,571 | 0.0185 | 43 |

("Unbalanced" = Δ − δ ≥ 2. For n = 2, 3 and for m ≥ C(n,2) − 1 there is no unbalanced connected graph.)

Further facts from the enumeration (`minimisers_table.csv`, `minimisers_all.json`):

* In total 470 graphs are minimisers for the 129 pairs. The minimiser is unique for 79 pairs; for 50 pairs there
  are several (up to 60, at n = 10, m = 25, where the minimisers are the 60 connected 5-regular graphs). When 2m/n
  is an integer the minimisers are exactly the connected regular graphs, as they must be (ρ ≥ 2m/n with equality
  iff regular).
* For the 38 non-regular pairs with several minimisers the ties are exact; this was certified with Sturm sequences
  on the integer characteristic polynomials. Example: n = 10, m = 24 has 46 minimisers, all with
  ρ = 2 + 2√2.
* **Near-ties that a floating-point enumeration can get wrong.** Two pairs have balanced graphs whose spectral
  radius exceeds the minimum by less than 10⁻⁷: for (n,m) = (10,23) the minimum 4.635224767310150… is attained by 2
  graphs and a third graph (`I?zTbq]Xo`) has ρ larger by 8.2·10⁻⁸; for (10,29) the minimum 5.823754941833230… is
  attained by 4 graphs and four more are larger by 6.8·10⁻⁹, 6.8·10⁻⁹, 7.0·10⁻⁹ and 1.5·10⁻⁸. All of these are
  balanced, so they do not affect the conjecture, but a tolerance of 10⁻⁷ would report 3 and 8 minimisers instead
  of 2 and 4.

## How it was checked

* `minimizers.py`: every graph in McKay's catalogue of graphs on up to 10 vertices; connectivity by reachability;
  ρ = largest eigenvalue from numpy `eigvalsh` (float64); for each (n, m) the minimum over balanced graphs and,
  separately, over unbalanced graphs, with all graphs within 10⁻⁷ of the running minimum kept. Numbers of connected
  graphs per order match OEIS A001349.
* `refine.py`: the candidates were re-evaluated with 40-digit arithmetic (mpmath `eigsy`); graphs equal to the
  minimum to 25 digits were proved equal with Sturm sequences (sympy) on the gcd of their characteristic
  polynomials; the rest are the five near-misses above.
* `verify.py` (independent pass): (1) for all 129 pairs the listed minimiser and the listed best unbalanced graph
  are rebuilt, checked (connected, order, size, degrees) and their radii recomputed to 30 digits; every gap exceeds
  10⁻³; (2) all 470 listed minimisers are balanced and attain the minimum to 20 digits, the 5 near-misses are
  larger; (3) the catalogue is rescanned and the per-(n,m) minima and graph counts compared with the table —
  n ≤ 9 by default, n = 10 with `--full` (run once: passed, 63 s).
* The decision "balanced beats unbalanced" has a margin of at least 0.0185 against floating-point errors of order
  10⁻¹⁴, so no near-tie between a balanced and an unbalanced graph exists for n ≤ 10.

## What is not done, and known limits

* Nothing new is proved. The range n ≤ 10 is the one the authors already covered; this is a replication, not an
  extension. Going to n = 11 needs about 10⁹ graphs and a graph generator that was not available here.
* The body of the paper was not read (publisher blocks scripted access), so I cannot say which classes the authors
  "resolved theoretically" beyond what later papers report (K_{s,s+1}, according to Cioabă–Gupta–Marques), nor
  compare minimiser lists with theirs.
* I did not attempt new theoretical cases.

## Prior and related work

* **Y. Hong, *Bounds of eigenvalues of graphs*, Discrete Math. 123 (1993) 65–74** — source of the question (not
  opened; quoted through the two papers below): must a graph of minimum spectral radius among connected graphs of
  given order and size satisfy Δ − δ ≤ 1? The conjecture of Kostić et al. is the affirmative answer.
* **S. M. Cioabă, V. Gupta, C. Marques, *On the minimum spectral radius of connected graphs of given order and
  size*, Special Matrices 12 (2024), DOI 10.1515/spma-2024-0027, arXiv:2405.15046** (PDF read). Cites the Kostić et
  al. paper; answers Hong's question affirmatively for e ≥ C(n−1,2) − 2 and for e = n²/4 − 1, e = n²/3 − 1, and
  determines the minimisers; shows the minimiser for e = dn/2 − 1 is a d-regular graph minus an edge for
  d ∈ {2, n/2, 2n/3, n−3, n−2, n−1}. States the general question as open. Recalls: trees (path; Collatz–Sinogowitz
  1957, Lovász–Pelikán 1973), bicyclic graphs (Simić 1989).
* **V. Gupta, *Problems in spectral and extremal graph theory*, PhD thesis, University of Delaware, 2025**
  (OpenAlex W7216986538, abstract only): Chapter 2 answers the question "in several cases".
* **Y. Shmalo, *A proof of Belardo's conjecture on graphs with minimum index*, Zenodo preprint, 22 Nov 2026,
  DOI 10.5281/zenodo.24446248** (PDF read, first pages). Lower bound for the index of connected graphs with n
  vertices and n + s edges (n ≥ max(2s, 4)), with equality iff s | n and the graph is a suitable subdivision of a
  cubic multigraph; this settles Hong's question for those sparse (n, m), and for some further cases with s even.
  Also notes that Hong's original wording (minimiser required to be non-regular) fails when 2m/n is an integer
  (Réti 2018), and cites Ben-Shimon, Eisner and Hoory for a general lower bound. Not peer-reviewed.
* **S. Ben-Shimon, I. Eisner, S. Hoory, *A New Lower Bound on the Spectral Radius of Graphs with Prescribed Average
  Degree*, arXiv:2607.17895 (July 2026)** (abstract read through the arXiv API): a lower bound from the exact
  solution of the fractional relaxation; gives "an affirmative answer to a conjecture by Hong (1993) for graphs
  with specific average degrees", the extremal graphs having Δ − δ ≤ 1.
* OpenAlex lists 3 works citing the Kostić et al. paper: the two above (Cioabă–Gupta–Marques; Gupta's thesis) and
  one unrelated paper on photovoltaic systems.
* Searches: two web searches (Hong 1993 question / minimum spectral radius / almost regular / Kostić–Stanić;
  "minimum spectral radius" + minimizer + counterexample or proof 2025–2026) — they return the Cioabă–Gupta–Marques
  paper and the Ben-Shimon–Eisner–Hoory preprint, and no counterexample; Zenodo queries ("spectral radius" with minimizer /
  "order and size" / Hong; title search "spectral radius" + minimum): the Shmalo preprint and an older paper of
  Belardo (Filomat 2014, DOI 10.2298/fil1401001b); GitHub API (issues and repositories) for
  `minimum spectral radius connected graphs order size Hong` (48 issue hits, first 10 read: arXiv-digest bots and
  unrelated projects; 0 repositories), `Kostic Stanic spectral radius minimizer conjecture` (0; 0),
  `spectral radius minimizer degrees as equal as possible` (33 issue hits, first 10 read, none relevant; 0).
* Conclusion: open in general; no counterexample known; partial results as listed.

## How to reproduce

```
VENV=results/.venv
cd results/math2/438803684204
$VENV/bin/python verify.py           # 4 s (table, minimiser lists, rescan of n <= 9); exit 0 iff all hold
$VENV/bin/python verify.py --full    # 65 s, also rescans the 11,716,571 connected graphs on 10 vertices
# to regenerate everything from the catalogue (G6DIR, see g6util.py):
for n in 2 3 4 5 6 7 8 9; do $VENV/bin/python minimizers.py $n; done
$VENV/bin/python minimizers.py 10 0 2 & $VENV/bin/python minimizers.py 10 1 2 & wait    # 1.5 min each
$VENV/bin/python analyse.py && $VENV/bin/python refine.py                               # table + exact minimiser lists
```

Files: `minimisers_table.csv` (one row per (n,m): counts, a minimiser, best unbalanced graph, gap),
`minimisers_all.json` (all minimisers, tie certificates, near-misses).

Keep `g6util.py` next to `verify.py`. Download the **all graphs** files from
[McKay's catalogue](https://users.cecs.anu.edu.au/~bdm/data/graphs.html) and set
`G6DIR` to their absolute directory. The default check reads `graph2.g6` through
`graph9.g6`. The full check also reads `graph10.g6.gz`.

## Draft note to the authors

(Draft only; not sent.)

Dear Professor Stanić and co-authors — an AI agent (Claude), working unsupervised, re-ran the total enumeration
behind your conjecture that minimisers of the spectral radius among connected (n, m)-graphs have degrees in
{⌊2m/n⌋, ⌈2m/n⌉}. For all 129 pairs with n ≤ 10 the result agrees with yours; the best graph with Δ − δ ≥ 2 is at
least 0.0185 above the minimum. One practical remark: for (n,m) = (10,23) and (10,29) there are almost-regular
graphs within 8·10⁻⁸ and 7·10⁻⁹ of the minimum that are not minimisers, so minimiser lists depend on the tolerance
(exact counts: 2 and 4). The full list of 470 minimisers is available. Not reviewed by a specialist.

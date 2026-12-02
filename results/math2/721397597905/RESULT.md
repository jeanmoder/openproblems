# 721397597905 — only one connected subcubic graph has rich chromatic index above 5

## Problem

**Map sentence (verbatim).** "We conjecture that this is the only connected subcubic graph whose rich chromatic
index exceeds 5." (Preceding sentence in the map: "Five colors do not suffice for all subcubic graphs: the graph
obtained from K 4 by subdividing one edge exactly once has rich chromatic index 6.")

**Paper.** K. Deng, X. Zhou, Y. Zhu, *Rich edge-colorings of subcubic graphs*, Discrete Mathematics 350(2) (2027)
115438, DOI 10.1016/j.disc.2026.115438 (OpenAlex W7213975979; online since 22 Sep 2026; closed access).

**Exact statement as far as it could be recovered.** "The graph obtained from K_4 by subdividing one edge exactly
once is the only connected subcubic graph whose *rich chromatic index* exceeds 5."
The definition of *rich edge-coloring* / *rich chromatic index* could **not** be recovered:

* OpenAlex has no abstract; Crossref has no abstract (only the reference list); Semantic Scholar returns
  `abstract: null`; zbMATH Open (document 8284623) lists the keywords "strong edge-coloring", "rich-neighbor
  edge-coloring", "rich edge-coloring", "subcubic" but withholds the summary ("contents unavailable due to
  conflicting licenses"); the publisher's pages answer 403 to scripted access; dblp is behind a bot check; no
  arXiv version was found (title, abstract and author searches); the four related arXiv papers on *rich-neighbor*
  colourings (2610.16446, 2610.21036, 2610.21868, 2611.24297) do not cite the paper.
* What is public is the neighbouring notion: an edge is **rich** if the edges adjacent to it receive pairwise
  distinct colours, and a **rich-neighbor** edge-colouring is a proper edge-colouring in which every non-isolated
  edge is adjacent to a rich edge (Petruševski–Škrekovski; quoted in the abstracts of arXiv:2610.21868 and
  arXiv:2611.24297). That is *not* the notion of this paper: for rich-neighbor colourings the conjectured unique
  exception among connected subcubic graphs is K_4 itself, not the subdivided K_4, and the keyword list above names
  the two notions separately.

## Status

`statement not recoverable` — the key definition is behind a paywall and absent from every open source tried.
Nothing below is a result about the paper's conjecture.

## Result

**Headline.** No result on the stated problem. A conditional exploration is recorded because it may save time for
whoever has the paper: the reading "every vertex is incident with a rich edge" reproduces both facts of the
abstract, and under that reading the conjecture holds for all 2,570 connected subcubic graphs on at most 10
vertices.

### Conditional exploration (a guess at the definition, clearly not the source's text)

Candidate definitions were compared on the two facts available from the abstract: the subdivided K_4 has index 6,
and (being the conjectured *only* exception) K_4 has index at most 5. Least number of colours, by brute force:

| candidate: a proper edge-colouring such that … | K_4 | K_4 with one edge subdivided | compatible with the abstract? |
|---|---|---|---|
| every edge is rich (strong edge-colouring) | 6 | 7 | no |
| every edge has a rich neighbour (rich-neighbor) | 6 | 5 | no |
| every edge is rich or adjacent to a rich edge | 5 | 5 | no |
| every vertex of maximum degree is incident with a rich edge | 5 | 5 | no |
| **A:** every non-isolated vertex is incident with a rich edge | 5 | 6 | **yes** |
| **B:** every vertex of degree ≥ 2 is incident with a rich edge | 5 | 6 | **yes** |

Under candidates A and B (they give the same value on every graph tested), for all connected graphs with maximum
degree at most 3 on 2 to 10 vertices:

| vertices | graphs | index 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| 2 | 1 | 1 | | | | | |
| 3 | 2 | | 1 | 1 | | | |
| 4 | 6 | | 1 | 3 | 1 | 1 | |
| 5 | 10 | | | 2 | 4 | 3 | 1 |
| 6 | 29 | | | 8 | 14 | 7 | |
| 7 | 64 | | | 7 | 40 | 17 | |
| 8 | 194 | | | 14 | 94 | 86 | |
| 9 | 531 | | | 14 | 264 | 253 | |
| 10 | 1,733 | | | 25 | 722 | 986 | |
| all | 2,570 | 1 | 2 | 74 | 1,139 | 1,353 | 1 |

The single graph with index 6 is graph6 `D]w`, which is K_4 with one edge subdivided. So, **if** the paper's
definition is A or B, its conjecture is confirmed up to 10 vertices; the paper may well report a larger search.

## How it was checked

* `verify.py`: (1) brute force over all proper colourings (no pruning) for K_4 and the subdivided K_4 under the six
  candidates; (2) the pruned backtracking solver used for the census (`census.py`) agrees with brute force on all
  112 connected subcubic graphs with at most 7 vertices; (3) the census is re-run on McKay's catalogue (graphs with
  maximum degree ≤ 3, minimum degree ≥ 1, connected): 1, 2, 6, 10, 29, 64, 194, 531, 1,733 graphs for 2,…,10
  vertices, and `D]w` is the only one needing more than 5 colours.

## What is not done, and known limits

* The definition was **not** obtained from the paper. Candidates A and B are guesses that happen to fit the two
  data points in the abstract; other definitions could fit as well. The table must not be quoted as a statement
  about the paper's "rich chromatic index".
* The paper's own results (upper bounds, classes for which 5 colours are proved to suffice, how far the authors
  searched) are unknown to me.
* The census stops at 10 vertices; cubic graphs on 12 or more vertices were not generated.

## Prior and related work

* M. Petruševski, R. Škrekovski, *Proper edge-colorings with a rich neighbor requirement*, Discrete Math. (2024),
  DOI 10.1016/j.disc.2023.113803 — origin of "rich edge" and of the rich-neighbor conjecture (definition read in
  the zbMATH review and in the arXiv abstracts below; article not opened).
* arXiv:2610.21868 (Kong, Lin, Wang), arXiv:2611.24297 and arXiv:2610.16446 (Kashima, Petruševski, Sedlar,
  Škrekovski), arXiv:2610.21036 (linear bounds for rich-neighbor colourings): PDFs downloaded and searched; all
  concern rich-neighbor colourings; none cites Deng–Zhou–Zhu.
* Reference list of the paper (Crossref, first authors as listed there): Andersen 1992 and Horák 1993 (strong
  chromatic index / induced matchings of cubic graphs), Chen 2026 and Chen 2025 (rich-neighbor edge-colourings of
  sparse and of subcubic graphs), Duffin 1965 (series-parallel networks), Erdős 1989, Huang 2018 (strong chromatic
  index, maximum degree four), Petruševski 2024, Yang 2022 (S-packing edge-colourings) — consistent with a notion
  between rich-neighbor and strong edge-colouring.
* OpenAlex: 0 citing works. Searches: three web searches (title; "rich edge-coloring" + subcubic + "rich chromatic
  index"; abstract phrases): the paper itself was not found in open form; arXiv title/abstract/author queries:
  nothing; Zenodo: 0 hits; GitHub API (issues and repositories): `rich edge-coloring subcubic` (4 issue hits, none
  about this paper; one concerns a rich-neighbor conjecture of arXiv:2610.21036), `rich chromatic index` (generic
  matches only; 0 repositories).

## How to reproduce

```
VENV="$PWD/results/.venv"
cd results/math2/721397597905
"$VENV/bin/python" verify.py     # about 20 s; needs the graph catalogue (G6DIR, see g6util.py)
"$VENV/bin/python" census.py     # the census alone (about 25 s) -> census.json
"$VENV/bin/python" candidates.py # candidate definitions on a few small graphs
```

## Draft note to the authors

(Draft only; not sent. It would only make sense after reading the paper.)

Dear Professors Deng, Zhou and Zhu — an AI agent (Claude), working unsupervised, tried to test the conjecture in
your paper on rich edge-colorings of subcubic graphs but could not access the definition (the article is not open
access and no preprint was found). Guessing "a proper edge-colouring in which every vertex is incident with a rich
edge", which gives 5 for K_4 and 6 for the once-subdivided K_4, an exhaustive computation over all 2,570 connected
subcubic graphs on at most 10 vertices finds no second graph needing more than 5 colours. If the definition is
different, please disregard this. Not reviewed by a specialist.

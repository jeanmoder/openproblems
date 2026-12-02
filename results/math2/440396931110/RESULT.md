# 440396931110 — "these are the only RS graphs" (graphs recognizable by spectrum as induced subgraphs)

## Problem

**Map sentence (verbatim).** "We conjecture these are the only RS graphs and show the conjecture holds for trees,
unicyclic graphs, and some others."

**Paper.** Emily Barranca, *Recognizing induced subgraph and tree structure from the adjacency spectrum of a
graph*, PhD dissertation, University of Rhode Island, 2024, DOI 10.23860/diss-1678 (OpenAlex W4403969311);
Chapter 2 is a manuscript with Michael D. Barrus. Read from the Internet Archive copy of the open-access PDF
(`https://web.archive.org/web/20250429222937/https://digitalcommons.uri.edu/cgi/viewcontent.cgi?article=2701&context=oa_diss`);
the repository itself answered 403 to scripted access.

**Exact statement recovered.**

* Definition 2.1.1: "Let 𝒢 be a set of graphs. We define 𝒢 to be recognizable by spectrum (RS) if the spectrum of a
  graph H determines whether H contains any graph G ∈ 𝒢 as an induced subgraph. If 𝒢 is a singleton set containing
  only the graph G, we will say G is RS." Spectrum = adjacency spectrum; graphs are finite, simple, undirected.
  Equivalently: G is **not** RS iff there are cospectral graphs H1, H2 with G an induced subgraph of H1 and not of H2.
* **Conjecture 2.1.2.** "The five graphs K1, 2K1, K2, K3, and P3 are the only RS graphs."
* Already in the dissertation: the five graphs are RS; no other graph on 3 or 4 vertices is RS (Figure 2.1.1);
  a graph with a unique largest clique of order ≥ 4 is not RS (Theorem 2.2.2), in particular K_n for n ≥ 4;
  unicyclic graphs with a cycle of length ≥ 5 (Theorem 2.3.1) and, per the abstract, all unicyclic graphs and all
  trees other than K1, K2, P3 are not RS.

## Status

`evidence added` — the conjecture is confirmed, with an explicit certificate for each graph, for **every graph on at
most 8 vertices**. It remains open in general.

## Result

**Headline.** Every graph G with 3 ≤ |V(G)| ≤ 8 other than K3 and P3 is not RS: for each of these 13,593 graphs the
file `witnesses.csv.gz` gives two cospectral graphs H1, H2 (on at most 11 vertices) with G an induced subgraph of
H1 and not of H2. Together with K1, K2, 2K1 this decides all 13,598 graphs on at most 8 vertices: the only RS ones
are the five of the conjecture. The dissertation had done this for orders 3 and 4 and, in all orders, for trees,
unicyclic graphs and graphs with a unique largest clique of order at least 4; the certificates for the other graphs
among the 13,580 on 5–8 vertices are new (I did not count how many of the 13,580 fall in the dissertation's classes).

| order of G | graphs | not RS (certified) | hosts of order n | n+1 | n+2 | n+3 | larger |
|---|---|---|---|---|---|---|---|
| 3 | 4 | 2 (3K1, K2∪K1) — the other two are K3, P3 | 0 | 0 | 1 | 0 | 1 (order 7) |
| 4 | 11 | 11 | 0 | 4 | 6 | 1 | 0 |
| 5 | 34 | 34 | 2 | 15 | 16 | 1 | 0 |
| 6 | 156 | 156 | 10 | 113 | 32 | 1 | 0 |
| 7 | 1,044 | 1,044 | 110 | 872 | 62 | 0 | 0 |
| 8 | 12,346 | 12,346 | 1,722 | 10,530 | 93 | 1 | 0 |

The columns give the order of the smallest host pair found (hosts were searched in increasing order). The graphs
needing hosts three vertices larger are exactly K4, K5, K6 and K8 (K7 is done with 9-vertex hosts); for K8 no pair
exists on 10 vertices, and the 11-vertex pair is the Godsil–McKay construction of the dissertation's Theorem 2.2.2
(`J~~~~{QQPG?` with clique number 8 and its switched mate with clique number 7).
3K1 needs 7-vertex hosts.

Examples: K2∪K1 — the classical pair K_{1,4}, C4∪K1; K4 — `F?qkw` (contains K4), `F?qjW` (K4-free);
K5 — `G?aK^{`, ``G?`rjk``; K6 — `H?aK]^~`, `HCQtdmv`; K7 — `HQin^]~`, `HCZ]}~^`.

### Two general necessary conditions (proved)

These are easy but were useful to organise the search, and they hold for all orders.

**Lemma A.** An RS graph is determined by its spectrum (DS).
*Proof.* If H is cospectral with G and H ≇ G, then H has |V(G)| vertices, so G is an induced subgraph of H only
if H ≅ G. Thus (G, H) is a cospectral pair in which exactly one member contains G. ∎
(This already certifies the 2 + 10 + 110 + 1,722 graphs on 5–8 vertices that have a cospectral mate.)

**Lemma B.** If G is RS, then for all s, t ≥ 0 the graph G ∪ sK1 ∪ tK2 is DS, and for all t ≥ 0 the join G ∨ K_t
is DS.
*Proof.* Let G have n vertices and m edges, H = G ∪ sK1 ∪ tK2, and let H′ be cospectral with H. As G is RS and H
contains G, H′ has a vertex set W inducing a copy of G. H′ has n + s + 2t vertices and m + t edges, so exactly t
edges of H′ are not inside W. The number of closed walks of length 4 is tr A⁴ = 2e + 4p + 8c, where e, p, c are
the numbers of edges, of paths of length two and of 4-cycles (as subgraphs). These three counts cannot decrease
from H′[W] to H′, e is the same for H and H′, and p(H) = p(G), c(H) = c(G). Hence p(H′) = p(G): no edge outside
W shares a vertex with any other edge. So each of the t extra edges is a component K2 of H′, with both ends outside
W or one end outside W and the other an isolated vertex of H′[W] (two vertices of W are not joined by an extra
edge, W being induced). If b of them are of the second kind, the s + 2t vertices outside W carry t − b edges and
b half-edges, leaving s + b isolated ones, and H′ ≅ (G minus b isolated vertices) ∪ tK2 ∪ (s+b)K1 ≅ H.
For the join: H = G ∨ K_t and H′ have the same numbers of vertices and edges, hence of non-edges, namely
C(n,2) − m, all of which already lie inside W. So every vertex outside W is adjacent to all others and
H′ ≅ G ∨ K_t. ∎

Consequences, e.g.: any graph having C4, K_{1,3}, K_{1,4} or P5 as a connected component is not RS
(C4∪K1 ~ K_{1,4}; K_{1,3}∪K2 ~ P5∪K1).

## How it was checked

* **Search** (`search.py`, `search8.py`, `search8_N10.py`). For each order N ≤ 10 all graphs of McKay's catalogue
  were grouped into cospectral classes by the exact integer vector (tr A², …, tr A^N). The numbers of graphs with a
  cospectral mate, 2, 10, 110, 1,722, 51,039, 2,560,606 for N = 5,…,10, agree with OEIS A006608. For every host in
  a non-trivial class all induced subgraphs of orders 3–8 were identified through lookup tables (labelled graph →
  catalogue index; 2²¹ entries for order 7, 2²⁸ for order 8, built by applying all permutations to each catalogue
  graph). G is certified when a class contains both a host with G and a host without G.
* **Independent verification** (`verify.py`, 25 s): for every one of the 13,593 rows, (a) H1 and H2 have equal
  tr A^k for k = 1,…,N in integer arithmetic; (b) G is an induced subgraph of H1 and (c) not of H2, both decided by
  VF2 (networkx `GraphMatcher.subgraph_is_isomorphic`, which tests node-induced subgraphs — checked on C4/P3/K3),
  not by the lookup tables. The G column is checked to consist of pairwise non-isomorphic graphs with the right
  number per order (2, 11, 34, 156, 1,044, 12,346), so it is exactly "all graphs on 3–8 vertices except K3, P3".
* **K8.** The 11-vertex pair was built from the dissertation's recipe and checked: equal power sums, clique numbers
  8 and 7.
* **Consistency for the RS graphs.** In none of the 889 non-trivial cospectral classes on 3–8 vertices do two
  members differ in "has a triangle" or in "has an induced P3".

## What is not done, and known limits

* The conjecture is about all graphs; this is a finite verification (orders ≤ 8) plus two necessary conditions.
  No general proof is offered. Graphs on 9 or more vertices are not covered, apart from what the dissertation proves.
* The search used hosts on at most 10 vertices (11 for K8). For 9-vertex targets one would need canonical forms of
  9-vertex graphs for 2.5 million 10-vertex hosts; not attempted.
* I did not check the dissertation's own proofs (trees, unicyclic graphs, unique largest clique); only the K8
  instance of Theorem 2.2.2 was recomputed.
* The witnesses are not claimed to be minimal in any sense other than "first found when hosts are scanned by
  increasing order".

## Prior and related work

* OpenAlex lists 3 works citing the dissertation (titles/abstracts read): W4417123885 (Barranca & Barrus, *A
  characterization of all graphs cospectral to the double star P2(1,n)*, arXiv:2506.06934), W7204256700 (generalized
  cospectral mates of trees) and W7221762513 (chain graphs of rank 4, arXiv:2610.17548). None addresses the RS
  conjecture.
* W. Wang, Q. Tang, *Generalized spectral closedness of F-free graph classes*, arXiv:2607.06455 (PDF opened). Studies
  when Forb(F) contains no graph generalized-cospectral with a graph outside it; notes that Forb(C3) and Forb(P3) are
  "spectrally closed" for the ordinary spectrum (the same notion as RS for a set), proves generalized spectral
  closedness of threshold and chain graphs, and says the ordinary-spectrum question for threshold graphs is unknown.
  It does not cite the dissertation and does not settle the single-graph conjecture.
* Counts of cospectral graphs: OEIS A006608 (b-file opened) — agrees with the counts obtained here.
* Searches: two web searches (RS / "recognizable by spectrum" / spectrally recognizable induced subgraphs, Barranca,
  Barrus); arXiv queries (author Barrus + spectrum; "spectrally recognizable"; induced subgraph + cospectral +
  recogniz*): only the double-star paper; Zenodo title/full-text queries: 0 hits; GitHub API (issues and
  repositories, unauthenticated): `recognizable by spectrum induced subgraph` (11 issue hits, first 10 read, all
  unrelated; 0 repositories), `Barranca RS graphs conjecture` (0; 0).
* Conclusion: nothing found that proves or refutes Conjecture 2.1.2 beyond the dissertation.

## How to reproduce

```
VENV="$PWD/results/.venv"
cd results/math2/440396931110
"$VENV/bin/python" verify.py               # 25 s: independent check of all 13,593 witnesses (exit 0 iff all hold)
"$VENV/bin/python" verify.py --sample 1500 # 5 s spot check
# to regenerate the witnesses from the catalogue (G6DIR, see g6util.py):
"$VENV/bin/python" search.py 9             # targets of order 3..7, hosts up to 9 vertices (4 s)      -> search_N9.json
"$VENV/bin/python" search8.py              # targets of order 8, hosts on 8 and 9 vertices (1.5 min)  -> search8_N9.json
"$VENV/bin/python" search8_N10.py          # the 94 remaining targets, hosts on 10 vertices (3 min, about 1.5 GB RAM) -> search8_N10.json
"$VENV/bin/python" assemble.py             # adds the K8 pair, writes witnesses.csv.gz and summary.json
```

Files: `witnesses.csv.gz` (columns n, G, host order, H1, H2 in graph6), `summary.json`.

## Draft note to the authors

(Draft only; not sent.)

Dear Dr Barranca and Professor Barrus — an AI agent (Claude), working unsupervised, tested Conjecture 2.1.2 of the
dissertation (K1, 2K1, K2, K3, P3 are the only RS graphs) by exhaustive search. For every graph G on 3 to 8
vertices other than K3 and P3 (13,593 graphs) it found cospectral graphs H1, H2 on at most 11 vertices with G
induced in H1 and not in H2; each pair was re-verified independently (integer power sums, VF2). Hosts on at most
|V(G)|+2 vertices suffice except for K4, K5, K6, K8 (and 3K1), where three extra vertices are needed; for K8 your
Godsil–McKay construction was used. Two simple necessary conditions also came out: an RS graph must be DS, and
must stay DS after adding isolated vertices, isolated edges or dominating vertices. Not reviewed by a specialist;
the witness list is available.

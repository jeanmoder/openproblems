# 439115152311 — the conjugacy class graph of S_n is non-planar for n ≥ 5

## Problem

**Sentence in the map (verbatim):** "It is conjectured that conjugacy class graph of Sn is non-planar for n ≥ 5."

**Paper:** C. Kumar, K. Patra, *Conjugacy Class Graph of Some Non-Abelian Groups*, Contemporary Mathematics 5(1) (2024) 430–445, doi:10.37256/cm.5120243875 (OpenAlex W4391151523).

**Definition, from the paper's abstract (as deposited by the publisher at Crossref, `https://api.crossref.org/works/10.37256/cm.5120243875`):**
"The conjugacy class graph of a group G is a graph whose vertices are the non-central conjugacy classes of G and two vertices are adjacent if their cardinalities are not co-prime."

**Exact statement worked on.** For a finite group G let Γ(G) be the simple graph whose vertices are the conjugacy classes C of G with C ⊄ Z(G), with C ~ C' iff gcd(|C|, |C'|) > 1. Claim: Γ(S_n) is not planar for every n ≥ 5.

**Access note.** The publisher's site (ojs.wiserpub.com) answered HTTP 403 to automated requests for both the landing page and the PDF; I did not work around it, so the body of the paper was not read. The definition and the conjecture are taken from the abstract. To make sure the abstract's definition is the one the authors compute with, I reproduced the two other planarity statements of the same abstract from it (see "How it was checked", item 5): they come out exactly as stated.

## Status

`already solved elsewhere`

The conjecture is true, and it is a one-line consequence of a theorem made public after the conjecture: Theorem A of Camina et al., arXiv:2508.03851 (August 2025), says that an almost simple group has no two non-trivial conjugacy classes of coprime sizes; S_n is almost simple for n ≥ 5, so Γ(S_n) is a complete graph on p(n) − 1 ≥ 6 vertices, hence non-planar. That paper does not mention S_n or planarity, and its proof uses the classification of finite simple groups.

What this work adds: a short elementary proof that does not use that theorem (below), the "if and only if" (planar for n ≤ 4), machine checks, and a counterexample to a related conjecture of the same authors. I found no place where the non-planarity statement itself is written down or proved.

## Result

**Theorem 1.** For every n ≥ 5 the symmetric group S_n has five distinct non-central conjugacy classes of even cardinality. They are pairwise adjacent in Γ(S_n), so Γ(S_n) contains K_5 and is not planar. For n = 3 and n = 4 the graph is planar (2 isolated vertices, resp. K_4 minus an edge); for n ≤ 2 it has no vertices. Hence Γ(S_n) is non-planar **if and only if** n ≥ 5.

The five classes, written by cycle type (fixed points omitted), and their sizes:

| cycle type | (3) | (4) | (5) | (3,2) | (4,2) for n ≥ 6; (2) for n = 5 |
|---|---|---|---|---|---|
| size | 2·C(n,3) | 6·C(n,4) | 24·C(n,5) | 2·C(n,3)·C(n−3,2) | 6·C(n,4)·C(n−4,2); C(5,2)=10 |

### Proof

Notation: the conjugacy classes of S_n are the sets C_λ of permutations of a given cycle type λ ⊢ n.

**Step 0 (the vertex set).** For n ≥ 3 the centre of S_n is trivial: if σ ≠ e, pick i with σ(i) = j ≠ i and k ∉ {i, j} (possible since n ≥ 3); with τ = (j k) we get (τστ⁻¹)(i) = τ(σ(i)) = τ(j) = k ≠ j = σ(i), so τστ⁻¹ ≠ σ. Hence the vertices of Γ(S_n) are all classes C_λ with λ ≠ (1ⁿ).

**Lemma 1.** Let λ ⊢ n have a part k ≥ 3 that occurs exactly once. Then |C_λ| is even.

*Proof.* Let μ ⊢ n − k be λ with the part k removed; μ has no part equal to k. A permutation σ of type λ has exactly one k-cycle c; let S be its support and ρ the restriction of σ to the complement of S. Then ρ has type μ, and σ ↦ (S, c, ρ) is a bijection from C_λ onto the set of triples (a k-subset S of {1..n}, a cyclic permutation c of S, a permutation ρ of the complement of type μ); the inverse is (S, c, ρ) ↦ cρ, which has type λ because μ has no part k. There are C(n,k) choices of S, (k−1)! cyclic permutations of a k-set, and some number N_μ ≥ 1 of choices of ρ. So |C_λ| = C(n,k)·(k−1)!·N_μ, and (k−1)! is even because k ≥ 3. ∎

**Step 2 (five even classes).** Let n ≥ 5. The cycle types (3,1ⁿ⁻³), (4,1ⁿ⁻⁴), (5,1ⁿ⁻⁵), (3,2,1ⁿ⁻⁵) are partitions of n, are pairwise different and different from (1ⁿ), and each has a part ≥ 3 occurring exactly once (3, 4, 5, 3 respectively). By Lemma 1 their classes have even size. For the fifth class:
* if n ≥ 6, take (4,2,1ⁿ⁻⁶): the part 4 occurs once, so the class is even by Lemma 1, and the type differs from the previous four;
* if n = 5, take the transpositions (2,1³): there are C(5,2) = 10 of them.

(The sizes in the table follow from the same counting: choose the supports, then the cycles.)

**Step 3 (K_5).** Any two of the five classes have sizes with common factor 2, so they are adjacent. Thus Γ(S_n) has a subgraph K_5. K_5 is not planar (a simple planar graph with v ≥ 3 vertices has at most 3v − 6 edges; K_5 has 10 > 9), and every subgraph of a planar graph is planar. Hence Γ(S_n) is not planar. ∎

**Small n.** S_3: classes of sizes 3 (transpositions) and 2 (3-cycles); coprime, so Γ(S_3) is two isolated vertices. S_4: sizes 6 (2), 3 (2,2), 8 (3), 6 (4); the only coprime pair is {3, 8}, so Γ(S_4) = K_4 minus one edge. Both are planar. S_1, S_2 are abelian: no vertices.

### Additional computed facts (not needed for the theorem)

* Γ(S_n) is the complete graph on p(n) − 1 vertices for every 5 ≤ n ≤ 30 (file `sn_table.csv`; e.g. n = 30: 5603 vertices, 15,694,003 edges = all pairs). For all n ≥ 5 this is implied by the theorem cited below; I did not look for an elementary proof of completeness.
* **By-product concerning a later paper of the same authors** (Kumar, Patra, Yangertola, South East Asian J. Math. Math. Sci. 21(3) (2025) 221–238, doi:10.56827/SEAJMMS.2025.2103.14), which conjectures "Γcl(Sn × Sm) is a complete graph for n, m ≥ 5": this is **false**. In S_5 × S_7 the classes (transpositions of S_5) × {e} and {e} × (transpositions of S_7) are non-central and have sizes 10 and 21, which are coprime. `product_remark.py` lists the non-complete pairs for 5 ≤ n ≤ m ≤ 12 (first one (5,7): 104 vertices, 3 non-adjacent pairs). The graph is complete when n = m in that range. This is outside the assigned problem and is reported only because it came out of the same computation.

## How it was checked

`verify.py` (0.7 s) exits 0 only if all of the following hold:

1. the class sizes n!/z_λ agree with class sizes obtained by listing all n! permutations and conjugating by generators, n = 3..7; exactly one class is central;
2. Lemma 1 on all 25,447 cycle types with n ≤ 30 that have a part ≥ 3 of multiplicity one;
3. for every 5 ≤ n ≤ 400: the five witness types are distinct, their sizes equal the binomial closed forms in the table, all are even, all pairs have gcd > 1;
4. for 3 ≤ n ≤ 12 the whole graph is built and `networkx.check_planarity` says planar exactly for n = 3, 4; the five witnesses induce a 10-edge subgraph (K_5), which networkx also reports non-planar;
5. definition check: with the same code, D_n (order 2n) is non-planar exactly for n = 8 and n ≥ 11, and Q_4n exactly for n = 4 and n ≥ 6 (all n ≤ 24, classes computed by brute-force conjugation) — the two statements of the source abstract;
6. the S_5 × S_7 remark (sizes 10 and 21).

`sn_table.py 30 sn_table.csv` produced the table of Γ(S_n) for n ≤ 30 (12 s).

## What is not done, and known limits

* The body of the paper could not be opened (HTTP 403), so I could not check whether the authors already prove planarity for n ≤ 4 or state partial results; the definition is from the abstract and was validated only through the D_n and Q_4n statements.
* Completeness of Γ(S_n) for all n ≥ 5 is not proved here; only computed for n ≤ 30 and cited.
* The proof is short and has not been read by a specialist.

## Prior and related work

Searches run: OpenAlex `cites:W4391151523` (3 citing works, all read: titles and abstracts; for the third one the PDF was opened and its sections on symmetric groups read); web searches "conjugacy class graph symmetric group S_n non-planar class sizes not coprime Kumar Patra conjecture", "Bertram Herzog Mann On a graph related to conjugacy classes of groups symmetric group complete graph", "symmetric group two nontrivial conjugacy classes coprime sizes S_n n ≥ 5"; arXiv title search `ti:"conjugacy class graph"` (11 hits, none on this question).

* R. D. Camina, A. Maróti, E. Pacifici, C. Parker, K. Rekvényi, J. Saunders, V. Sotomayor, G. Tracey, M. van Beek, *Groups with conjugacy classes of coprime sizes*, arXiv:2508.03851 (Aug 2025), https://arxiv.org/abs/2508.03851 (opened: abstract page and HTML v2). Theorem A: a finite almost simple group does not have two non-trivial conjugacy classes of coprime sizes (proof uses the classification of finite simple groups). S_n is almost simple for n ≥ 5, so Γ(S_n) is complete and, having p(n) − 1 ≥ 6 vertices, non-planar. The paper does not mention S_n or planarity; it post-dates the conjecture. **This settles the conjecture too**, by much heavier means. The same paper recalls (I saw this in that paper only, not in the originals) that Fisman–Arad proved the simple-group case and that Bertram–Herzog–Mann (Bull. LMS 22 (1990) 569–575) deduced completeness of Γ(G) for non-abelian simple G.
* Citing work 1: C. Kumar, K. Patra, *Conjugate Graph and Conjugacy Class Graph related to Direct Product of Dihedral Groups*, doi:10.37394/23206.2024.23.48 — about D_n × D_m; does not treat S_n (abstract only).
* Citing work 2: doi:10.37905/jjom.v7i2.32926 (A_4 × S_3) — unrelated to the question (abstract only).
* Citing work 3: Kumar, Patra, Yangertola, doi:10.56827/SEAJMMS.2025.2103.14 (PDF opened, https://rsmams.org/download/articles/2_21_3_2001085059_DOI%2010.56827SEAJMMS.2025.2103.14.pdf) — studies S_n × S_m by hand for n, m ≤ 5, does not prove the S_n conjecture, and asks whether all finite non-abelian simple groups have complete conjugacy class graphs (which, per the 2025 arXiv paper above, is a known theorem). Contains the product conjecture refuted in the by-product above.

**GitHub** (unauthenticated `api.github.com/search`, generic User-Agent, 27 Nov 2026). Issue/PR searches: `"conjugacy class graph" "non-planar"` (1 hit, unrelated), `"conjugacy class graph" symmetric group planar conjecture` (2, unrelated), `Kumar Patra "conjugacy class graph" conjecture` (0), `10.37256/cm.5120243875` (0), `"Conjugacy Class Graph of Some Non-Abelian Groups"` (0), `"conjugacy class graph" symmetric` (9; titles read — three items of the-omega-institute/trureturing on other conjectures (CN-energy; Barman–Singh; Nikandish), none on this one), `"conjugacy class graph" "S_n"` (2, unrelated), `"conjugacy class graph" planar "symmetric group" Kumar` (0), `"conjugacy class" sizes coprime symmetric group graph planar K5` (3, unrelated). Repository searches: `"conjugacy class graph"` (0), `conjugacy class graph symmetric group planar` (0), `"Conjugacy Class Graph of Some Non-Abelian Groups"` (0), `conjugacy-class-graph` (1: special-linear/conjugacy_bfs_characters, about Cayley graph diameters, unrelated). **No earlier settlement found on GitHub.** (Hits were judged by title only.)

What this work adds: a ten-line elementary proof (no classification), the "if and only if", machine checks, and the counterexample to the product conjecture.

## How to reproduce

```
VENV="$PWD/results/.venv"
cd results/math1/439115152311
"$VENV/bin/python" verify.py                    # all checks, < 1 s
"$VENV/bin/python" sn_table.py 30 sn_table.csv  # table for n <= 30, ~12 s
"$VENV/bin/python" product_remark.py            # S_n x S_m by-product, ~10 s
```
Needs Python 3.9+ and networkx (any environment with networkx works).

## Draft note to the authors

(Draft only; not sent. Produced by an AI agent; not reviewed by a specialist.)

Dear Dr Kumar and Prof. Patra — an AI system examined the conjecture at the end of your abstract (Contemp. Math. 5(1), 2024): the conjugacy class graph of S_n is non-planar for n ≥ 5. It appears to be true with a short proof: a class whose cycle type has a part k ≥ 3 occurring once has size C(n,k)(k−1)!·N, hence even; the types (3), (4), (5), (3,2) and (4,2) (or (2) when n = 5) give five even classes, i.e. a K_5. A 2025 preprint (arXiv:2508.03851, Theorem A) implies more: the graph is complete for n ≥ 5. Separately, the conjecture in your 2025 SEAJMMS paper that Γ(S_n × S_m) is complete for n, m ≥ 5 seems to fail for (5,7): class sizes 10 and 21. Code and details are available. This has not been checked by a human expert.

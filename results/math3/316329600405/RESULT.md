# 316329600405 — inv(L → R) = inv(L) + inv(R) for the dijoin of two oriented graphs

## Problem

**Map sentence (verbatim).** "We conjecture that for any two oriented graphs $L$ and $R$,
${\rm inv}(L\rightarrow R) ={\rm inv}(L) +{\rm inv}(R)$ where $L\rightarrow R$ is the dijoin of $L$ and $R$."

**Paper.** J. Bang-Jensen, J. Costa Ferreira da Silva, F. Havet, *On the inversion number of oriented graphs*,
Discrete Mathematics & Theoretical Computer Science 23(2) (2022), doi:10.46298/dmtcs.7474, arXiv:2105.04137v5.

**Exact statement recovered from the source.** Inverting a vertex set X of an oriented graph D reverses all arcs
with both ends in X. A decycling family is a family of vertex sets whose successive inversion makes D acyclic;
inv(D) is the minimum size of a decycling family. The dijoin L → R is the disjoint union of L and R plus all
arcs from L to R. **Conjecture 1.4.** "For any two oriented graphs, L and R, inv(L → R) = inv(L) + inv(R)."
(inv(L → R) ≤ inv(L) + inv(R) is Proposition 1.3 of the paper.)

## Status

`already solved elsewhere` — the conjecture is **false** (two independent papers, December 2022). This work
reproduces the published counterexample and adds the minimum possible order of a counterexample.

## Result

**Headline.** The conjecture was disproved by Alon, Powierski, Savery, Scott and Wilmer and, independently, by
Aubian, Havet, Hörsch, Klingelhoefer, Nisse, Rambaud and Vermande. The smallest published counterexample
(Alon et al.) is C3 → R with R on 9 vertices, 12 vertices in all; I recomputed inv(R) = 3 = inv(C3 → R) by
two independent exhaustive methods. New here, as far as my searches show: **counterexamples exist on 11
vertices and on no fewer** — exactly 280 tournaments R on 8 vertices (up to isomorphism) satisfy
inv(R) = inv(C3 → R) = 3, and no tournament on 7 or fewer vertices does.

### 1. The published counterexample, reproduced

R (Alon et al., Section 3): vertex set {1,…,9}, A = {1,3}, B = {4,6}, C = {7,9}; for i < j the arc is j → i iff
i, j lie in two different sets among A, B, C, and i → j otherwise. C3 is the directed triangle u → v → w → u.

* inv(R) ≤ 3: inverting A∪B, A∪C, B∪C gives an acyclic tournament (checked).
* inv(R) ≥ 3: method A — none of the 131 328 unordered pairs {X1, X2} of vertex subsets decycles R;
  method B — no linear order of V(R) has a backward-arc graph of the form {xy : ⟨v_x, v_y⟩ = 1} with vectors
  v_x ∈ F_2^2 (depth-first search over orders, 12 732 order prefixes examined).
* inv(C3 → R) ≤ 3: inverting A∪B∪{u,v}, A∪C∪{u,v}, B∪C∪{u,v} gives an acyclic tournament (checked);
  inv(C3 → R) ≥ inv(R) = 3 because R is an induced subdigraph.
* Hence inv(C3 → R) = 3 < 4 = inv(C3) + inv(R).

(Method B rests on the standard reformulation: a family X_1..X_k reverses the arc xy iff ⟨v_x, v_y⟩ = 1, where
v_x ∈ F_2^k is the incidence vector of x; so inv(T) ≤ k iff for some linear order the graph of backward arcs is
of that form.)

### 2. An 11-vertex counterexample

Let R8 be the transitive tournament on 1 < 2 < … < 8 with the nine arcs between A = {1,4,7} and B = {2,5,8}
reversed. Then inv(R8) = 3: the family A, B, A∪B decycles it, and no two sets do (methods A and B: 32 896
pairs of sets; 4 128 order prefixes). Inverting A∪{u,v}, B∪{u,v}, A∪B∪{u,v} decycles C3 → R8. So
inv(C3 → R8) = 3 < 4 on 11 vertices. (Why it works: every vertex of R8 lies in an even number of the three
sets, so adding u, v to all three sets leaves the arcs between C3 and R8 untouched and reverses uv.)

### 3. No counterexample has fewer than 11 vertices

**Claim.** inv(L → R) = inv(L) + inv(R) for all oriented graphs L, R with |V(L)| + |V(R)| ≤ 10.

*Reduction to tournaments* (argument of Alon et al., Section 3; source paper, Proposition 2.5). If
inv(L → R) < inv(L) + inv(R), invert a minimum decycling family of D = L → R, extend the acyclic result to a
transitive tournament and invert the family again: this gives a tournament T ⊇ D on the same vertices with
inv(T) ≤ inv(D). All arcs between V(L) and V(R) were already present, so T = L' → R' with tournaments L' ⊇ L,
R' ⊇ R, and inv(L') ≥ inv(L), inv(R') ≥ inv(R). So (L', R') is a counterexample of the same order.

*Tournaments, by exhaustive computation* (`min_order.py`, `small_pairs.py`). Elementary facts used: ≤ always
holds; inv is monotone under induced subtournaments; reversing all arcs preserves inv and turns L → R into
R^rev → L^rev; a non-transitive tournament contains C3.

| vertices | isomorphism classes | classes with inv = 0, 1, 2, 3 | with inv = 3 and inv(C3 → R) = 3 |
|---|---|---|---|
| 3 | 2 | 1, 1, 0, 0 | – |
| 4 | 4 | 1, 3, 0, 0 | – |
| 5 | 12 | 1, 8, 3, 0 | – |
| 6 | 56 | 1, 22, 33, 0 | – |
| 7 | 456 | 1, 57, 376, 22 | 0 |
| 8 | 6880 (the 58 368 labelled one-vertex extensions of the 456 classes, which cover every class; `count8.py`) | 2892 with inv = 3, the rest ≤ 2 | 280 |

Write s = inv(L) + inv(R); if one summand is 0 there is nothing to prove.
* s = 2: inv(C3 → C3) ≥ 2 (checked), and L, R ⊇ C3.
* s = 3 (1+2; 2+1 is the mirror image): L ⊇ C3 and |R| ≤ 7, so it suffices that inv(C3 → R) ≥ 3 for each of the
  3 + 33 + 376 tournaments R with inv(R) = 2 on 5, 6, 7 vertices: 5 direct tests (the three on 5 vertices and the
  two on 6 vertices all of whose vertex-deleted subtournaments have inv ≤ 1); the other 407 contain a smaller one.
* s = 4 (2+2): both have 5 vertices; for the 3 × 3 ordered pairs of 5-vertex classes with inv = 2 the 10-vertex
  dijoin has no decycling family of three sets (checked, about 30 s each).
* s = 4 (1+3; 3+1 mirror): L = C3 and R is one of the 22 seven-vertex tournaments with inv = 3; for each,
  C3 → R has no decycling family of three sets.
* s ≥ 5 needs at least 12 vertices.

Hence no counterexample has 10 or fewer vertices, and with section 2 the minimum order is 11. The 11-vertex
counterexamples with L = C3 are exactly C3 → R for the 280 tournaments R of the last column; other shapes of
11-vertex pairs were not enumerated here. The claim agrees with, but does not use, the published cases of the
conjecture (inv(L) + inv(R) ≤ 3 in the source paper; 2 + 2 in Alon et al., Theorem 2).

## How it was checked

* `verify.py` (about 2 min) re-derives sections 1 and 2 with two independent exhaustive methods written in pure
  Python (`inversion.py`), re-derives the rows for 3–7 vertices of the table and the cases s = 2, 3 with the numpy
  routines, recomputes one of the nine 10-vertex pairs, cross-checks
  the 22 seven-vertex tournaments with the pure-Python method, and compares the stored list of 280 eight-vertex
  tournaments with an **independent enumeration**: by Lemma 2.7 / Corollary 2.9 of Behague–Gaudart-Wifling
  (arXiv:2509.10232) a tournament with inv = 3 has inv(C3 → R) = 3 iff it is a transitive tournament with the
  arcs of a complete bipartite or tripartite graph reversed; enumerating all such constructions on 8 vertices
  (10 795) and keeping those with inv ≥ 3 gives exactly the same 280 classes, and none on 7 vertices.
* `check7_ref.py` (2.5 min, pure Python, no numpy, a third method): for each of the 22 seven-vertex tournaments
  with inv = 3 it enumerates all assignments of vectors in F_2^3 that decycle R and tries all 512 vector triples
  for the vertices of C3; none extends, so inv(C3 → R) ≥ 4 for all 22.
* The numpy routines agree with the pure-Python reference on random tournaments and recover the published
  decycling family of the 12-vertex example.
* The computed maxima (inv = 1 on 3 and 4 vertices, inv ≤ 2 up to 6 vertices) agree with Section 1.2 of the source
  paper. The class counts 1, 1, 2, 4, 12, 56, 456 are the standard numbers of tournaments (OEIS A000568, quoted from
  memory, not opened in this session). By-product: the maximum inversion number on 7 and on 8 vertices is 3.
* `small_pairs.py main` (s = 2, 3) is re-run inside `verify.py`; the nine 10-vertex pairs are read from
  `small_pairs.json`.

## What is not done, and known limits

* The statement "minimum order 11" is a computer-assisted result: it depends on the correctness of the numpy
  routines of `min_order.py` (cross-checked as described above, but not formally verified).
* The exhaustive 8-vertex search (about 15 CPU-minutes) and the nine 10-vertex pair tests (about 4 minutes) are
  not re-run by `verify.py`; their outputs (`min_order.json`, `small_pairs.json`) are read there, and the 8-vertex
  list is compared with the independent enumeration.
* Novelty of the 11-vertex example is only as good as the searches listed below; the cited papers do not state
  a smallest counterexample, but specialists may know it.
* Counterexamples with larger gaps (Behague–Cromwell 2026) were not reproduced.

## Prior and related work

Checked: the 24 OpenAlex citing works, two web searches, a third web search for small counterexamples, arXiv
metadata, GitHub issue and repository search (`dijoin conjecture inversion number`; `"inversion number" dijoin
counterexample tournament`; `2105.04137`; `dijoin "inversion number" minimum order counterexample`; `inversion
number oriented graphs dijoin` (repositories); `overfull tournament "inversion number"`; `"inversion number"
tournament dijoin "inv(C3"`) — no GitHub hit on this topic (two unrelated hits).

* N. Alon, E. Powierski, M. Savery, A. Scott, E. Wilmer, *Invertibility of digraphs and tournaments*, SIAM J.
  Discrete Math. 38 (2024) 327–347, doi:10.1137/23M1547135, arXiv:2212.11969 (opened): Theorem 1, the 12-vertex
  counterexample ("a computer check shows that inv(R) = 3"); Theorem 2, the case inv(L) = inv(R) = 2.
* G. Aubian, F. Havet, F. Hörsch, F. Klingelhoefer, N. Nisse, C. Rambaud, Q. Vermande, *Problems, proofs, and
  disproofs on the inversion number*, Electron. J. Combin. (2025), doi:10.37236/12983, arXiv:2212.09188 (opened):
  for every odd k ≥ 3 a tournament T_k with inv(T_k) = k and inv(T_k ⇒ R) ≤ k + inv(R) − 1; their T_3 has 68 vertices.
* H. Wang, Y. Yang, M. Lu, arXiv:2404.14937 (opened): inv(C3 ⇒ D) = inv(D) + 1 when inv(D) is even.
* N. Behague, T. Johnston, N. Morrison, S. Ogden, Electron. J. Combin. 32(1) (2025), doi:10.37236/13018,
  arXiv:2404.10663 (opened): inv(D1 → D2) > inv(D1) when inv(D1) = inv(D2) ≥ 1; tournament minimum rank.
* N. Behague, P. Gaudart-Wifling, arXiv:2509.10232 (opened): "overfull" graphs (inv(C3 → D) = inv(D)); for
  inv(D1) ∈ {1,2} the conjecture fails exactly when D2 is overfull. No minimum order is given.
* N. Behague, J. Cromwell, arXiv:2610.13798 (opened): additivity fails by a factor close to 1/2; K. Williams,
  arXiv:2610.30185 (opened): fails asymptotically.

## How to reproduce

```
VENV="$PWD/results/.venv"
cd results/math3/316329600405
"$VENV/bin/python" verify.py                 # ~2 min, exits 0
"$VENV/bin/python" run_main.py               # the 12-vertex example, ~1 min
"$VENV/bin/python" min_order.py prep         # classes on <= 7 vertices, rows "<= 6" and "7"
for i in 0 1 2; do "$VENV/bin/python" min_order.py A $i 3; done     # ~3 min each (can run in parallel)
"$VENV/bin/python" min_order.py merge 3
for i in 0 1 2; do "$VENV/bin/python" min_order.py B $i 3; done     # ~6 min each
"$VENV/bin/python" min_order.py report 3     # writes min_order.json
"$VENV/bin/python" overfull_check.py         # independent enumeration, ~40 s
"$VENV/bin/python" check7_ref.py             # third check of the 7-vertex row, ~2.5 min
"$VENV/bin/python" small_pairs.py main       # cases s = 2, 3 for all pairs with <= 10 vertices, ~10 s
for i in 0 1 2; do for j in 0 1 2; do "$VENV/bin/python" small_pairs.py pair $i $j; done; done   # ~30 s each
"$VENV/bin/python" small_pairs.py report     # writes small_pairs.json
"$VENV/bin/python" count8.py                 # 6880 classes on 8 vertices, ~9 min
```
numpy only.

## Draft note to the authors

(Draft only — not sent. Produced by an AI agent; not reviewed by a specialist.)

Dear authors, your dijoin conjecture (Conjecture 1.4) was disproved in 2022 by Alon et al. and by Aubian et al.;
we recomputed the 12-vertex example of Alon et al. by two exhaustive methods. A further exhaustive search
suggests that the smallest counterexamples have 11 vertices: for R8 = the transitive tournament on 1<…<8 with
the arcs between {1,4,7} and {2,5,8} reversed, inv(R8) = inv(C3 → R8) = 3. Exactly 280 tournaments on 8
vertices have this property and none on 7, and a further exhaustive computation confirms the conjecture for all
pairs with at most 10 vertices in total. This may already be known to you; we could not find it stated. Code and a verification
script are available.

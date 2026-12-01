# Integer Sombor energy: both listed statements were already settled; what is new is that the known 9-vertex counterexample is the smallest

Produced by an AI agent on 27 November 2026 and corrected the same day after a second AI read it cold (see "How it was
checked"). Not reviewed by a specialist. Nothing here has been sent to anyone.

## Problem

Two statements in the map come from the same paper, H. S. Ramane and D. V. Kitturmath, "On the conjecture of
Sombor energy of a graph", *Examples and Counterexamples* 3 (2023) 100115, doi:10.1016/j.exco.2023.100115.

- Problem 437662700706, as listed (the abstract has lost a radical): "Further we conjecture that there is no
  regular graph with adjacency energy equal to 2k2 where k is a positive integer."
  Exact statement, as quoted in a later note that cites it as Conjecture 3.11: *no regular graph has adjacency
  energy 2k√2 for a positive integer k.*
- Problem 437662700704: "Ghanbari (Ghanbari, 2022) conjectured that there is no graph with integer valued Sombor
  energy." This is Conjecture 3.8 of N. Ghanbari, *Comput. Appl. Math.* 41 (2022) 242, arXiv:2108.08552.

Definitions. For a finite simple graph G with degrees d_v, the Sombor matrix S(G) has entry √(d_u² + d_v²) when
uv is an edge and 0 otherwise. The Sombor energy SE(G) is the sum of the absolute values of its eigenvalues.
E(G) is the same sum for the adjacency matrix.

## Status

`already solved elsewhere`, for both statements as listed, in the four months before this work and outside the
journal literature. This work adds the things in the right-hand column, which I could not find anywhere (see
"Prior and related work" for what was searched, and for one thing the first search missed).

| Statement | Who settled it first | What this work adds |
|---|---|---|
| No regular graph has E(G) = 2k√2 (Conjecture 3.11) | Proved: GitHub project `the-omega-institute/trureturing`, pull request 20320, merged 23 Oct 2026. Proved independently: T. Newton, Zenodo, 27 Oct 2026 | Theorem 2 below: the Sombor energy of every semiregular bipartite graph is irrational as well, so the integer conjecture holds for every graph whose edges all have the same pair of end degrees |
| No graph has integer Sombor energy (Conjecture 3.8) | Refuted: an unsigned note on GitHub, repository `Lamptypeshi/Sombor-Energy-Conjecture-Counterexample`, 31 Jul 2026, with a connected 9-vertex graph of energy 64. Refuted again, independently: `trureturing`, pull request 13457, merged 5 Oct 2026, with a 10-vertex graph of energy 48 | That the July graph is the smallest possible and the only one with 9 vertices, and the complete list of counterexamples with at most 10 vertices |
| No graph has integer elliptic Sombor energy (Conjecture 3.9 of Alikhani, Ghanbari, Dehghanizadeh, arXiv:2404.18622) | Refuted: `trureturing`, pull request 13436, 5 Oct 2026, 7-vertex graph of energy 144 | That graph is the only one with at most 10 vertices |
| No graph has integer diminished Sombor energy (Conjecture 5.1 of Movahedi, arXiv:2508.06531) | Refuted only by the graph with no edges (energy 0): `trureturing`, pull request 13408, 5 Oct 2026 | A counterexample that has edges (I found no earlier one): a connected 10-vertex graph of energy exactly 10 |

## Result

**Headline.** The conjecture the map lists as open is true and was proved a month ago. Its parent conjecture
is false and was refuted four months ago with a 9-vertex graph of energy 64. New here: that graph is the
smallest possible. Among all 12,293,424 graphs with 2 to 10 vertices and at least one edge, exactly two (up to
isolated vertices) have integer Sombor energy.

### Fact 0. An integer Sombor energy is always even

The entries of S(G) are algebraic integers, so its eigenvalues are algebraic integers, and so is the sum p of
the positive ones. The trace is 0, so SE(G) = 2p. If SE(G) is rational then p is a rational algebraic integer,
hence an integer. So for Sombor energy "rational" and "even integer" mean the same thing.

### Theorem 1 (regular graphs; known since October 2026)

If G is r-regular with r ≥ 1 then S(G) = r√2·A(G), so SE(G) = r√2·E(G), and SE(G) is irrational. Equivalently
E(G) is not a rational multiple of √2, which contains Conjecture 3.11. This is Theorem 3 and Corollary 4 of
Newton's note. It is also the case a = b of Theorem 2. The proof of Theorem 2 below is self-contained; it
extends the same idea, that a Galois automorphism cannot reverse the sign of the energy, from a rational
eigenvalue to the eigenvalue √(ab).

### Theorem 2 (one edge type; I could not find this in the literature)

*Let G have at least one edge, and suppose every edge joins a vertex of degree a to a vertex of degree b, for
fixed positive integers a and b. (If a = b, G is a regular graph plus isolated vertices. If a ≠ b, G is a
semiregular bipartite graph plus isolated vertices; complete bipartite graphs, stars and the path on three
vertices are examples.) Then SE(G) = √(a² + b²)·E(G) is irrational.*

**Lemma D.** For positive integers a, b the number ab(a² + b²) is not a perfect square.

Proof. Suppose it is. Divide a and b by their greatest common divisor g; the number is divided by g⁴ and stays
a square, so assume gcd(a, b) = 1. Then a, b and a² + b² are pairwise coprime, because gcd(a, a² + b²) =
gcd(a, b²) = 1 and the same for b. Three pairwise coprime positive integers whose product is a square are each
squares: a = x², b = y², a² + b² = w². Then x⁴ + y⁴ = w² with x, y ≥ 1, which Fermat proved impossible. ∎

**Proof of Theorem 2.** Remove the isolated vertices; this changes neither the degrees nor the non-zero
eigenvalues. Let A be the adjacency matrix. Every edge has weight √(a² + b²), so S(G) = √(a² + b²)·A.

*Step 1: μ = √(ab) is an eigenvalue of A.* Put f(v) = √d_v. A vertex of degree a has a neighbours, all of
degree b, so (Af)(v) = a√b = √(ab)·√a = μ f(v). A vertex of degree b has b neighbours of degree a, so
(Af)(v) = b√a = μ f(v). (If a = b this is the all-ones vector with eigenvalue a.)

*Step 2: the Galois set-up.* The characteristic polynomial φ of A is monic with integer coefficients and all
its roots are real. Let K ⊂ ℝ be its splitting field and Γ = Gal(K/ℚ). Each σ ∈ Γ permutes the eigenvalues
and preserves their multiplicities. Let P be the multiset of positive eigenvalues, N the multiset of negative
ones, and s the sum of P. The trace is 0, so the sum of N is −s and E(G) = 2s. Since G has an edge, s > 0.

*Step 3: extreme sums.* For σ ∈ Γ, σ(s) is the sum of the multiset σ(P). That multiset consists of whole
eigenvalue classes (an eigenvalue ν occurs in it with its full multiplicity if σ⁻¹(ν) > 0, and not at all
otherwise) and it does not contain 0. A sum of such classes is at most s, with equality exactly when the
classes are all the positive ones and no negative one; and at least −s, with equality exactly when they are
all the negative ones and no positive one. So

  σ(s) = s implies σ(P) = P, and σ(s) = −s implies σ(P) = N.

*Step 4.* Suppose SE(G) = t is rational; t > 0. Write a² + b² = c²d with d squarefree. Then
s = E(G)/2 = t / (2c√d), so √d = t/(2cs) lies in K. For σ ∈ Γ we have σ(√d) = ε√d with ε = ±1, and then
σ(s) = εs. By Step 3, if ε = 1 then σ(μ) is positive and if ε = −1 then σ(μ) is negative. Also
σ(μ)² = σ(ab) = ab, so σ(μ) = ±μ. Hence σ(μ) = εμ, with the same ε as for √d.

So μ/√d is fixed by every σ ∈ Γ, hence rational. Then ab/d is the square of a rational, so abd = d²·(ab/d)
is a positive integer that is the square of a rational, hence a perfect square, and ab(a² + b²) = abd·c² is a
perfect square. This contradicts Lemma D. ∎

Theorem 2 is sharp in one sense: both counterexamples below have exactly two edge types.

### Theorem 3 (the 9-vertex counterexample, and that it is the smallest; the minimality is new here)

Let X₉ be the graph with vertices u; w₁, w₂, w₃; v₁, v₂, v₃; z₁, z₂ and edges u wᵢ (three), wᵢ vⱼ for i ≠ j
(six, a 6-cycle), and vⱼ z_k (six). In graph6 notation it is `H?Betpw`. It has 9 vertices and 15 edges, and
it is connected and bipartite.

This graph is not new. It is the graph of the unsigned note "A Connected Graph with Integer Sombor Energy"
posted on GitHub on 31 July 2026, which gives the same characteristic polynomial and makes no claim about
minimality. My search turned it up independently, and I learned of the note only from the second reading.

*The Sombor characteristic polynomial of X₉ is x (x² − 25)² (x⁴ − 304x² + 8100), and SE(X₉) = 64.*

Proof by hand. Degrees: u and each wᵢ and z_k have degree 3; each vⱼ has degree 4. Weights: the edges u wᵢ
have weight √(9 + 9) = 3√2; all other edges have weight √(9 + 16) = 5.

The partition {u}, W, V, Z is equitable for the weighted graph. A vector constant on the four classes is
mapped to another one by the quotient matrix (rows and columns in the order u, W, V, Z)

    [ 0     9√2   0    0  ]
    [ 3√2   0     10   0  ]
    [ 0     10    0    10 ]
    [ 0     0     15   0  ]

whose characteristic polynomial is x⁴ − (9√2·3√2 + 10·10 + 10·15)x² + (9√2·3√2)(10·15)
= x⁴ − 304x² + 8100 = (x² − 22x + 90)(x² + 22x + 90), with roots ±11 ± √31.

The remaining five dimensions are the vectors that sum to zero on each class. On them the u–W edges
contribute nothing, and (Sx)(wᵢ) = 5·Σ_{j≠i} x(vⱼ) = −5x(vᵢ), (Sx)(vⱼ) = 5·Σ_{i≠j} x(wᵢ) + 5·Σ x(z_k)
= −5x(wⱼ), (Sx)(z_k) = 5·Σ x(vⱼ) = 0. So S has eigenvalue 0 on the one zero-sum direction of Z, eigenvalue 5
on the two-dimensional space x(vᵢ) = −x(wᵢ), and eigenvalue −5 on the two-dimensional space x(vᵢ) = x(wᵢ).

The positive eigenvalues are 5, 5, 11 + √31 and 11 − √31 (positive because √31 < 11). Their sum is 32, so
SE(X₉) = 64. ∎

*Minimality and the complete list up to 10 vertices (by computation).* Among all graphs with 2 to 10 vertices
and at least one edge (12,293,424 graphs, McKay's catalogue), exactly three have integer Sombor energy: X₉
(64), X₉ plus an isolated vertex (64), and the bouquet B₃ of three 4-cycles sharing one vertex (10 vertices,
12 edges, energy 48, characteristic polynomial x⁴(x² − 16)²(x² − 256)). B₃ is the counterexample found by the
`trureturing` project. So X₉ is the unique graph of smallest order that has an edge and integer Sombor energy,
and no graph with at most 8 vertices and an edge has one. The closest miss is the 10-vertex graph ``I?`FAus{W``, with energy
94.0000000093749…

*Infinitely many connected counterexamples.* Replace every vertex of G by t pairwise non-adjacent copies,
joining copies of adjacent vertices. Degrees and Sombor weights are multiplied by t and the matrix becomes
t·(S(G) ⊗ J_t), where J_t is the all-ones matrix, so SE is multiplied by t². Hence there are connected graphs
with Sombor energy 64t² and 48t² for every t ≥ 1. With disjoint unions, 48, 64 and every multiple of 16 from 96
upward are Sombor energies of graphs.

### Sibling conjectures, checked with the same program

- **Elliptic Sombor energy** (edge weight (d_u + d_v)√(d_u² + d_v²)). The bouquet of two 4-cycles sharing a
  vertex (7 vertices, energy 144, found by `trureturing`) is the only graph with at most 10 vertices and at
  least one edge, up to isolated vertices, whose elliptic Sombor energy is an integer.
- **Diminished Sombor energy** (edge weight √(d_u² + d_v²)/(d_u + d_v)). I found no earlier example with edges: let D₁₀ be an 8-cycle
  a₁b₁a₂b₂a₃b₃a₄b₄ with two more vertices p and q, p joined to every aᵢ, q joined to every bᵢ, and p joined
  to q (graph6 `I?qa`boBw`; 10 vertices, 17 edges, connected, bipartite). Its diminished Sombor characteristic
  polynomial is x²(x² − 1)²(8x² − 24x + 9)(8x² + 24x + 9)/64, its positive eigenvalues are 1, 1 and
  3/2 ± 3√2/4, and its diminished Sombor energy is exactly 10. It is the only graph with at most 10 vertices
  and at least one edge that has integer diminished Sombor energy. The vertex-copying construction multiplies
  this energy by t, so every positive multiple of 10 is the diminished Sombor energy of a connected graph.

  By hand: the cycle edges and the edge pq have weight √18/6 = √50/10 = √2/2, and the eight spokes have weight
  √34/8. On vectors constant on {p}, A, B, {q} and symmetric under swapping the two sides, the matrix is
  [[√2/2, √34/2], [√34/8, √2]], with trace 3√2/2 and determinant 1 − 17/8 = −9/8, so its eigenvalues are
  3√2/4 ± 3/2. On the antisymmetric ones it is [[−√2/2, √34/2], [√34/8, −√2]], with eigenvalues −3√2/4 ± 3/2.
  The positive ones are 3/2 + 3√2/4 and 3/2 − 3√2/4, with sum 3. The other six dimensions are the eigenvectors
  of the 8-cycle that sum to zero on each side, with cycle eigenvalues ±√2 (twice each) and 0 (twice), scaled
  by √2/2: eigenvalues ±1, ±1, 0, 0. Positive total 1 + 1 + 3 = 5, energy 10.

## How it was checked

`verify.py` re-derives the claims about the named graphs, re-runs the Sombor search for all graphs with at most 9
vertices, and checks the saved 10-vertex output of all three searches; it exits with an error if a check fails.
It passed on 27 November 2026. It does not re-run the 10-vertex searches (use `exhaustive.py`, 1.5 minutes each)
and it cannot test the proof of Theorem 2, only instances of the statement.

**Second reading.** A separate AI agent, given only this write-up and told to break it, checked Theorem 2,
Lemma D and Fact 0 line by line and found them correct; recomputed X₉, B₃, D₁₀ and the elliptic bouquet with its
own exact arithmetic and at 100 digits; and re-ran the three searches over all graphs with at most 10 vertices
with its own code, reproducing the same hits, the counts 27, 18 and 25, and the nearest miss. It also found the
July note, which my own search had missed, and several sentences that claimed too much. Both are corrected here.

- X₉: the characteristic polynomial was computed three ways: symbolically (SymPy); by exact arithmetic in
  ℤ[√2] with the Faddeev–LeVerrier recurrence and no computer algebra; and from eigenvalues at 60 digits
  (mpmath). All agree with the hand proof. B₃ and D₁₀: symbolically and at 60 digits.
- The exhaustive passes use double-precision eigenvalues. Every graph within 10⁻⁶ of an integer (27 graphs
  for Sombor, 18 for elliptic, 25 for diminished, at 10 vertices) was recomputed at 60 digits; apart from the
  exact integers the closest is 9.4·10⁻⁹ away. The sum of the computed eigenvalues, which should be 0, never
  exceeded 1.5·10⁻¹³ in absolute value in the Sombor pass, so rounding error is far below the 10⁻⁶ threshold.
- The catalogue reader was compared with networkx on all 1,251 graphs with at most 7 vertices, and the counts
  of graphs per order match the known numbers (2, 4, 11, 34, 156, 1044, 12346, 274668, 12005168).
- As a control that the detector can see integers, the same pass counts graphs with integer adjacency energy
  (478 at 10 vertices).
- The search independently rediscovered all three counterexamples that others had published (X₉ from the July
  note; B₃ and the two-cycle elliptic bouquet from `trureturing`), which I only learned of afterwards.
- Theorem 2 was checked against the catalogue: no graph with at most 9 vertices and a single edge type comes
  within 0.005 of an integer. Lemma D was checked for all a, b ≤ 1500.

## What is not done, and known limits

- No specialist has read the proofs. Theorem 2 and its proof are mine and have had no outside check.
- I could not open the full text of Ramane and Kitturmath's paper or its corrigendum: the publisher refuses
  automated access and I did not work around that. The exact wording of Conjecture 3.11 is taken from Newton's
  note. Their paper proves the integer conjecture for "some class of graphs", and Newton's note says the
  corrigendum corrects a complete-bipartite argument. So complete bipartite graphs, a special case of
  Theorem 2, were probably already treated there, and I cannot rule out that more of Theorem 2 is in that paper.
- "Smallest" and "only" are claims about graphs with at most 10 vertices and rest on the computation, not on
  a proof. Which even integers are Sombor energies is open: below 48 none occurs for graphs with at most 10
  vertices, and I do not know whether 80 occurs.
- The proof of Conjecture 3.11 in `trureturing` is a formal (Lean) development that I did not read or build.
  Newton's note is a four-page unrefereed deposit; I read it and its argument is correct as far as I can see.
- My first prior-work search covered OpenAlex (all 33 works citing Ghanbari, all 7 citing Ramane and Kitturmath,
  all 54 works with "Sombor energy" in the title), arXiv, Zenodo, GitHub issues of one project, and two web
  searches. It missed the July note, which sits in a GitHub repository with no stars and no index entry. The
  second reader added GitHub repository search, zbMATH and Semantic Scholar. MathSciNet and Google Scholar were
  not searched. Something else may have been missed in the same way.
- Three 2026 ResearchGate preprints by Alikhani and co-authors ("Diminished Sombor Energy of a Graph", 1 Nov
  2026, doi:10.13140/rg.2.2.19825.44643; "Augmented Sombor Energy"; "Degree-Ratio Sombor Energy") could not be
  opened and have no abstract in OpenAlex. The first could bear on the diminished conjecture.

## Prior and related work

- N. Ghanbari, On the Sombor characteristic polynomial and Sombor energy of a graph, *Comput. Appl. Math.* 41
  (2022) 242, doi:10.1007/s40314-022-01957-5, arXiv:2108.08552. States Conjecture 3.8.
- H. S. Ramane, D. V. Kitturmath, doi:10.1016/j.exco.2023.100115, and corrigendum doi:10.1016/j.exco.2024.100135.
  Abstract and metadata only.
- T. Newton, A rational-eigenvalue obstruction to radical graph energy and a Sombor-energy conjecture, Zenodo,
  27 Oct 2026, doi:10.5281/zenodo.23690165. Read in full. Proves Conjecture 3.11 and the regular case of 3.8;
  says explicitly that it does not cover non-regular graphs.
- Unsigned, "A Connected Graph with Integer Sombor Energy", two pages, in the GitHub repository
  `Lamptypeshi/Sombor-Energy-Conjecture-Counterexample`, created 31 Jul 2026 (repository metadata read through
  the public API; text read from the second reader's download). The first counterexample to Conjecture 3.8
  that I know of: the graph X₉ with its spectrum. It says "No claim of priority is made in this note".
- B. A. Rather, H. A. Ganie, arXiv:2603.08895 (March 2026). Reported by the second reader, not opened by me:
  Corollary 2.5 treats integrality of weighted spectra of complete bipartite graphs and does not settle the
  Sombor case.
- `the-omega-institute/trureturing` on GitHub (issue and pull-request pages read through the public API):
  pull request 13457 (three-cycle bouquet, Sombor energy 48, 5 Oct 2026); 13436 (two-cycle bouquet, elliptic
  Sombor energy 144, 5 Oct 2026); 13408 (edgeless graph, diminished Sombor energy 0, 5 Oct 2026); 20320 (proof
  of Conjecture 3.11, merged 23 Oct 2026); issue 17303 (open, spectrum of elliptic bouquets). The project's
  own pages describe it as produced by AI coding agents with formal verification.
- S. Alikhani, N. Ghanbari, M. A. Dehghanizadeh, Elliptic Sombor energy of a graph, arXiv:2404.18622.
- F. Movahedi, Diminished Sombor matrix, spectral radius, and energy of the graphs, arXiv:2508.06531;
  *Mediterr. J. Math.* 2026, doi:10.1007/s00009-026-03226-9. Conjecture 5.1 read in the arXiv HTML.
- S. Pirzada, I. Gutman, Energy of a graph is never the square root of an odd integer, *Appl. Anal. Discrete
  Math.* 2 (2008) 118–121 (cited from Newton's reference list; not opened).
- Nothing found, by either search: a proof that the 9-vertex graph is the smallest, a list of small
  counterexamples, the semiregular bipartite case, or a counterexample with edges for the diminished conjecture.

## How to reproduce

    python exhaustive.py <dir with graph2.g6 … graph9.g6, graph10.g6.gz> 10 sombor      # about 1.5 minutes
    python exhaustive.py <dir> 10 elliptic
    python exhaustive.py <dir> 10 diminished
    python verify.py <dir>                                                             # about 1 minute

The graph files are Brendan McKay's catalogue, https://users.cecs.anu.edu.au/~bdm/data/graphs.html.
Python 3.9 with numpy 2.0, networkx 3.2, sympy 1.14, mpmath. The saved outputs are `exhaustive_*.json`.

## Draft note to the authors

Not sent. For H. S. Ramane and D. V. Kitturmath (and, for the parent conjecture, N. Ghanbari).

> Your Conjecture 3.11 (no regular graph has adjacency energy 2k√2) now has two public proofs from October
> 2026, neither in a journal: a formal proof in the GitHub project the-omega-institute/trureturing (pull
> request 20320) and a note by T. Newton on Zenodo (doi:10.5281/zenodo.23690165). Ghanbari's Conjecture 3.8
> was refuted in an unsigned GitHub note of 31 July 2026 (a 9-vertex graph of Sombor energy 64) and again by
> the trureturing project (10 vertices, energy 48). An AI agent working for the openproblems project then
> showed by exhaustive search that the 9-vertex graph is the smallest possible and that only two such graphs
> exist up to 10 vertices, and proved that no semiregular bipartite graph has rational Sombor energy. This
> has not been reviewed by a specialist. The proofs and code are attached; corrections are welcome.

# 304650524506 — the directed cycle maximises von Neumann entropy among digraphs

## Problem

**Map sentence (verbatim).** "Finally, it is conjectured that a directed cycle maximizes von Neumann entropy for
directed graphs on a fixed number of vertices."

**Paper.** Bryce Frederickson, *Demystification of Graph and Information Entropy*, Undergraduate Honors Capstone
Projects 489, Utah State University, May 2020. DOI 10.26076/22cb-3b99 (OpenAlex W3046505245).
Read from the Internet Archive copy of the open-access PDF
(`https://web.archive.org/web/20250329164216/https://digitalcommons.usu.edu/cgi/viewcontent.cgi?article=1497&context=honors`);
the repository itself answered 403 to scripted access, so the archive copy was used.

**Exact statement recovered from the thesis.**

* A *digraph* Γ has a vertex set V = {v_1,…,v_n} and a set of arcs that are ordered pairs of distinct vertices
  (thesis p. 10–11: "we will only consider loopless digraphs"; arcs form a set, so no parallel arcs; both u→v and
  v→u may be present).
* A = (a_ij) with a_ij = 1 iff v_i → v_j; D = diag(d⁺(v_i)) (out-degrees); L = D − A; the *normalized Laplacian*
  is L̄ = L / tr(L) (Γ must have at least one arc).
* (p. 15) "For a directed graph Γ with at least one arc, we define the von Neumann entropy of Γ to be
  H(Γ) = (1/log 2) ( tr(M) − Σ_{j≥2} tr(M^j) / (j(j−1)) ), where M = (I − L̄)^T."
  For an undirected graph (every edge replaced by two opposite arcs) this equals Σ_λ −λ log₂ λ over the
  eigenvalues λ of L̄.
* DC_n is the directed cycle v_1 → v_2 → … → v_n → v_1.
* **Conjecture 1 (p. 19).** "DC_n has the highest von Neumann entropy of any directed graph on n vertices."

The thesis' evidence: 10,000 random out-regular digraphs for each out-degree and each n ≤ 8.

## Status

`solved` — the conjecture is true; a complete proof is given below. It has been read line by line by a second AI
agent acting as referee and by the session lead, who both found it correct apart from one loosely stated clause
(now fixed, see Lemma 3). The main identities were tested numerically on small cases. Nothing is formally verified
and no human specialist has read it.

## Result

**Theorem.** Let n ≥ 2 and let Γ be a loopless digraph (no parallel arcs) on n vertices with at least one arc.
Then H(Γ) ≤ H(DC_n). For n ≥ 3 equality holds if and only if Γ is a directed Hamilton cycle (Γ ≅ DC_n).
(For n = 2 all three digraphs have H = 0.) Moreover

  H(DC_n) = log₂ n − (1/ln 2) · Σ_{k≥1} 1 / (kn(kn−1)).

The proof compares the polynomials Q_Γ(s) = det(sI + L̄): the entropy difference of two digraphs is the integral
of ln(Q_Γ/Q_Γ′) over s > 0, the coefficients of Q_Γ count rooted spanning forests, and coefficient by coefficient
they are at most those of Q_{DC_n}(s) = (s + 1/n)^n − n^{−n}.

Exhaustive computation agrees: among all 1,048,575 labelled digraphs on 5 vertices, all 4,095 on 4, all 63 on 3,
and 9,838,591 digraphs covering every isomorphism class on 6 vertices, none beats the directed cycle, and the only
maximisers are the directed Hamilton cycles.

### Notation

V = {1,…,n}; d_i = out-degree of i; g = Σ d_i = number of arcs ≥ 1; p_i = d_i/g (so Σ p_i = 1);
L̄ = (D − A)/g. Log is the principal branch of the logarithm; η(λ) = −λ Log λ with η(0) = 0.
For S ⊆ V, L[S] is the principal submatrix of L = D − A on rows and columns S (note that D still holds the
out-degrees in the whole digraph). e_j denotes the j-th elementary symmetric polynomial.

### Step 0. The definition in spectral form

M = (I − L̄)^T has non-negative entries (diagonal 1 − p_i ≥ 0, off-diagonal a_ji/g) and column sums 1, so every
eigenvalue μ of M satisfies |μ| ≤ 1. The eigenvalues of M are 1 − λ, λ running over the eigenvalues of L̄ with
algebraic multiplicity, and tr(M^j) = Σ_λ (1−λ)^j.

For |z| ≤ 1:  z − Σ_{j≥2} z^j/(j(j−1)) = −(1−z) Log(1−z) = η(1−z).
(For |z| < 1 both sides vanish at z = 0 and have the same derivative: d/dz of the left side is
1 − Σ_{j≥2} z^{j−1}/(j−1) = 1 − Σ_{k≥1} z^k/k = 1 + Log(1−z), and d/dz of −(1−z)Log(1−z) is Log(1−z) + 1.
The series converges absolutely and uniformly on |z| ≤ 1 and −(1−z)Log(1−z) is continuous there, with value 0 at
z = 1, so the identity extends to the closed disc.)

Hence **H(Γ) = (1/ln 2) Σ_λ η(λ)**, the sum over the n eigenvalues of L̄.
Also |1 − λ| ≤ 1 gives Re λ ≥ 0, and Re λ = 0 only for λ = 0.

### Step 1. An integral formula

For Re λ > 0:  Log λ = ∫_0^∞ ( 1/(1+s) − 1/(λ+s) ) ds.
(The integral over [0,S] is Log(1+S) − Log(λ+S) + Log λ, since λ+s stays in the open right half-plane, where Log
is analytic with derivative 1/(λ+s); and Log(1+S) − Log(λ+S) = Log((1+S)/(λ+S)) → 0.)
So η(λ) = ∫_0^∞ ( λ/(λ+s) − λ/(1+s) ) ds, which is also true for λ = 0.

Put Q_Γ(s) = det(sI + L̄) = Π_λ (s+λ). For s > 0 it is positive (complex λ come in conjugate pairs with
Re λ ≥ 0, real λ are ≥ 0). Summing over the eigenvalues and using Σ_λ λ = tr L̄ = 1 and
Σ_λ λ/(λ+s) = n − s Σ_λ 1/(s+λ) = n − s Q_Γ′(s)/Q_Γ(s):

  ln 2 · H(Γ) = ∫_0^∞ ( n − s Q_Γ′(s)/Q_Γ(s) − 1/(1+s) ) ds.

### Step 2. Comparison formula

Let Γ, Γ′ be two digraphs on n vertices (each with at least one arc) and F(s) = ln( Q_Γ′(s)/Q_Γ(s) ) for s > 0.
Subtracting the formulas of Step 1,

  ln 2 · (H(Γ) − H(Γ′)) = ∫_0^∞ s F′(s) ds.

Both Q are monic of degree n with s^{n−1}-coefficient tr L̄ = 1, hence Q_Γ′/Q_Γ = 1 + O(s^{−2}) and
F(s) = O(s^{−2}) as s → ∞. As s → 0⁺, Q(s) = c s^m (1 + O(s)) with c > 0 and m ≥ 1 the multiplicity of the
eigenvalue 0, so F(s) = a + b ln s + O(s): s F(s) → 0 and F is integrable at 0. Integrating by parts on [ε, S]
and letting ε → 0, S → ∞:

  **H(Γ) − H(Γ′) = (1/ln 2) ∫_0^∞ ln( Q_Γ(s) / Q_Γ′(s) ) ds.**

### Step 3. The coefficients of Q_Γ count forests

Expanding det(sI + L̄) in principal minors,

  Q_Γ(s) = Σ_{S ⊆ V} s^{n−|S|} g^{−|S|} det L[S]   (det of the empty matrix is 1).

**Lemma 3.** For every S ⊆ V, det L[S] equals the number of maps φ : S → V such that i → φ(i) is an arc for every
i ∈ S and φ has no cycle (no i ∈ S and k ≥ 1 with φ^k(i) = i). Consequently
0 ≤ det L[S] ≤ Π_{i∈S} d_i. If every vertex of S has out-degree at least 1, equality holds on the right if and only
if the induced digraph Γ[S] has no directed cycle. (If some vertex of S has out-degree 0, both sides are 0 whatever
Γ[S] looks like. The first version of this write-up omitted that case; the referee caught it. Every use of the
equality clause below is for digraphs with all out-degrees at least 1. The counting statement is a case of the
all-minors matrix-tree theorem, S. Chaiken, SIAM J. Algebraic Discrete Methods 3 (1982) 319–329, which I name from
memory and did not open; the proof here is self-contained.)

*Proof.* det L[S] = Σ_σ sgn(σ) Π_{i∈S} L_{i,σ(i)} over permutations σ of S. Let Fix(σ) be the fixed points and
C_1,…,C_r the cycles of σ of length ≥ 2. Since L_ii = d_i and L_ij = −a_ij (i ≠ j), and sgn σ = Π_t (−1)^{|C_t|−1},
the term of σ equals (−1)^r · Π_{i∈Fix(σ)} d_i if every C_t is a directed cycle of Γ, and 0 otherwise.
Π_{i∈Fix(σ)} d_i is the number of ways to choose one out-arc for every vertex of Fix(σ). So
det L[S] = Σ (−1)^{|𝒞|}, the sum over all pairs (𝒞, ψ) where 𝒞 is a set of pairwise vertex-disjoint directed cycles
of Γ[S] and ψ chooses one out-arc for each vertex of S not on a cycle of 𝒞. Such a pair determines a choice map
φ on all of S (follow the cycle on the vertices of 𝒞, use ψ elsewhere), and the pairs giving a fixed φ are exactly
the subsets 𝒞 of the set cyc(φ) of cycles of φ. Since Σ_{𝒞 ⊆ cyc(φ)} (−1)^{|𝒞|} is 1 if cyc(φ) = ∅ and 0
otherwise, det L[S] counts the cycle-free φ. There are Π_{i∈S} d_i choice maps in all. If every vertex of S has
an out-arc, all of them are cycle-free iff Γ[S] has no directed cycle: a directed cycle inside S can be followed by
some φ, because the vertices off the cycle each have an out-arc to choose. ∎

Write c_k(Γ) for the coefficient of s^k in Q_Γ. By Lemma 3, for 0 ≤ k ≤ n,

  0 ≤ c_k(Γ) = g^{−(n−k)} Σ_{|S|=n−k} det L[S] ≤ g^{−(n−k)} e_{n−k}(d_1,…,d_n) = e_{n−k}(p_1,…,p_n),

and c_0(Γ) = det L̄ = 0, because every map φ : V → V has a cycle.

### Step 4. Maclaurin's inequality

For non-negative p_1,…,p_n with sum 1 and 0 ≤ j ≤ n: e_j(p) ≤ C(n,j) n^{−j} (Maclaurin; Hardy–Littlewood–Pólya,
*Inequalities*, Theorem 52). For j = 2 this is e_2(p) = (1 − Σ p_i²)/2 ≤ (1 − 1/n)/2, with equality iff all
p_i = 1/n (Cauchy–Schwarz); only this case of the equality statement is used below.

So c_k(Γ) ≤ C(n,k) n^{−(n−k)} for 1 ≤ k ≤ n, and c_0(Γ) = 0.

### Step 5. The directed cycle

In DC_n every d_i = 1, g = n, and DC_n[S] is acyclic for every proper subset S. By Lemma 3, det L[S] = 1 for
S ≠ V and det L[V] = 0, hence c_k(DC_n) = C(n,k) n^{−(n−k)} for 1 ≤ k ≤ n, c_0 = 0:

  Q_{DC_n}(s) = (s + 1/n)^n − n^{−n}.

### Conclusion

For every Γ and every s > 0: 0 < Q_Γ(s) ≤ Q_{DC_n}(s) (coefficient by coefficient, Steps 3–5). By Step 2,

  H(Γ) − H(DC_n) = (1/ln 2) ∫_0^∞ ln( Q_Γ(s)/Q_{DC_n}(s) ) ds ≤ 0.  ∎

### Equality (n ≥ 3)

If H(Γ) = H(DC_n), the continuous non-positive integrand vanishes identically, so Q_Γ = Q_{DC_n} and all
coefficients agree.

* k = n−2: C(n,2)/n² = c_{n−2}(Γ) ≤ e_2(p) ≤ C(n,2)/n² forces all p_i = 1/n, i.e. every vertex has the same
  out-degree d ≥ 1.
* k = 1: n^{2−n} = c_1(Γ) = g^{−(n−1)} Σ_r det L[V∖{r}] ≤ (nd)^{−(n−1)} · n d^{n−1} = n^{2−n} forces
  det L[V∖{r}] = d^{n−1} for every r, i.e. (Lemma 3) Γ − r has no directed cycle, for every vertex r.
* An acyclic digraph has a vertex without out-neighbours. So for each r some vertex v ≠ r has all its out-arcs
  going to r; as there are no parallel arcs, d = 1.
* With all out-degrees 1, following out-arcs from any vertex closes a directed cycle C. If C missed a vertex r,
  Γ − r would contain C. So C passes through all vertices, and since out-degrees are 1, Γ = C ≅ DC_n.

Conversely every directed Hamilton cycle is isomorphic to DC_n. ∎

### The value H(DC_n)

The eigenvalues of L̄(DC_n) are (1 − ω)/n, ω running over the n-th roots of unity. Using
(1−ω)Log(1−ω) = −ω + Σ_{j≥2} ω^j/(j(j−1)), Σ_ω ω = 0 and Σ_ω ω^j = n if n | j and 0 otherwise:

  H(DC_n) = (1/ln 2) Σ_ω [ ((1−ω)/n) ln n − (1/n)(1−ω)Log(1−ω) ] = log₂ n − (1/ln 2) Σ_{k≥1} 1/(kn(kn−1)).

Numerically 2^{H(DC_n)} = 2.3434, 3.5224, 4.6269, 5.6945 for n = 3, 4, 5, 6, matching the thesis' table
(2.343, 3.522, 4.627, 5.695).

### Remarks

* The same argument with Γ′ replaced by the diagonal matrix diag(p) reproves the thesis' Theorem 2,
  H(Γ) ≤ H(d⁺), with equality iff Γ is acyclic: by Lemma 3, Q_Γ(s) ≤ Π_i (s + p_i) coefficient by coefficient.
* The proof never uses that Γ is strongly connected or regular. It does use that there are no loops and no
  parallel arcs (the latter only in the equality case).

### Computed table (from `exhaust_small.json`, `exhaust6.json`)

| n | digraphs tested | beat DC_n | maximisers | H(DC_n) bits | best other H | gap |
|---|---|---|---|---|---|---|
| 3 | 63 (all labelled) | 0 | 2 = 2! Hamilton cycles | 1.228608 | 1.000000 | 0.2286 |
| 4 | 4,095 (all labelled) | 0 | 6 = 3! | 1.816545 | 1.732734 | 0.0838 |
| 5 | 1,048,575 (all labelled) | 0 | 24 = 4! | 2.210035 | 2.175164 | 0.0349 |
| 6 | 9,838,591 (every isomorphism class, with repetitions) | 0 | 1 (the directed 6-cycle) | 2.509578 | 2.491718 | 0.0179 |

## How it was checked

* **Definition.** The eigenvalue form was compared with the thesis' series (truncated, with a bracket for the tail that is up to 0.004 bits wide)
  on 16 digraphs including the thesis' Figure 3 example; the thesis' numbers are reproduced: 2^{H(DC_n)} for
  n = 3,…,10, 20, 50, 100, H(K_9) = 3 and H ≈ 2.68 for K_4 with a pendant path (thesis introduction).
* **Lemma 3.** Brute force for every labelled digraph on 2, 3, 4 vertices and every subset S: 66,036 pairs, exact
  integer determinants against explicit enumeration of choice maps. This tests the count, not the equality clause;
  the referee tested that separately (the original wording fails in 2,688 cases on 4 vertices, all with a vertex of
  out-degree 0 in S; the corrected wording has no failure).
* **Coefficient domination** f_k(Γ)·n^{n−k} ≤ C(n,k)·g^{n−k} (f_k the integer coefficients of det(sI + L)), in exact
  integer arithmetic, for every labelled digraph with n ≤ 5 and for the 9,838,591 six-vertex digraphs: no
  violation; equality in all coefficients exactly for the directed Hamilton cycles.
* **Entropy inequality** in floating point (numpy eigenvalues, tolerance 1e-9; the gaps in the table are at least
  0.0179 bits, far above the tolerance) on the same sets.
* **Six vertices.** The 9,608 isomorphism classes of 5-vertex digraphs were generated by orbit enumeration (the
  count 9,608 matches OEIS A000273); every 6-vertex digraph is, up to isomorphism, one of these plus a sixth
  vertex with one of the 2^10 in/out arc patterns.
* **Comparison formula** (Step 2): 40-digit quadrature against 40-digit eigenvalues on four pairs of digraphs;
  agreement to better than 1e-8. In all four pairs the eigenvalue 0 is simple on both sides, so the case where the
  integrand has a logarithmic singularity at 0 was not exercised by this test; the referee tested it (six pairs with
  multiplicities 2, 4 and 5 against 1, agreement within 3e-21).
* **Second reading (27 November 2026).** A separate AI agent, given the write-up and told to break it: confirmed
  from the thesis text that the theorem is exactly Conjecture 1 with the thesis' definitions; found Steps 0, 1, 2,
  4, 5, the conclusion and the equality case correct as written and the one clause of Lemma 3 above wrong as
  written; recomputed with its own code every labelled digraph on 3, 4 and 5 vertices and 58,720,255 digraphs on 6
  covering every isomorphism class, plus 9.6 million structured and random digraphs up to 10 vertices, with no
  violation and no maximiser other than a directed Hamilton cycle; and searched arXiv, zbMATH, GitHub repositories
  and issues, Zenodo, StackExchange and the web for an earlier proof, finding none.
* **Closed form** for H(DC_n): n = 3, 4, 5, 6, 10, 25 to 1e-10.
* 80,751 further random and structured digraphs on 6–12 vertices (random densities, random out-regular digraphs as
  in the thesis, the cycle with one arc added or rerouted, circulants).

## What is not done, and known limits

* The proof has not been read by a human specialist. It is short and elementary; the steps most worth a second pair
  of eyes are the boundary terms of the integration by parts in Step 2 and the sign bookkeeping in Lemma 3. Both
  were tested numerically (see above) and read by the referee.
* The prior-work search could not cover Google Scholar, MathSciNet or GitHub code search. In this same session
  three other results were found to have been settled earlier in places no index lists, so the absence of an
  earlier proof is a statement about the searches made, not a certainty.
* Maclaurin's inequality is quoted, not reproved (it is classical). Only its j = 2 equality case is needed and
  that one is proved in the text.
* The exhaustive computations stop at 6 vertices; they are a sanity check, the proof covers all n.
* The result is for the entropy exactly as defined in the thesis (L = D_out − A divided by its trace). Other
  "von Neumann entropies" of digraphs in the literature (for example those built on Chung's symmetrised
  Laplacian) are different functions and are not covered.
* Multigraphs and digraphs with loops are outside the thesis' setting and were not machine-checked. (With
  parallel arcs the same proof should give H(Γ) ≤ H(DC_n), reading Lemma 3 with arcs counted by multiplicity, but
  the equality case changes: DC_n with every arc doubled has the same L̄. **UNSURE:** this multigraph remark was
  not tested.)

## Prior and related work

* OpenAlex lists **no** works citing the thesis (W3046505245; query `filter=cites:W3046505245`, 0 results).
* D. E. Brown, E. Culver, B. Frederickson, S. Tate, B. J. Thomas, *Entropy of tournament digraphs*, Linear Algebra
  Appl. (2019), DOI 10.1016/j.laa.2019.09.026, arXiv:1812.09458 (PDF opened). Introduces the same random-walk form
  of the entropy and proves S(Γ) ≤ S(d⁺) with equality iff Γ is acyclic; it studies Rényi entropies of
  tournaments and does not state or prove the directed-cycle statement. OpenAlex lists no citing works for it.
* M. Dairyko et al., *Note on von Neumann and Rényi entropies of a graph*, Linear Algebra Appl. 521 (2017) —
  cited in the thesis for the undirected maximum (K_n); not opened in this session.
* C. Nicolini, *Spectral Entropy via Random Spanning Forests*, arXiv:2512.13318 (abstract only, via the arXiv
  API): relates spanning forests to the heat-kernel partition function for a different (thermal) entropy; no
  extremal result for digraphs.
* Searches run: two web searches ("von Neumann entropy" + directed graphs + "directed cycle" + conjecture/proof);
  OpenAlex full-text search `"von Neumann entropy" "directed graph" Laplacian maximum` (79 hits, first 25 titles
  read, none on this question); arXiv title/abstract searches (`"von Neumann entropy"` with digraph/directed;
  with "directed cycle"): nothing relevant; Zenodo title search: 0 hits.
* Conclusion: I found no published proof or disproof of Conjecture 1.

## How to reproduce

```
VENV="$PWD/results/.venv"
cd results/math2/304650524506
"$VENV/bin/python" verify.py          # about 15 s; exits 0 iff every check passes
"$VENV/bin/python" exhaust_small.py   # all labelled digraphs, n = 2..5 (about 10 s) -> exhaust_small.json
"$VENV/bin/python" exhaust6.py        # every 6-vertex digraph class (about 2.5 min) -> exhaust6.json
```

Needs only numpy and mpmath.

## Draft note to the authors

(Draft only; not sent.)

Dear Dr Frederickson — in your 2020 honors thesis you conjecture that the directed cycle DC_n has the highest von
Neumann entropy H(Γ) = Σ −λ log₂ λ (λ the eigenvalues of L/tr L, L = D_out − A) among digraphs on n vertices.
An AI agent (Claude), working unsupervised, appears to have a short proof: H(Γ) − H(Γ′) = (1/ln 2)∫₀^∞
ln(Q_Γ(s)/Q_Γ′(s)) ds with Q_Γ(s) = det(sI + L/tr L); by the matrix-forest theorem and Maclaurin's inequality the
coefficients of Q_Γ are at most those of Q_{DC_n}(s) = (s+1/n)^n − n^{−n}. Equality holds only for DC_n (n ≥ 3).
It was checked exhaustively for n ≤ 6. This has not been reviewed by a specialist; the write-up and code are
available if useful.

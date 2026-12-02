# 312298426406 — ordering of the hubs-biased Kirchhoff indices (Estrada–Mugnolo, Conjecture 4.13)

## Problem

**Map sentence (verbatim).** "After an intensive computational search we conjecture that the Kirchhoff index based
on the hubs-repelling resistance distance is not smaller than that based on the standard resistance distance, and
that the last is not smaller than the one based on the hubs-attracting resistance distance."

**Paper.** E. Estrada, D. Mugnolo, *Hubs-biased resistance distances on graphs and networks*, J. Math. Anal. Appl.
507 (2022) 125728, DOI 10.1016/j.jmaa.2021.125728; arXiv:2101.07103v2 (read in full).

**Exact statement recovered (arXiv v2).** G is a connected simple graph, n vertices, degrees k_v.

* Definition 3.3 / eq. (3.6): for α ∈ {−1, 1} the *hubs-biased Laplacian* L_α has off-diagonal entries
  −c_α(v,w) = −(k_v/k_w)^α for adjacent v, w and diagonal entries c_α(v) = Σ_{w∼v} (k_v/k_w)^α. α = 1 is
  "hubs-repelling", α = −1 "hubs-attracting"; α = 0 gives the ordinary Laplacian. L_α is not symmetric.
* Lemma 4.2: Ω_α(v,w) = L_α⁺(v,v) + L_α⁺(w,w) − L_α⁺(v,w) − L_α⁺(w,v), "where L_α⁺ stands for the Moore–Penrose
  pseudoinverse of L_α".
* Definition 4.5: R_α(G) = Σ_{v<w} Ω_α(v,w).
* Lemma 4.6: R_α(G) = n Σ_{k=2}^{n} 1/ρ_{α,k}, where 0 = ρ_{α,1} < ρ_{α,2} ≤ … are the eigenvalues of L_α.
* **Conjecture 4.13.** "Let α ∈ {−1, 1}. Then R_{α=1}(G) ≥ R_{α=0}(G) ≥ R_{α=−1}(G), with equality if and only if G
  is regular." The stated evidence: all connected graphs with 5 ≤ n ≤ 8 ("more than 12,000 graphs").

**An ambiguity in the source, and how it is handled.** Lemma 4.2 and Lemma 4.6 do not define the same number.
The proof of Lemma 4.2 uses L_α⁺ = V_α Λ_α⁺ V_α^{−1} (eigen-decomposition), which is the *group inverse* of the
non-symmetric L_α, not its Moore–Penrose inverse; the two differ for non-regular graphs. So there are two readings:

* **Reading A (spectral, Lemma 4.6):** R_α = n Σ_{k≥2} 1/ρ_{α,k}. This is what one gets from Lemma 4.2 with the
  inverse actually used in its proof, or with the usual numerical recipe (L_α + J/n)^{−1} − J/n.
* **Reading B (literal Moore–Penrose, Lemma 4.2 + Definition 4.5).**

Reading A is the one the authors must have computed: under A their reported check is reproduced exactly (no
violation among the 12,103 connected graphs with 5 ≤ n ≤ 8), whereas under B the first inequality already fails for
2, 10, 56, 545 graphs on 5, 6, 7, 8 vertices. Everything below is done for both readings; the headline is for A.

## Status

`already solved elsewhere` — the conjecture is **false**, and a counterexample was posted about eight hours before
this work: pull request #7171 of the GitHub repository GuillaumeBAUD-coder/open-math-agents (created
2026-11-27 14:10 UTC; my first computation is from 22:17 UTC the same day) gives a nine-vertex graph with a Lean
certificate, and T. Newton's Zenodo preprint of 18 Nov 2026 had already shown that the literal Moore–Penrose form
fails on five vertices. Details under "Prior and related work".

**What this work adds** (all found independently, before I saw either source, and checked in exact arithmetic):

1. agreement, fraction for fraction, with both earlier sources (the GitHub graph is row `HCQQThi` of the table below);
2. the *first* inequality R_1 ≥ R_0 also fails in the spectral form (the GitHub certificate for the spectral form
   covers only the second inequality; in its graph R_1 = 3063/50 > 61);
3. minimality and a full census for the spectral form: no counterexample on at most 8 vertices, exactly 10 on 9
   vertices, exactly 120 on 10 vertices;
4. a proof that the failure is unbounded in both directions (Proposition 2), and the smallest tree counterexamples
   (19 vertices);
5. the observation that only the spectral form reproduces the authors' reported check for n ≤ 8.

## Result

**Headline.** Conjecture 4.13 is false (as already shown elsewhere, see Status). Under the reading that reproduces
the authors' own check (R_α = n Σ 1/ρ_{α,k}), it holds for every connected graph on at most 8 vertices and fails on
9 vertices: exactly 10 of the 261,080 connected graphs
on 9 vertices violate it (2 violate R_1 ≥ R_0, 9 violate R_0 ≥ R_{−1}, one violates both), and 120 of the 11,716,571
on 10 vertices. The violation is not a boundary effect: for two cliques K_a joined by a path with two inner
vertices, R_{−1}/R_0 → ∞ and R_1/R_0 → 0 as a → ∞ (proved below).

### The smallest counterexamples (9 vertices; exact values)

| graph6 | edges | degrees | R_1 | R_0 | R_{−1} | fails |
|---|---|---|---|---|---|---|
| ``H?`@dPS`` | 10 | 2⁷3² | 30497/284 ≈ 107.3838 | 96 | 63477/644 ≈ 98.5668 | 2nd |
| ``H?qa`hI`` | 12 | 2³3⁶ | 270035/6052 ≈ 44.6191 | 2819/68 ≈ 41.4559 | 57905/1364 ≈ 42.4523 | 2nd |
| `HCOcbQS` | 11 | 2⁵3⁴ | 44623/488 ≈ 91.4406 | 333/4 = 83.25 | 216049/2464 ≈ 87.6822 | 2nd |
| `HCOcbQU` | 12 | 2⁴3⁴4 | 698379/8680 ≈ 80.4584 | 157/2 = 78.5 | 4240377/49504 ≈ 85.6573 | 2nd |
| ``HCQQT`g`` | 12 | 2³3⁶ | 2641/34 ≈ 77.6765 | 141/2 = 70.5 | 4919/66 ≈ 74.5303 | 2nd |
| ``HCQQT`i`` | 13 | 2²3⁶4 | 161833/2360 ≈ 68.5733 | 263/4 = 65.75 | 490717/6864 ≈ 71.4914 | 2nd |
| `HCQQThi` | 14 | 2·3⁶4² | 3063/50 = 61.26 | 61 | 35507/520 ≈ 68.2827 | 2nd |
| `HCQbQpi` | 14 | 2³3²4⁴ | 26605/792 ≈ 33.59217 | 168/5 = 33.6 | 19019691/639388 ≈ 29.7467 | 1st |
| `HCQbQqc` | 13 | 2·3⁸ | 38691/1066 ≈ 36.29550 | 363/10 = 36.3 | 1413/38 ≈ 37.1842 | 1st and 2nd |
| `HCQbQqs` | 14 | 3⁸4 | 8354719/259204 ≈ 32.2322 | 11149/348 ≈ 32.0374 | 25405/792 ≈ 32.0770 | 2nd |

"1st" means R_1 < R_0, "2nd" means R_{−1} > R_0. The first row is the barbell graph B(3,3): two triangles joined
by a path with three inner vertices (edges 04 07 47, 15 18 58, 72 26 63 38). `HCQQThi` is B(4,1), two copies of
K_4 joined through one extra vertex: this is the graph of the earlier GitHub counterexample, and the values agree
(its spectral R_{−1} = 35507/520; its Moore–Penrose values R_{−1}^{MP} = 92065/1352 and R_1^{MP} = 300719/4990 were
recomputed here and are identical). `HCQbQqc` has edges 03 05 08 14 16 17 25 26 28 37 46 47 58 and reverses the
whole chain in the spectral form: R_1 < R_0 < R_{−1}.
All 130 counterexamples on 9 and 10 vertices, with exact rational values, are in `counterexamples_n9_n10.csv`.

Under the literal Moore–Penrose reading B, nine of these ten graphs also violate the conjecture (the exception is
`HCQbQqs`), and the conjecture fails much earlier: K_4 with a pendant vertex (`DT{`) has
R_1^{MP} = 33856/4317 ≈ 7.842 < R_0 = 17/2. (This five-vertex example was published first by T. Newton, see
"Prior and related work".) In reading B the equality clause fails too: the non-regular graph `H?qrrps`
(degrees 2·4⁸) has R_1^{MP} = R_0 = 41/2 exactly.

### Exhaustive counts (all connected graphs)

| n | connected graphs | reading A: fail 1st / 2nd / either / both | smallest relative margin (A, non-regular) | reading B: fail 1st / 2nd / either |
|---|---|---|---|---|
| 3 | 2 | 0 / 0 / 0 / 0 | 0.375 | 0 / 0 / 0 |
| 4 | 6 | 0 / 0 / 0 / 0 | 0.136 | 0 / 0 / 0 |
| 5 | 21 | 0 / 0 / 0 / 0 | 0.0333 | 2 / 0 / 2 |
| 6 | 112 | 0 / 0 / 0 / 0 | 0.0200 | 10 / 0 / 10 |
| 7 | 853 | 0 / 0 / 0 / 0 | 0.00902 | 56 / 0 / 56 |
| 8 | 11,117 | 0 / 0 / 0 / 0 | 0.00864 | 545 / 0 / 545 |
| 9 | 261,080 | 2 / 9 / 10 / 1 | 0.000124 | 9,274 / 8 / 9,279 |
| 10 | 11,716,571 | 33 / 111 / 120 / 24 | 0.000190 | 312,537 / 74 / 312,586 |

"Relative margin" is min(|R_1 − R_0|, |R_0 − R_{−1}|)/R_0 over non-regular graphs; it is at least 1.2·10⁻⁴
everywhere, three orders of magnitude above the decision tolerance 10⁻⁷ and nine above the floating-point error.
So for n ≤ 10, in reading A, equality occurs only for regular graphs (that half of the conjecture's equality
clause is consistent with the data); the inequalities themselves fail from n = 9 on.

Trees (reading A): no tree on at most 18 vertices violates the conjecture (all 205,001 trees with 4 ≤ n ≤ 18
checked); 5 of the 317,955 trees on 19 vertices and 10 of the 823,065 trees on 20 vertices violate the second
inequality; no tree on at most 20 vertices violates the first. Example on 19 vertices
(`RhCGGGC@C??@?@??_?G?@??G??_?@?`): R_0 = 964 < R_{−1} ≈ 965.32.

### Why it fails: a weighted-resistance formula

**Proposition 1.** Let Ω^{(α)}_{vw} be the ordinary effective resistance between v and w in the resistor network
on G whose edge vw has resistance (k_v k_w)^α. Then, in reading A,

  R_α(G) = ( n / Σ_l k_l^{−2α} ) · Σ_{v<w} (k_v k_w)^{−2α} Ω^{(α)}_{vw}.

So R_1 weights pairs of *low*-degree vertices (weights 1/(k_v k_w)²) in a network whose resistances k_v k_w are
large near hubs, and R_{−1} weights pairs of *high*-degree vertices (weights (k_v k_w)²) in a network with small
resistances 1/(k_v k_w). Rayleigh monotonicity compares Ω^{(1)} ≥ Ω ≥ Ω^{(−1)} pair by pair, but the vertex weights
pull the other way; two far-apart groups of high-degree vertices make R_{−1} large and R_1 small.

*Proof.* Let K = diag(k_v) and let L_w be the weighted Laplacian with conductances w_{vw} = (k_v k_w)^{−α}. Then
L_α = K^{2α} L_w, and S := K^{−α} L_α K^{α} = K^{α} L_w K^{α} is symmetric positive semidefinite with the same
eigenvalues as L_α and kernel spanned by u = K^{−α}1. Hence Σ_{k≥2} 1/ρ_{α,k} = tr S⁺ (S⁺ the pseudoinverse of the
symmetric S). Put P = I − uuᵀ/(uᵀu). Then S⁺ = P K^{−α} L_w⁺ K^{−α} P: the right-hand side is symmetric, kills u,
maps into u^⊥, and for x ⊥ u, S K^{−α} L_w⁺ K^{−α} x = K^{α} L_w L_w⁺ K^{−α} x = K^α (I − J/n) K^{−α} x = x
because 1ᵀK^{−α}x = uᵀx = 0 (and S P = S). Therefore
tr S⁺ = Σ_v k_v^{−2α} (L_w⁺)_{vv} − (Σ_{v,w} k_v^{−2α} k_w^{−2α} (L_w⁺)_{vw}) / Σ_l k_l^{−2α}.
With a_v = k_v^{−2α}/Σ_l k_l^{−2α} (Σ a_v = 1) this is
(Σ_l k_l^{−2α}) · ½ Σ_{v,w} a_v a_w ((L_w⁺)_{vv} + (L_w⁺)_{ww} − 2(L_w⁺)_{vw}) = (Σ_l k_l^{−2α}) Σ_{v<w} a_v a_w Ω^{(α)}_{vw}.
Multiply by n. ∎
(The same identity is stated in Newton's second preprint, see below, as a consequence of "standard network
Green-function theory"; it was derived here independently and is machine-checked on all connected graphs with
n ≤ 7, relative error below 3·10⁻¹⁵.)

### An infinite family with unbounded failure

Let B(a,2) be two disjoint cliques K_a (a ≥ 4) on vertex sets X, Y, with x₀ ∈ X and y₀ ∈ Y joined by a path
x₀ – p – q – y₀. Then n = 2a + 2; degrees: a at x₀, y₀; a − 1 at the other clique vertices; 2 at p, q.

**Proposition 2 (reading A).** For every a ≥ 4, R_1(B(a,2)) < R_0(B(a,2)) < R_{−1}(B(a,2)). Moreover
R_{−1}/R_0 ≥ a²/59 for a ≥ 8 and R_1/R_0 ≤ 8.8(a+1)/a² for a ≥ 11.

*Proof.* For 4 ≤ a ≤ 10 by exact computation (table below; `verify.py`). In general, use Proposition 1 and three
standard facts about effective resistance: it is at most the resistance of any path between the two vertices
(Rayleigh monotonicity), it is at least the resistance of any bridge separating them, and it satisfies the triangle
inequality.

*R_0.* Every pair has distance at most 5, so R_0 ≤ 5·C(2a+2, 2) = 5(a+1)(2a+1). For x ∈ X, y ∈ Y the three bridges
x₀p, pq, qy₀ are in series, so Ω_{xy} ≥ 3 and R_0 ≥ 3a².

*R_{−1}.* Here Σ_l k_l² = 2(a−1)³ + 2a² + 8. For x ∈ X, y ∈ Y: (k_x k_y)² ≥ (a−1)⁴, and Ω^{(−1)}_{xy} is at least the
resistance 1/(k_p k_q) = 1/4 of the bridge pq. With a² such pairs,
R_{−1} ≥ (2a+2) a² (a−1)⁴ / ( 4 (2(a−1)³ + 2a² + 8) ).
For a ≥ 8 we have 2a² + 8 ≤ 0.397 (a−1)³ and 2a + 1 ≤ (17/7)(a−1), so
R_{−1}/R_0 ≥ a²(a−1)⁴ / (10 (2a+1)(2(a−1)³ + 2a² + 8)) ≥ a²/58.3 > 1.

*R_1.* Here Σ_l k_l^{−2} ≥ 1/4 + 1/4 = 1/2 (from p and q), so n/Σ_l k_l^{−2} ≤ 2n. Inside a clique all edge
resistances are at most a(a−1), so by Rayleigh the resistance between two vertices of the same clique is at most
that in K_a with all resistances a(a−1), namely 2(a−1). The bridges have resistances 2a, 4, 2a. Hence:
same clique: a(a−1) pairs, each term ≤ 2(a−1)/(a−1)⁴; opposite cliques: a² pairs, each ≤ 8a/(a−1)⁴; a clique vertex
and p or q: 4a pairs, each ≤ (4a+2)/(4(a−1)²); the pair p, q: 4/16. So
R_1 ≤ 2n·β(a), β(a) = 2a/(a−1)² + 8a³/(a−1)⁴ + a(4a+2)/(a−1)² + 1/4.
Each term of β is decreasing in a (derivatives −2(a+1)/(a−1)³, −8a²(a+3)/(a−1)⁵, −(10a+2)/(a−1)³), so
β(a) ≤ β(11) < 6.6 for a ≥ 11 and R_1 ≤ 26.4(a+1) < 3a² ≤ R_0 for a ≥ 11. ∎

| a | n | R_1 | R_0 | R_{−1} |
|---|---|---|---|---|
| 4 | 10 | 32473/372 ≈ 87.29 | 97 | 83705/611 ≈ 137.00 |
| 5 | 12 | 15289/150 ≈ 101.93 | 682/5 = 136.4 | 601527/2170 ≈ 277.20 |
| 6 | 14 | 227237/1935 ≈ 117.44 | 545/3 ≈ 181.67 | 3503409/6820 ≈ 513.70 |
| 7 | 16 | 5040046/37779 ≈ 133.41 | 1630/7 ≈ 232.86 | 10226414/11567 ≈ 884.10 |
| 8 | 18 | 1022475/6832 ≈ 149.66 | 290 | 29819205/20824 ≈ 1431.96 |
| 64 | 130 | ≈ 0.0840·R_0 | | ≈ 336.0·R_0 |

(Last row in floating point, from `families.py`.) In reading B the same graphs give almost the same numbers
(for a = 4: R_1^{MP} ≈ 84.85, R_{−1}^{MP} ≈ 136.60), so both inequalities fail there as well.

## How it was checked

* Each of the ten 9-vertex counterexamples: built from the definition of L_α; R_α computed (i) exactly from the
  characteristic polynomial of the rational matrix L_α (R_α = −n a_2/a_1), (ii) exactly as n·tr((L_α + J/n)^{−1}) − n
  by rational Gaussian elimination, with LXL = L checked, (iii) in floating point from the eigenvalues of L_α.
  Reading B: exact Moore–Penrose inverse (L_αᵀL_α + J/n)^{−1}L_αᵀ with the four Penrose conditions checked exactly.
* Exhaustive scans of McKay's catalogue of all graphs on up to 10 vertices, by two independent programs
  (`exhaust.py`: eigenvalues of the symmetric matrix similar to L_α, and numpy `pinv` for reading B;
  `exhaust2.py`: inverse of L_α + J/n, no eigenvalues). Both give the same counts for every n; the graph counts
  match OEIS A001349 (connected graphs) and A000088. Decision tolerance 10⁻⁷ relative; smallest margin 1.2·10⁻⁴.
* All 130 violators on 9 and 10 vertices were then recomputed in exact rational arithmetic (`exact_all.py`).
* Cross-check against independently published exact values: K_{3,2}, K_2 ∨ 3K_1 and K_4 plus a leaf
  (Newton's two preprints) — identical fractions in both readings.
* Proposition 1 on all 994 connected graphs with 3 ≤ n ≤ 7; the inequalities used in Proposition 2 for a = 4,…,60.
* Trees: all trees on 4–20 vertices from `networkx.nonisomorphic_trees` (counts match OEIS A000055).

## What is not done, and known limits

* Which numerical recipe the authors actually used is inferred (reading A reproduces their reported n ≤ 8 check;
  reading B does not), not confirmed. The paper's Section 5.2 counts for the "efficiency" E_α on 8 vertices
  (10,640; 91; 461) could **not** be reproduced under either reading (`check_paper_stats.py` gives 11,097; 0; 3 for A
  and 11,098; 236; 2 for B; ten further variants in `check_paper_stats2.py` do not match either). Those counts
  concern a different quantity and do not affect the counterexamples, which fail under both readings.
* A third possible reading — genuine effective resistances of the symmetric networks with conductances
  (k_v k_w)^{∓1} — would make the inequalities true by Rayleigh monotonicity but strict for every connected graph
  on at least 3 vertices, contradicting the paper's Remark 4.12 (equality for regular graphs); it is not what the
  paper defines.
* No classification of the counterexamples is attempted, and no positive result (for which graph classes the
  ordering does hold) beyond what Newton's preprint proves.
* Minimality "9 vertices" is a floating-point exhaustive statement with a large safety margin, not an exact-arithmetic
  one (the 10 + 120 violators themselves are exact).
* For orders 11 and above only families were examined.
* The earlier GitHub disproof was found only at the end, by a GitHub search; its Lean certificate was read but not
  compiled here.

## Prior and related work

* OpenAlex lists 5 works citing the paper (titles and abstracts read; W4407122035, W4206858896, W4367601894,
  W4381729960, W4387402477): a book on differential equations on graphs, degree-biased advection–diffusion,
  explosive synchronization, explicit formulas for ladder graphs, reproducing-kernel Hilbert spaces. None discusses
  Conjecture 4.13.
* **T. Newton, *Moore–Penrose and Spectral Hubs-Biased Kirchhoff Indices Diverge: A Five-Vertex Witness and an
  Infinite Pendant-Clique Family*, Zenodo preprint, 18 Nov 2026, DOI 10.5281/zenodo.24341548** (TeX source read).
  Separates the two readings, shows that K_4 with a pendant vertex and an infinite pendant-clique family reverse
  the first inequality in the Moore–Penrose reading, and states explicitly: "These results do not refute the
  reciprocal-eigenvalue ordering." So the failure of reading B was already public; the failure of reading A is not
  in that preprint. (The preprint is not peer-reviewed and declares AI assistance.)
* **T. Newton, *Exact Spectral Hubs-Biased Kirchhoff Inequalities for Three Infinite Network Classes*, Zenodo
  preprint, 18 Nov 2026, DOI 10.5281/zenodo.24342428** (TeX source read). Proves the spectral ordering for connected
  biregular bipartite graphs, complete split graphs and complete tripartite graphs, states the weighted-resistance
  identity of Proposition 1, and says "The general conjecture for arbitrary connected graphs remains open."
  Consistent with the present result: none of the 130 small counterexamples lies in those classes.
* **GitHub, GuillaumeBAUD-coder/open-math-agents, pull request #7171, "Disprove the hubs-biased Kirchhoff index
  ordering (arxiv-2101.07103)"**, https://github.com/GuillaumeBAUD-coder/open-math-agents/pull/7171 — created
  2026-11-27T14:10:38Z by user rleshner (the PR text names the agent "codex", model "gpt-6.2-astra"); state *open*,
  not merged, when read (updated 15:51:33Z). PR body and the Lean file `proofs/arxiv-2101.07103.lean` were read.
  Counterexample: two K_4 joined along a path 0–4–5 (nine vertices). Stated values: Moore–Penrose indices
  92065/1352 (attracting), 61 (ordinary), 300719/4990 (repelling), so both inequalities fail in the Moore–Penrose
  form; "a separate certificate for the attracting Laplacian checks the group-inverse identities and gives the
  index 35507/520, again larger than 61", i.e. the second inequality also fails in the spectral form. The PR says
  the repository's local checker accepted the Lean disproof. The companion statement PR #7169
  (https://github.com/GuillaumeBAUD-coder/open-math-agents/pull/7169, merged 2026-11-27T15:51:28Z) formalises the
  conjecture with Moore–Penrose inverses characterised by the four Penrose equations.
  **This is an earlier disproof of the conjecture.** I did not run the Lean file; I recomputed its three fractions
  exactly and they agree with mine.
* Searches: two web searches (hubs-biased / hubs-repelling Kirchhoff conjecture, counterexample, proof); arXiv
  full-text queries `"hubs-biased"`, `"hubs-repelling" OR "hubs-attracting"` (only the source paper is relevant);
  Zenodo and OpenAlex searches for "hubs-biased" (the two Newton preprints, the source paper, one unrelated paper);
  GitHub API, issues and repositories, unauthenticated: `2101.07103`, `hubs-biased Kirchhoff`,
  `Estrada Mugnolo conjecture`, `hubs-repelling Kirchhoff index conjecture` — the issues/PR search returns exactly
  the two pull requests above for each of the four queries (the first one after a retry, the first attempt having
  hit the rate limit); the repository search returns 0 for all four.
* Conclusion: the conjecture was already refuted (Moore–Penrose form: Newton, 18 Nov 2026, first inequality, five
  vertices; both forms: GitHub PR #7171, 27 Nov 2026, nine vertices, second inequality in the spectral form). I
  found no earlier source for the failure of the first inequality in the spectral form, for the minimal order 9 of
  the spectral form, for the census, or for the unbounded family.

## How to reproduce

```
VENV="$PWD/results/.venv"
cd results/math2/312298426406
"$VENV/bin/python" verify.py                 # about 25 s; needs the graph catalogue (G6DIR, see g6util.py)
"$VENV/bin/python" verify.py --no-catalogue  # about 15 s; counterexamples only, no catalogue needed
"$VENV/bin/python" exhaust.py 9              # method 1, one order (n = 10: run "exhaust.py 10 0 2" and "exhaust.py 10 1 2", 3 min each)
"$VENV/bin/python" exhaust2.py 9             # method 2 (n = 10: "exhaust2.py 10 0 2" and "exhaust2.py 10 1 2", 2 min each)
"$VENV/bin/python" exact_all.py              # exact recomputation of all 130 violators -> counterexamples_n9_n10.csv
"$VENV/bin/python" trees.py 4 20             # all trees up to 20 vertices (about 2.5 min)
"$VENV/bin/python" families.py               # barbell families
```

Files: `counterexamples_n9_n10.csv` (130 graphs, exact values), `scan_summary.json` (counts per n, both methods),
`trees_summary.json`, `exact_summary.json`, `paper_stats_n8.json`, `m2_n*.json` (violator lists from method 2).

## Draft note to the authors

(Draft only; not sent.)

Dear Professors Estrada and Mugnolo — Conjecture 4.13 of your paper on hubs-biased resistance distances appears
to be false; counterexamples were posted by others in November 2026 (T. Newton, Zenodo 10.5281/zenodo.24341548;
GitHub open-math-agents pull request 7171). An AI agent (Claude), working unsupervised, found the same
independently and adds: with R_α = n Σ 1/ρ_{α,k} (your Lemma 4.6; this reproduces your check for 5 ≤ n ≤ 8) there
is no counterexample below 9 vertices and exactly 10 on 9 vertices; both inequalities fail, e.g. graph6 `HCQbQqc`
has R_1 = 38691/1066 < R_0 = 363/10 < R_{−1} = 1413/38; for two K_a joined by a short path both ratios are
unbounded. Lemma 4.2 (Moore–Penrose) and Lemma 4.6 define different numbers for non-regular graphs. Not reviewed
by a specialist; exact values and code are available.

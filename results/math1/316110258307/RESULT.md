# 316110258307 — number of automorphisms of complete n-ary trees

## Problem

**Sentence in the map (verbatim):** "We also conjecture the general formula to determine the number of automorphism of complete n-ary trees, for any n ≥ 5."

**Paper:** D. Rahmadani, I M. Sulandra, Damiatun, *Automorphism of complete 2,3,4-ary trees*, J. Phys.: Conf. Ser. 1872 (2021) 012011, doi:10.1088/1742-6596/1872/1/012011 (open access; the PDF was read in full).

**Exact statement, from the paper.**
* Automorphism: "an automorphism of G is a permutation φ of V(G), which has the property that uv ∈ E(G) if and only if φ(u)φ(v) ∈ E(G)" — i.e. automorphisms of the underlying simple graph; the root is not declared fixed.
* Definition 2.1: "For n ≥ 2 and h ≥ 1, a graph T_{n,h} is a complete n-ary tree of height h having (n^h − 1)/(n − 1) internal vertices and n^h leaves." (A complete n-ary tree is a rooted tree in which every internal vertex has exactly n children.)
* Theorems 2.2–2.4 give |A(T_{2,h})| = 2^(2^h − 1), |A(T_{3,h})| = (3!)^((3^h − 1)/2), |A(T_{4,h})| = (4!)^((4^h − 1)/3).
* **Conjecture 2.5:** "The number of automorphism of any complete n-ary tree of height h is (n!)^((n^h − 1)/(n − 1)), for any n ≥ 2 and h ≥ 1."

## Status

`already solved elsewhere`

The formula is correct for every n ≥ 2 and h ≥ 1, and it is a classical fact: the automorphism group of the complete (regular) rooted n-ary tree of depth h is the h-fold iterated wreath product of S_n, whose order is (n!)^(1 + n + … + n^(h−1)). References are given below. A complete, self-contained proof and machine checks are included here.

## Result

**Theorem.** For all integers n ≥ 2 and h ≥ 1, the graph T_{n,h} has exactly (n!)^((n^h − 1)/(n − 1)) automorphisms. The exponent is the number of internal vertices: each internal vertex contributes a factor n!. As a group, Aut(T_{n,h}) ≅ Aut(T_{n,h−1}) ≀ S_n = S_n ≀ S_n ≀ … ≀ S_n (h factors).

### Proof

**Step 0 (which tree is T_{n,h}).** Claim: in a rooted tree of height h in which every internal vertex has exactly n ≥ 2 children, the number of leaves is at most n^h, with equality iff every leaf has depth h. Induction on h. For h = 0 the tree is one vertex. For h ≥ 1 the root has n children whose subtrees T_1..T_n have heights h_i ≤ h − 1 and satisfy the same hypothesis, so the number of leaves is Σ L(T_i) ≤ Σ n^(h_i) ≤ n·n^(h−1); equality forces h_i = h − 1 and L(T_i) = n^(h−1) for all i, i.e. (induction) all leaves of T_i at depth h − 1 in T_i. ∎
Hence the tree of Definition 2.1 (n^h leaves) is, up to isomorphism, the unique rooted tree in which every vertex of depth < h has exactly n children and every vertex of depth h is a leaf. It has n^i vertices at depth i and (n^h − 1)/(n − 1) internal vertices, as in the definition. Recursively, T_{n,h} is a root r joined to the roots c_1..c_n of n disjoint copies of T_{n,h−1} (T_{n,0} being a single vertex).

**Step 1 (every graph automorphism fixes the root).** Let h ≥ 1. The root has degree n; every other internal vertex has degree n + 1 (its n children and its parent); every leaf has degree 1. Since n ≥ 2, the root is the only vertex of degree n. Automorphisms preserve degrees, so they fix r.

**Step 2 (they preserve the rooted structure).** An automorphism φ fixing r preserves the distance to r, i.e. the depth. The children of a vertex v of depth i are exactly its neighbours of depth i + 1, so φ maps the children of v bijectively onto the children of φ(v), and maps the subtree T_v (v with all its descendants) isomorphically, root to root, onto T_{φ(v)}.

**Step 3 (the count).** Let a_h be the number of automorphisms of T_{n,h} fixing the root (a_0 = 1). Let h ≥ 1 and let T_i be the subtree at the child c_i of r. By Step 2 every root-fixing automorphism φ determines a permutation π ∈ S_n (φ(c_i) = c_{π(i)}) and root-preserving isomorphisms ψ_i = φ|T_i : T_i → T_{π(i)}. Conversely, for any π ∈ S_n and any root-preserving isomorphisms ψ_i : T_i → T_{π(i)}, the map that fixes r and equals ψ_i on T_i is a bijection of the vertex set (the T_{π(i)} partition V ∖ {r}) and preserves adjacency (every edge is r c_i or lies inside one T_i). The two constructions are mutually inverse. All T_i are isomorphic to T_{n,h−1} as rooted trees, so for each i there are exactly a_{h−1} root-preserving isomorphisms T_i → T_{π(i)} (compose one fixed isomorphism with the a_{h−1} root-fixing automorphisms). Therefore

    a_h = n! · (a_{h−1})^n,   a_0 = 1,

so a_h = (n!)^(e_h) with e_0 = 0 and e_h = 1 + n·e_{h−1}, i.e. e_h = 1 + n + … + n^(h−1) = (n^h − 1)/(n − 1). By Step 1, for h ≥ 1 every automorphism of the graph T_{n,h} fixes the root, so |Aut(T_{n,h})| = a_h. ∎

The bijection in Step 3 is the definition of the wreath product: Aut(T_{n,h}) ≅ Aut(T_{n,h−1}) ≀ S_n.

### Remarks

1. Nothing in the proof distinguishes n ≤ 4 from n ≥ 5. The induction step the paper uses for n = 2, 3, 4, namely |A(T_{n,k+1})| = |A(T_{n,k})|·(n!)^(n^k) ("from the table"), is also true for every n: restricting an automorphism of T_{n,k+1} to the first k levels is a surjection onto Aut(T_{n,k}) whose kernel permutes the n children of each of the n^k vertices of depth k independently. It gives the same exponent.
2. The hypothesis n ≥ 2 is needed: "T_{1,h}" is a path with h + 1 vertices and has 2 automorphisms, not 1.
3. Definition 2.1 (n^h leaves) is needed: read literally, "any complete n-ary tree of height h" in Conjecture 2.5 would include, e.g., the binary tree with root r, children a, b, where only a has two children; it has height 2, every internal vertex has 2 children, and it has 2 automorphisms, not 2³.
4. Misprints in the paper that do not affect its results: Theorem 2.3 prints 3^((3^h−1)/2) for (3!)^((3^h−1)/2); Table 3 prints 14 leaves for h = 2 (it is 16).

## How it was checked

`verify.py` (14 s) exits 0 only if all of the following hold:

1. T_{n,h} as built has n^h leaves and (n^h − 1)/(n − 1) internal vertices; the root is the unique vertex of degree n and the unique centre (n ≤ 8, up to 5000 vertices);
2. **exhaustive enumeration** of all adjacency-preserving bijections (networkx VF2) gives exactly the formula for (n,h) = (2,1), (2,2), (2,3), (2,4), (3,1), (3,2), (4,1), (5,1), (6,1), (7,1) (up to 32,768 automorphisms), and every enumerated automorphism fixes the root and preserves depth;
3. a **search-only orbit–stabiliser count** (product of orbit sizes along a stabiliser chain, each orbit found by VF2 isomorphism searches with fixed points; no tree theory) gives (5!)^6 = 2,985,984,000,000 for T_{5,2}, (6!)^7 for T_{6,2}, (3!)^13 for T_{3,3}, (4!)^5 for T_{4,2}; this routine is first validated against enumeration on all 47 trees with ≤ 8 vertices and on three non-trees;
4. an exact automorphism counter for arbitrary trees (centre + isomorphism classes of rooted subtrees), validated against enumeration on all 94 trees with 2..9 vertices, equals the formula in all 48 cases with 2 ≤ n ≤ 10, 1 ≤ h ≤ 6 and at most 60,000 vertices (`tree_table.csv` has 51 cases up to 200,000 vertices, e.g. n = 10, h = 5: a 72,886-digit number);
5. the recursion of Step 3 and the exponent identity for n < 30, h < 12;
6. Remarks 2 and 3.

## What is not done, and known limits

* Enumeration is possible only for small cases; for n ≥ 5 and h ≥ 2 the checks are the orbit–stabiliser search (n = 5, 6; h = 2) and the general exact tree counter. The theorem itself rests on the proof above.
* I did not trace the first appearance of the result in the literature; the references below are the ones opened in this session.
* Not reviewed by a specialist.

## Prior and related work

Searches run: OpenAlex `cites:W3161102583` (0 citing works); web searches "number of automorphisms of complete n-ary tree height h (n!) iterated wreath product symmetric group order rooted regular tree" and "automorphism complete n-ary tree / perfect k-ary tree order of automorphism group formula (k!) Rahmadani Sulandra conjecture"; arXiv title searches `ti:automorphism AND ti:"ary tree"` (1 unrelated hit), `ti:"iterated wreath products"` (17 hits); Zenodo title search (0 hits); GitHub issue/PR searches `"complete n-ary tree" automorphisms conjecture` and `Rahmadani Sulandra automorphism "ary trees"`, repository search `automorphism complete n-ary tree conjecture` (0 hits each). No paper citing or discussing Conjecture 2.5 was found; the statement itself is standard:

* F. Bencs, L. M. Tóth, *Invariant random subgroups of groups acting on rooted trees*, arXiv:1801.05801 (PDF opened), Section 2.1: the n-times iterated permutational wreath product S_d^{wr(n)} of S_d "is isomorphic to the automorphism group of the d-ary rooted tree of depth n".
* F. Scarabotti, *Representation theory of the group of automorphisms of a finite rooted tree*, arXiv:2405.15391v4 (PDF opened), eq. (2.2): for a spherically homogeneous rooted tree of branching type (r_1, …, r_h), Aut(T) ≅ S_{r_h} ≀ S_{r_{h−1}} ≀ ⋯ ≀ S_{r_1}.
* R. C. Orellana, M. E. Orrison, D. N. Rockmore, *Rooted trees and iterated wreath products of cyclic groups*, Adv. Appl. Math. 33 (2004) 531–547, doi:10.1016/j.aam.2003.12.001 (author PDF opened at https://math.hmc.edu/wp-content/uploads/sites/11/2019/06/Rooted-Trees.pdf), §1.1: the order of G wr H (H ≤ S_n) is |G|^n|H|, and the n-fold iterated wreath product of Z/2Z "is isomorphic to the automorphism group of the complete binary tree of height n".
* Wikipedia, "Wreath product" (https://en.wikipedia.org/wiki/Wreath_product, opened): S_2 ≀ S_2 ≀ ⋯ ≀ S_2 is the automorphism group of a complete binary tree; |A ≀_Ω H| = |A|^|Ω| |H|.

With |G wr H| = |G|^n |H| the order of the h-fold iterated wreath product of S_n is (n!)^(1+n+…+n^(h−1)), which is the conjectured formula. These references concern rooted automorphisms; Step 1 above (the root is fixed by every graph automorphism when n ≥ 2) is the only extra observation needed for the paper's unrooted definition.

What this work adds: a full elementary proof for the paper's exact (unrooted) definition, the two caveats (n = 1; Definition 2.1), and machine checks.

## How to reproduce

```
VENV="$PWD/results/.venv"
cd results/math1/316110258307
"$VENV/bin/python" verify.py            # all checks, ~14 s
"$VENV/bin/python" tree.py              # counted |Aut| vs formula for n <= 10, h <= 6 (51 cases, ~8 s); prints one line per case
```
(`tree.py some.json` additionally writes the full integers, about 0.6 MB; `tree_table.csv` is the compact version of that file.)
Needs Python 3.9+ and networkx.

## Draft note to the authors

(Draft only; not sent. Produced by an AI agent; not reviewed by a specialist.)

Dear Dr Rahmadani, Dr Sulandra and Damiatun — an AI system examined Conjecture 2.5 of your paper (J. Phys.: Conf. Ser. 1872, 012011): |Aut(T_{n,h})| = (n!)^((n^h−1)/(n−1)). It is true for all n ≥ 2, h ≥ 1, and is a classical fact: the automorphism group of the complete rooted n-ary tree of depth h is the h-fold iterated wreath product of S_n (e.g. arXiv:1801.05801, §2.1; arXiv:2405.15391, eq. (2.2)). A short direct proof: the root is the only vertex of degree n, so it is fixed; an automorphism is then a permutation of the n subtrees at the root together with an isomorphism of each, giving a_h = n!·a_{h−1}^n. Your induction step for n = 2, 3, 4 works unchanged for every n. Small cases were confirmed by exhaustive enumeration. This has not been checked by a human expert.

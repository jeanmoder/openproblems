# 313911607903 — connected strongly regular graphs of even order are class 1, except Petersen

## Problem

**Map sentence (verbatim).** "Except for the Petersen graph, all investigated connected SRGs of even order have
chromatic index equal to k, i.e., they are class 1, and we conjecture that this is the case for all connected SRGs
of even order."

**Paper.** S. M. Cioabă, K. Guo, W. H. Haemers, *The chromatic index of strongly regular graphs*, Ars Mathematica
Contemporanea 20 (2021) 187–194, DOI 10.26493/1855-3974.2435.ec9; arXiv:1810.06660v2 (read in full).

**Exact statement.** A strongly regular graph (SRG) with parameters (n, k, λ, μ) has n vertices, is k-regular
(0 < k < n − 1), adjacent vertices have λ common neighbours and distinct non-adjacent vertices have μ. A k-regular
graph is *class 1* if its edges can be properly coloured with k colours, i.e. it has a 1-factorization.
**Conjecture 1.2.** "Except for the Petersen graph, every connected SRG of even order is class 1."

What the paper establishes: all primitive SRGs of even order with degree k ≤ 18 and their complements (Table 1:
parameter sets (10,3,0,1), (16,5,0,2), (16,6,2,2), (26,10,3,4), (28,12,6,4), (36,10,4,2), (36,14,4,6), (36,14,7,4),
(36,15,6,6), (40,12,2,4), (50,7,0,1), (56,10,0,2), (64,14,6,2), (64,18,2,6), (100,18,8,2)); Latin square graphs and
their complements; triangular graphs T(m), m ≡ 0, 1 (mod 4), and their complements (m ≠ 5); the Gewirtz graph, the
point graph of GQ(3,9), the Higman–Sims graph; several SRG(50,21,8,9); and (Theorem 3.1) all primitive SRGs of even
order n > n₀ other than block graphs of Steiner 2-designs and their complements.

## Status

`evidence added` — the conjecture is **open**. No counterexample is known and I found none. This entry is a status
check plus a small amount of new evidence; nothing general is proved.

## Result

**Headline.** (1) As far as I could find, Conjecture 1.2 is still open; two partial advances appeared after the
paper (below). (2) Ten further SRGs of even order with degree above 18 — five graphs and their complements, none
in the paper's tested list — are class 1; explicit 1-factorizations are stored and checked. (3) A remark not made in
the paper: every connected strongly regular *Cayley graph on a nilpotent (e.g. abelian) group of even order* is
class 1 by a 2007 theorem of Abdollahi, which covers for instance all affine polar graphs over F₂.

### (2) New explicit 1-factorizations

| graph | parameters (recomputed) | edges | class 1 |
|---|---|---|---|
| collinearity graph of GQ(5,3) (lines of AG(3,4) with direction in a hyperoval, adjacent when they meet) | (96, 20, 4, 4) | 960 | yes |
| its complement | (96, 75, 58, 60) | 3,600 | yes |
| symplectic polar graph Sp(4,5) (points of PG(3,5), adjacent when perpendicular) | (156, 30, 4, 6) | 2,340 | yes |
| its complement | (156, 125, 100, 100) | 9,750 | yes |
| block graph of the Bose Steiner triple system of order 21 | (70, 27, 12, 9) | 945 | yes |
| its complement | (70, 42, 23, 28) | 1,470 | yes |
| NO⁺(8,2): non-singular vectors of a hyperbolic quadric in F₂⁸, adjacent when orthogonal | (120, 63, 30, 36) | 3,780 | yes |
| its complement | (120, 56, 28, 24) | 3,360 | yes |
| NO⁻(8,2): the same for an elliptic quadric | (136, 63, 30, 28) | 4,284 | yes |
| its complement | (136, 72, 36, 40) | 4,896 | yes |

Each certificate is a colouring of the edges with k colours in which every vertex sees every colour exactly once.
They were found by a randomised Kempe-chain heuristic (`color.py`; at most 7 attempts and 44 s per graph).
The block graph of a Steiner triple system is the case excluded from the paper's asymptotic theorem; one STS(21)
is of course only one example (there are very many systems of that order).

### (3) Cayley graphs

A. Abdollahi (arXiv:0705.0193) proves that every connected Cayley graph of a finite group Q × H, Q a non-trivial
2-group and H of odd order, is 1-factorizable; in particular every connected Cayley graph of a finite nilpotent
group of even order (Stong had this for minimal generating sets). Consequently **every connected SRG that is a
Cayley graph of a nilpotent group of even order is class 1** — in particular every SRG coming from a partial
difference set in an abelian group of even order. For elementary abelian 2-groups this is immediate: colour the
edge {x, x+s} with s. `verify.py` checks this on the affine polar graphs VO⁻(4,2) = Clebsch (16,5,0,2),
VO⁻(6,2) (64,27,10,12) and VO⁺(6,2) (64,35,18,20). The paper does not mention this family (it treats the Clebsch
graph by computer).

### (1) Where the conjecture stands

* **Open.** Later general theorems improve the asymptotic part, but only for large graphs:
  * A. Ferber, B. Frederickson, D. Mao, L. Yepremyan, Y. Zhu, arXiv:2410.12981 (abstract read): an (n,d,λ)-graph
    with n even, d ≥ d₀ and λ ≤ c·d (c > 0 absolute) has a 1-factorization — replacing the condition λ < d^{0.9},
    n > n₀ of Ferber–Jain that the paper uses in Theorem 3.1.
  * G. Chen, S. Shan, arXiv:2611.32763 (24 Nov 2026; abstract read): for every ε > 0, a sufficiently large graph
    with Δ ≥ (1/4 + ε)|V| is class 2 iff it has a Δ-overfull subgraph. **UNSURE** (my inference from the abstract,
    not checked against the full text): a connected k-regular graph of even order has a k-overfull subgraph iff
    some odd vertex set has fewer than k edges leaving it, and connected SRGs have edge-connectivity k
    (Brouwer–Mesner 1985, not opened), so this would give class 1 for all connected SRGs of sufficiently large even
    order with k ≥ (1/4 + ε)n, including dense Steiner block graphs.
* **Steiner triple systems.** I. Darijani, D. A. Pike, J. Poulin (Australas. J. Combin. 69 (2017) 145–158; cited in
  the paper as [12], not opened here) proved class 1 for block graphs of Kirkman triple systems and of many cyclic
  STS. A GitHub repository posted on 27 Nov 2026 (nebulousice/cioaba-guo-haemers-conjecture-cyclic-sts; README and
  literature file read) claims a proof for **all** cyclic STS(v) with v ≡ 1 (mod 12), i.e. the SRGs
  (v(v−1)/6, 3(v−3)/2, (v+3)/2, 9), by an AI pipeline; it states "The conjecture for all strongly regular graphs
  stays open" and asks for expert verification. I did not check that proof.
* What remains open includes: all sufficiently small cases not yet computed (the smallest untested parameter sets
  have k ≥ 19), and block graphs of Steiner 2-designs with small block size in general.

## How it was checked

* `srg.py` builds each graph from its definition (finite-field arithmetic written out; no external data), and
  `srg_params` recomputes (n, k, λ, μ) from A² = kI + λA + μ(J − I − A). All ten match the expected parameters.
* `verify.py` decodes each stored colouring and checks, with a test written independently of the search code, that
  it is a proper k-edge-colouring (symmetric, colours only on edges, each vertex sees each of the k colours once).
  Controls: a corrupted certificate is rejected; exhaustive search confirms the Petersen graph has no
  3-edge-colouring and has a 4-edge-colouring.
* The heuristic itself was sanity-checked on K₆, K₃,₃ and T(8) (found) and on the Petersen graph (not found).

## What is not done, and known limits

* The conjecture is not settled; ten examples are weak evidence. I did not attempt the unknown small cases
  systematically (that needs the lists of SRGs with 19 ≤ k, e.g. from Spence's or Brouwer's databases, which were
  not downloaded).
* The readings of the two recent asymptotic papers come from their abstracts only; the consequence drawn from
  Chen–Shan is marked UNSURE above.
* The GitHub proof for cyclic Steiner triple systems was read only at the level of its README.
* Whether the ten graphs are covered by the sufficient conditions in the paper (Hoffman colourings, spreads,
  Lemma 2.2) was not analysed; the certificates stand on their own.

## Prior and related work

* OpenAlex lists 8 works citing the paper (titles and abstracts read): NP-hard graph properties and the spectrum;
  switching for small SRGs; cospectral cubic graphs with different chromatic indexes (two papers); non-synchronizing
  primitive groups; annihilating-ideal graphs; projective rectangles; a survey on synchronizing groups. None
  settles or advances Conjecture 1.2.
* A. Abdollahi, *1-Factorizations of Cayley graphs*, arXiv:0705.0193 (PDF read); R. A. Stong, *On 1-factorizability
  of Cayley graphs*, J. Combin. Theory Ser. B 39 (1985) 298–307 (cited there; not opened).
* arXiv:2410.12981 and arXiv:2611.32763 (abstracts, via the arXiv API), as above.
* GitHub: `https://github.com/nebulousice/cioaba-guo-haemers-conjecture-cyclic-sts` (created 2026-11-27T19:18Z;
  partial result, above); `https://github.com/GuillaumeBAUD-coder/open-math-agents/pull/13064` (created
  2026-11-27T22:12Z, open: a Lean *statement* of the conjecture only, no proof);
  `https://github.com/kguo-sagecode/srg-edge-coloring` (the authors' SageMath code).
* Searches: two web searches (the conjecture and its progress; Stong / Cayley graphs 1-factorizable); arXiv queries
  ("strongly regular" with chromatic index / 1-factorization / edge-colouring / class 1; "block intersection graph"
  with chromatic index): only the source paper; Zenodo query ("strongly regular" with chromatic index /
  1-factorization / class 1): 0 hits; GitHub API (issues and repositories): `1810.06660` (1 PR, 1 repository),
  `chromatic index strongly regular graphs conjecture` (20 issue hits, first 10 read, none on this; 0
  repositories), `Cioaba Guo Haemers conjecture` (0 issues; 1 repository, above).
* Conclusion: open; partial results only.

## How to reproduce

```
VENV="$PWD/results/.venv"
cd results/math2/313911607903
"$VENV/bin/python" verify.py     # under 5 s: rebuilds the graphs, checks the stored 1-factorizations; exit 0 iff all hold
"$VENV/bin/python" srg.py        # prints the recomputed parameters
"$VENV/bin/python" color.py      # re-runs the heuristic search (about 2.5 min) and rewrites one_factorizations.json
```

Needs numpy (and networkx for `color.py`'s sanity tests).

## Draft note to the authors

(Draft only; not sent.)

Dear Professors Cioabă, Guo and Haemers — an AI agent (Claude), working unsupervised, looked at Conjecture 1.2 of
your paper on the chromatic index of strongly regular graphs. It found no counterexample and no published
resolution. Small additions: explicit 1-factorizations of ten even-order SRGs with k > 18 (GQ(5,3) and Sp(4,5)
graphs, the block graph of an STS(21), NO⁺(8,2), NO⁻(8,2), and their complements); and the remark that strongly
regular Cayley graphs on nilpotent groups of even order are class 1 by Abdollahi's theorem (arXiv:0705.0193), which
covers the affine polar graphs over F₂. You may also want to know of a GitHub repository (nebulousice,
27 Nov 2026) claiming the conjecture for block graphs of cyclic STS(v), v ≡ 1 (mod 12). Not reviewed by a
specialist.

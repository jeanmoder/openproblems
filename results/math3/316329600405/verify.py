"""verify.py - re-derives the headline claim:
     inv(C3 -> R) = 3 < 4 = inv(C3) + inv(R)
for the 9-vertex tournament R of Alon, Powierski, Savery, Scott, Wilmer
(arXiv:2212.11969, Section 3), so Conjecture 1.4 of arXiv:2105.04137 fails.
Lower bound inv(R) >= 3 is established by two independent exhaustive methods.
It then checks the additions of this work: an 11-vertex counterexample C3 -> R8, and the
ingredients of the statement that no counterexample has fewer than 11 vertices.
Exits non-zero on any failure.  Runtime about 2 minutes."""
import sys, itertools, random, time
from inversion import *

t0 = time.time()
FAIL = []


def check(cond, msg):
    print(("ok   " if cond else "FAIL ") + msg, flush=True)
    if not cond:
        FAIL.append(msg)


# --- the objects, built directly from the published description -----------
R, (A, B, C) = alon_et_al_R()
# independent construction of the same tournament as an explicit arc list
arcs = set()
partof = {1: "A", 3: "A", 4: "B", 6: "B", 7: "C", 9: "C"}
for i in range(1, 10):
    for j in range(i + 1, 10):
        backward = (i in partof and j in partof and partof[i] != partof[j])
        arcs.add((j, i) if backward else (i, j))
R2 = [0] * 9
for (u, v) in arcs:
    R2[u - 1] |= 1 << (v - 1)
check(R == R2 and is_tournament(R), "R built twice from the description in arXiv:2212.11969 (9 vertices, 36 arcs)")
L = C3()
D = dijoin(L, R)
check(is_tournament(D) and len(D) == 12 and all((D[u] >> (3 + v)) & 1 for u in range(3) for v in range(9)),
      "C3 -> R is a 12-vertex tournament with all arcs from C3 to R")

# --- inv(C3) = 1 -------------------------------------------------------------
check(has_directed_cycle(L) and not has_directed_cycle(invert(L, 0b011)), "inv(C3) = 1")

# --- upper bounds by explicit decycling families ---------------------------
T = R
for S in (A | B, A | C, B | C):
    T = invert(T, mask(S))
check(is_acyclic_tournament(T) and not has_directed_cycle(T), "inverting AuB, AuC, BuC makes R acyclic  => inv(R) <= 3")
T = D
for S in (A | B, A | C, B | C):
    T = invert(T, mask({0, 1}) | mask(S, 3))
check(is_acyclic_tournament(T) and not has_directed_cycle(T),
      "inverting AuBu{u,v}, AuCu{u,v}, BuCu{u,v} makes C3 -> R acyclic  => inv(C3 -> R) <= 3")

# --- lower bound inv(R) >= 3: method A, every unordered pair of vertex sets -
# written out again here (not calling the library search) with the generic cycle test
count = 0
found = None
for X1 in range(1 << 9):
    T1 = invert(R, X1)
    for X2 in range(X1, 1 << 9):
        count += 1
        if is_acyclic_tournament(invert(T1, X2)):
            found = (X1, X2)
            break
    if found:
        break
check(found is None and count == 131328, "method A: none of the %d families {X1, X2} decycles R  => inv(R) >= 3" % count)

# --- lower bound inv(R) >= 3: method B, vertex orders + F_2-realisability ---
cnt = [0]
check(exists_decycling_family_orders(R, 2, cnt) is None,
      "method B: no vertex order of R has a backward-arc graph realisable in F_2^2 (%d order prefixes) => inv(R) >= 3" % cnt[0])
check(exists_decycling_family_orders(R, 3) is not None, "method B finds a realisable order for k = 3 (consistency)")

# --- hence inv(C3 -> R) = 3 --------------------------------------------------
# R is an induced subdigraph of C3 -> R, and inversions restrict to induced subdigraphs, so inv(C3 -> R) >= inv(R) = 3.
check(all(D[3 + u] >> 3 == R[u] for u in range(9)), "R is the subtournament of C3 -> R induced on the last 9 vertices")

# --- cross-validation of the two methods on other small tournaments --------
random.seed(12345)
agree = True
hist = {}
for trial in range(60):
    n = random.choice((4, 5, 6))
    bw = [(i, j) for i in range(n) for j in range(i + 1, n) if random.random() < 0.5]
    Tn = tournament_from_backward(n, bw)
    a = inv_number(Tn, 3, "sets")
    b = inv_number(Tn, 3, "orders")
    hist[a] = hist.get(a, 0) + 1
    agree = agree and a == b
check(agree, "methods A and B give the same inversion number on 60 random tournaments of order 4-6: %s" % sorted(hist.items()))
# known small values: inv(TT_n) = 0, inv(C3) = 1, and every 4-vertex tournament has inv <= 1 (Belkhechine et al.: inv(4) = 1)
ok4 = True
for bits in range(1 << 6):
    pairs = [(i, j) for i in range(4) for j in range(i + 1, 4)]
    T4 = tournament_from_backward(4, [pairs[t] for t in range(6) if bits >> t & 1])
    ok4 = ok4 and inv_number(T4, 2, "sets") <= 1
check(ok4, "all 64 labelled tournaments on 4 vertices have inversion number <= 1 (known value inv(4) = 1)")

# =====================================================================================
# An 11-vertex counterexample (found in this work) and minimality of the order 11
# =====================================================================================
# R8: transitive tournament 1 < 2 < ... < 8 with the nine arcs between A = {1,4,7} and B = {2,5,8} reversed.
A8, B8 = {0, 3, 6}, {1, 4, 7}
R8 = tournament_from_backward(8, [(i, j) for i in range(8) for j in range(i + 1, 8)
                                  if (i in A8 and j in B8) or (i in B8 and j in A8)])
T = R8
for S in (A8, B8, A8 | B8):
    T = invert(T, mask(S))
check(is_tournament(R8) and is_acyclic_tournament(T) and not has_directed_cycle(T), "R8: inverting A, B, A u B makes it acyclic  => inv(R8) <= 3")
count = 0
found = None
for X1 in range(1 << 8):
    T1 = invert(R8, X1)
    for X2 in range(X1, 1 << 8):
        count += 1
        if is_acyclic_tournament(invert(T1, X2)):
            found = (X1, X2)
check(found is None and count == 32896, "R8, method A: none of the %d families {X1, X2} decycles it  => inv(R8) >= 3" % count)
cnt = [0]
check(exists_decycling_family_orders(R8, 2, cnt) is None, "R8, method B: no order with F_2^2-realisable backward graph (%d prefixes)  => inv(R8) >= 3" % cnt[0])
D11 = dijoin(C3(), R8)
T = D11
for S in (A8, B8, A8 | B8):
    T = invert(T, mask({0, 1}) | mask(S, 3))
check(len(D11) == 11 and is_tournament(D11) and is_acyclic_tournament(T) and not has_directed_cycle(T),
      "C3 -> R8 (11 vertices): inverting A u {u,v}, B u {u,v}, A u B u {u,v} makes it acyclic  => inv(C3 -> R8) = 3 < 4")

# minimality, part 1 (numpy code of min_order.py, direct): tournaments on <= 6 vertices have inv <= 2; the 7-vertex
# tournaments with inv >= 3 all have inv = 3 and inv(C3 -> R) = 4.
import numpy as np, json, itertools
import min_order as mo
cls = mo.classes_up_to(7)
check([len(cls[n]) for n in range(1, 8)] == [1, 1, 2, 4, 12, 56, 456], "tournaments up to isomorphism on 1..7 vertices: 1, 1, 2, 4, 12, 56, 456")
check(all(mo.has_family(Am, 2) for n in range(1, 7) for Am in cls[n]), "every tournament on <= 6 vertices has inversion number <= 2")
hard7 = [Am for Am in cls[7] if not mo.has_family(Am, 2)]
ok7 = True
for Am in hard7:
    fams = mo.decycling_families(Am, 3)
    if len(fams) == 0 or mo.extends_to_C3_dijoin(Am, fams) is not None:
        ok7 = False
check(len(hard7) == 22 and ok7, "7 vertices: 22 classes have inv >= 3; each has inv = 3 and no decycling 3-family of C3 -> R  (so inv(C3 -> R) = 4)")
# cross-check of the numpy routines with the pure-python reference on these 22 tournaments (inv >= 3)
def to_ref(Am):
    return [sum(1 << v for v in range(Am.shape[0]) if Am[u, v]) for u in range(Am.shape[0])]
check(all(exists_decycling_family_orders(to_ref(Am), 2) is None for Am in hard7), "the same 22 tournaments have inv >= 3 according to the pure-python method B")
# minimality, part 2: the stored exhaustive result for 8 vertices against an independent enumeration
rep = json.load(open("min_order.json"))
direct = sorted(e["code"] for e in rep["exceptions"])
perms8 = np.array(list(itertools.permutations(range(8))), dtype=np.int64)
constr = set()
for pat in itertools.product(range(4), repeat=8):
    seen = []
    for c in pat:
        if c and c not in seen:
            seen.append(c)
    if seen != list(range(1, len(seen) + 1)) or len(seen) < 2:
        continue
    Am = np.zeros((8, 8), dtype=np.int8)
    for i in range(8):
        for j in range(i + 1, 8):
            if pat[i] and pat[j] and pat[i] != pat[j]:
                Am[j, i] = 1
            else:
                Am[i, j] = 1
    if not mo.has_family(Am, 2):
        constr.add(mo.canonical_code(Am, perms8))
check(rep["histogram"] == {"n=7 inv=3": 22, "n=8 inv=3": 2892} and len(direct) == 280 and sorted(constr) == direct,
      "8 vertices: stored direct search (2892 classes with inv = 3, of which 280 have inv(C3 -> R) = 3) agrees with an "
      "independent enumeration of transitive tournaments with a complete bi/tripartite graph reversed (%d classes)" % len(constr))
invalid_witnesses = []
for entry in rep["exceptions"]:
    code = entry["code"]
    family, vectors = entry["witness"]
    if not (len(family) == len(vectors) == 3 and all(0 <= members < 256 for members in family)
            and all(0 <= vector < 8 for vector in vectors)):
        invalid_witnesses.append(code)
        continue
    joined = dijoin(L, to_ref(mo.decode(code, 8)))
    for i, members in enumerate(family):
        # Bit i of each C3 vertex's vector records its membership in inversion i.
        left = sum(((vector >> i) & 1) << vertex for vertex, vector in enumerate(vectors))
        joined = invert(joined, (members << 3) | left)
    if not is_acyclic_tournament(joined):
        invalid_witnesses.append(code)
check(not invalid_witnesses, "saved witnesses decycle their 11-vertex dijoins (invalid codes: %s)" % invalid_witnesses)
R8np = np.zeros((8, 8), dtype=np.int8)
for u in range(8):
    for v in range(8):
        if R8[u] >> v & 1:
            R8np[u, v] = 1
check(mo.canonical_code(R8np, perms8) in constr, "R8 is one of these 280 tournaments")

# minimality, part 3: the conjecture holds for all pairs of tournaments with at most 10 vertices in total
# (cases s = inv(L) + inv(R) = 2 and 3 are recomputed here; the nine 10-vertex pairs with s = 4 are read from small_pairs.json)
C3np = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]], dtype=np.int8)
def dj(Am, Bm):
    a, b = Am.shape[0], Bm.shape[0]
    Dm = np.zeros((a + b, a + b), dtype=np.int8)
    Dm[:a, :a] = Am; Dm[a:, a:] = Bm; Dm[:a, a:] = 1
    return Dm
invs = {n: [next(k for k in range(0, 4) if mo.has_family(Am, k)) for Am in cls[n]] for n in range(3, 8)}
hist = {n: [invs[n].count(k) for k in range(4)] for n in invs}
check(hist == {3: [1, 1, 0, 0], 4: [1, 3, 0, 0], 5: [1, 8, 3, 0], 6: [1, 22, 33, 0], 7: [1, 57, 376, 22]},
      "classes by inversion number 0,1,2,3 on 3..7 vertices: %s" % hist)
check(not mo.has_family(dj(C3np, C3np), 1), "s = 2: inv(C3 -> C3) >= 2")
direct = inherited = 0
ok3 = True
for n in (5, 6, 7):
    for Am, k in zip(cls[n], invs[n]):
        if k != 2:
            continue
        sub2 = n > 5 and any(not mo.has_family(Am[np.ix_([u for u in range(n) if u != v], [u for u in range(n) if u != v])], 1) for v in range(n))
        if sub2:
            inherited += 1
        else:
            direct += 1
            ok3 = ok3 and not mo.has_family(dj(C3np, Am), 2)
check(ok3 and direct == 5 and inherited == 407, "s = 3: inv(C3 -> R) >= 3 for every R with inv(R) = 2 on <= 7 vertices (%d direct tests, %d by monotonicity)" % (direct, inherited))
sp = json.load(open("small_pairs.json"))
check(sp["verified"] and len(sp["pairs_5_5"]) == 9 and all(p["no_3_family"] for p in sp["pairs_5_5"]),
      "s = 4 (2+2): stored result - none of the 9 ordered pairs of 5-vertex tournaments with inv = 2 has a 10-vertex dijoin decycled by 3 sets")
five = [Am for Am, k in zip(cls[5], invs[5]) if k == 2]
check(len(mo.decycling_families(dj(five[0], five[1]), 3, limit=1)) == 0, "s = 4 (2+2): one of the nine pairs recomputed here (10 vertices, no 3 sets)")
c8 = json.load(open("count8.json"))
check(c8 == {"labelled_extensions": 58368, "classes_on_8_vertices": 6880}, "stored count: the 58368 labelled extensions examined fall into 6880 isomorphism classes of 8-vertex tournaments")

print("seconds: %.1f" % (time.time() - t0))
if FAIL:
    print("VERIFICATION FAILED:", FAIL)
    sys.exit(1)
print("VERIFIED: the published 12-vertex counterexample, the 11-vertex counterexample C3 -> R8, and the minimality checks.")

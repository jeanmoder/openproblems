"""Reproduce the counterexample of Alon-Powierski-Savery-Scott-Wilmer to the
dijoin conjecture inv(L -> R) = inv(L) + inv(R), by exhaustive computation."""
import json, time
from inversion import *

t0 = time.time()
R, (A, B, C) = alon_et_al_R()
L = C3()
D = dijoin(L, R)                      # vertices 0,1,2 = C3 ; 3..11 = R
assert is_tournament(R) and is_tournament(L) and is_tournament(D)

res = {}
# inv(C3) = 1
assert not is_acyclic_tournament(L)
assert is_acyclic_tournament(invert(L, 0b011))
res["inv_L"] = 1

# upper bound inv(R) <= 3 : the family A u B, A u C, B u C
fam_R = [mask(A | B), mask(A | C), mask(B | C)]
T = R
for X in fam_R:
    T = invert(T, X)
assert is_acyclic_tournament(T) and not has_directed_cycle(T)

# lower bound inv(R) >= 3, method A: all unordered pairs of subsets
wA = exists_decycling_family_sets(R, 2)
nfam = (2 ** 9) * (2 ** 9 + 1) // 2
print("method A (sets first): families of size 2 tested:", nfam, "-> witness:", wA)
assert wA is None
# lower bound inv(R) >= 3, method B: all vertex orders, pruned
cnt = [0]
wB = exists_decycling_family_orders(R, 2, cnt)
print("method B (orders first): order prefixes examined:", cnt[0], "-> witness:", wB)
assert wB is None
# sanity: both methods agree that 3 sets suffice
cnt3 = [0]
wB3 = exists_decycling_family_orders(R, 3, cnt3)
assert wB3 is not None
res["inv_R"] = 3

# upper bound inv(C3 -> R) <= 3: add two vertices u,v of C3 to each of the three sets
fam_D = [mask({0, 1}) | (mask(S, 3)) for S in (A | B, A | C, B | C)]
T = D
for X in fam_D:
    T = invert(T, X)
assert is_acyclic_tournament(T) and not has_directed_cycle(T)
# lower bound inv(C3 -> R) >= inv(R) = 3 because R is an induced subdigraph;
# checked directly as well with method B (k = 2) on the 12-vertex tournament
cnt12 = [0]
w12 = exists_decycling_family_orders(D, 2, cnt12)
print("12-vertex dijoin, k=2, order prefixes examined:", cnt12[0], "-> witness:", w12)
assert w12 is None
res["inv_dijoin"] = 3
res["inv_L_plus_inv_R"] = res["inv_L"] + res["inv_R"]
res["families_of_size_2_tested_method_A"] = nfam
res["order_prefixes_examined_method_B_R"] = cnt[0]
res["order_prefixes_examined_method_B_dijoin"] = cnt12[0]
res["R_out_neighbour_lists"] = {str(u + 1): [v + 1 for v in range(9) if R[u] >> v & 1] for u in range(9)}
res["decycling_family_R"] = [[v + 1 for v in range(9) if X >> v & 1] for X in fam_R]
res["decycling_family_dijoin"] = [
    ["c%d" % (v + 1) if v < 3 else str(v - 2) for v in range(12) if X >> v & 1] for X in fam_D]
res["seconds"] = round(time.time() - t0, 2)
print(json.dumps(res, indent=1))
json.dump(res, open("counterexample.json", "w"), indent=1)
print("inv(C3)=1, inv(R)=3, inv(C3->R)=3 < 4.  Conjecture 1.4 fails.")

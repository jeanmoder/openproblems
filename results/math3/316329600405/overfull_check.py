"""Cross-check of the list of 8-vertex tournaments R with inv(R) = inv(C3 -> R) = 3
("overfull" tournaments in the terminology of Behague & Gaudart-Wifling, arXiv:2509.10232).

By Lemma 2.7 / Corollary 2.9 there, a tournament R with inv(R) = 3 is overfull iff it has
a decycling matrix of rank 2 with zero diagonal, i.e. iff R is obtained from a transitive
tournament by reversing all arcs between different parts of a complete bipartite or
tripartite graph (other vertices untouched).  This script enumerates all such
constructions on n = 7 and n = 8 vertices, keeps those with inversion number >= 3, and
compares the resulting isomorphism classes with the list produced by the direct search
(min_order.py), which does not use that characterisation.
usage: python overfull_check.py"""
import itertools, json, pickle, time
import numpy as np
from min_order import has_family, canonical_code, code_of, decode

t0 = time.time()
out = {}
for n in (7, 8):
    perms = np.array(list(itertools.permutations(range(n))), dtype=np.int64)
    found = {}
    tested = 0
    for cls in itertools.product(range(4), repeat=n):          # 0 = untouched, 1,2,3 = parts
        # canonical naming of the parts: first used part is 1, second is 2
        seen = []
        for c in cls:
            if c and c not in seen:
                seen.append(c)
        if seen != list(range(1, len(seen) + 1)) or len(seen) < 2:
            continue
        tested += 1
        A = np.zeros((n, n), dtype=np.int8)
        for i in range(n):
            for j in range(i + 1, n):
                if cls[i] and cls[j] and cls[i] != cls[j]:
                    A[j, i] = 1
                else:
                    A[i, j] = 1
        if not has_family(A, 2):
            c = canonical_code(A, perms)
            found.setdefault(c, "".join("zABC"[x] for x in cls))
    out[n] = found
    print("n = %d: %d constructions tested, %d isomorphism classes with inversion number >= 3  (%.0fs)"
          % (n, tested, len(found), time.time() - t0), flush=True)
pickle.dump(out, open("min_order_work/overfull_by_construction.pkl", "wb"))
# compare with the direct search
res8 = []
for i in range(3):
    res8 += pickle.load(open("min_order_work/B_%d_3.pkl" % i, "rb"))
direct = sorted(r["code"] for r in res8 if r["inv"] == 3 and r["inv_C3_dijoin_le_3"])
constr = sorted(out[8])
print("direct search: %d classes on 8 vertices with inv(R) = inv(C3 -> R) = 3" % len(direct))
print("construction : %d classes on 8 vertices" % len(constr))
print("the two lists coincide:", direct == constr, "; n = 7 construction list empty:", len(out[7]) == 0)
json.dump({"n8_overfull_classes": len(direct), "lists_coincide": direct == constr, "n7_construction_classes": len(out[7]),
           "examples": [{"code": c, "pattern_along_transitive_order": out[8][c]} for c in constr]},
          open("overfull_check.json", "w"), indent=1)

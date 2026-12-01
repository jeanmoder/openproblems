"""Exhaustive census: for each even length L, the even ternary words of length
L (one per class under renaming of letters) that are NOT dihedral shuffle
squares.  Method: is_dss_dfs (dss.py).  usage: python enumerate_dss.py LMAX"""
import sys, json, time
from dss import even_words, is_dss_dfs

LMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 12
rows = []
for L in range(2, LMAX + 1, 2):
    t0 = time.time()
    total = 0
    bad = []
    abelian_square_bad = []
    for w in even_words(L):
        total += 1
        if is_dss_dfs(w) is None:
            bad.append(w)
            h = L // 2
            if sorted(w[:h]) == sorted(w[h:]):
                abelian_square_bad.append(w)
    rows.append({"length": L, "even_ternary_words_up_to_renaming": total, "not_dihedral_shuffle_squares": len(bad),
                 "fraction": round(len(bad) / total, 5), "first_examples": bad[:12],
                 "abelian_squares_among_them": len(abelian_square_bad), "abelian_square_examples": abelian_square_bad[:5],
                 "seconds": round(time.time() - t0, 1)})
    print(rows[-1], flush=True)
    if L == 8:
        json.dump(bad, open("counterexamples_length8.json", "w"))
    if L == 10:
        json.dump(bad, open("counterexamples_length10.json", "w"))
json.dump(rows, open("census_L%d.json" % LMAX, "w"), indent=1)

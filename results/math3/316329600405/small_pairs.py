"""Self-contained check (no appeal to the published special cases of the conjecture):

    for all tournaments L, R with |V(L)| + |V(R)| <= 10:   inv(L -> R) = inv(L) + inv(R).

Facts used: inv(L -> R) <= inv(L) + inv(R) (a decycling family of L followed by one of R); inv is monotone under
induced subtournaments, so inv(L -> R) >= inv(L' -> R') for L' in L, R' in R; reversing all arcs preserves inv and
maps L -> R to R^rev -> L^rev; a non-transitive tournament contains the directed triangle C3; a tournament with
inv >= 2 has >= 5 vertices and one with inv >= 3 has >= 7 (computed below).

Cases, with s = inv(L) + inv(R) (if inv(L) = 0 or inv(R) = 0 the statement is clear, since L -> R contains R and L):
  s = 2 (1+1): enough that inv(C3 -> C3) >= 2.
  s = 3 (1+2): L contains C3 and |R| <= 7, so enough that inv(C3 -> R) >= 3 for every R with inv(R) = 2, |R| <= 7;
               by monotonicity only those R all of whose vertex-deleted subtournaments have inv <= 1 need a direct test
               once the smaller ones are done.  (2+1) is the mirror image.
  s = 4 (2+2): |L| = |R| = 5: the 3 x 3 ordered pairs of 5-vertex classes with inv = 2 (10 vertices, no 3 sets).
  s = 4 (1+3): L = C3 and |R| = 7: done in min_order.py (22 classes).  (3+1) is the mirror image.
  s >= 5 is impossible on <= 10 vertices.
usage: python small_pairs.py main            (everything except the nine 10-vertex pairs)
       python small_pairs.py pair i j        (one ordered pair of 5-vertex classes with inv = 2)
       python small_pairs.py report"""
import sys, json, time, os
import numpy as np
import min_order as mo


def inv_of(A):
    return next(k for k in range(0, 4) if mo.has_family(A, k))


def dijoin(A, B):
    a, b = A.shape[0], B.shape[0]
    D = np.zeros((a + b, a + b), dtype=np.int8)
    D[:a, :a] = A
    D[a:, a:] = B
    D[:a, a:] = 1
    return D


C3 = np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]], dtype=np.int8)
W = "min_order_work"
cmd = sys.argv[1]
t0 = time.time()
cls = mo.classes_up_to(7)
inv = {n: [inv_of(A) for A in cls[n]] for n in range(1, 8)}
five = [A for A, k in zip(cls[5], inv[5]) if k == 2]

if cmd == "main":
    hist = {n: {k: inv[n].count(k) for k in sorted(set(inv[n]))} for n in inv}
    print("classes by inversion number:", hist, flush=True)
    assert all(k <= 1 for n in (1, 2, 3, 4) for k in inv[n]) and all(k <= 2 for n in (5, 6) for k in inv[n]) and max(inv[7]) == 3
    res = {"classes_by_inversion_number": {str(n): {str(k): v for k, v in h.items()} for n, h in hist.items()}}
    # s = 2
    ok2 = not mo.has_family(dijoin(C3, C3), 1)
    print("s = 2: inv(C3 -> C3) >= 2:", ok2, flush=True)
    # s = 3
    direct = inherited = 0
    ok3 = True
    for n in (5, 6, 7):
        for A, k in zip(cls[n], inv[n]):
            if k != 2:
                continue
            sub2 = False
            if n > 5:
                for v in range(n):
                    idx = [u for u in range(n) if u != v]
                    if not mo.has_family(A[np.ix_(idx, idx)], 1):
                        sub2 = True
                        break
            if sub2:
                inherited += 1          # contains a smaller tournament with inv = 2, already handled
            else:
                direct += 1
                if mo.has_family(dijoin(C3, A), 2):
                    ok3 = False
                    print("FAILURE s = 3:", mo.code_of(A), flush=True)
    print("s = 3: inv(C3 -> R) >= 3 for all R with inv(R) = 2, |R| <= 7: %s  (%d direct tests, %d by monotonicity)"
          % (ok3, direct, inherited), flush=True)
    res.update({"s2_ok": ok2, "s3_ok": ok3, "s3_direct_tests": direct, "s3_by_monotonicity": inherited,
                "five_vertex_classes_inv2": len(five), "seconds": round(time.time() - t0, 1)})
    json.dump(res, open(W + "/small_pairs_main.json", "w"))
elif cmd == "pair":
    i, j = int(sys.argv[2]), int(sys.argv[3])
    D = dijoin(five[i], five[j])
    fam = mo.decycling_families(D, 3, limit=1)
    ok = len(fam) == 0
    print("pair (%d,%d): 10-vertex dijoin of two 5-vertex tournaments with inv = 2 has no decycling family of 3 sets: %s  (%.0fs)"
          % (i, j, ok, time.time() - t0), flush=True)
    json.dump({"i": i, "j": j, "no_3_family": ok, "seconds": round(time.time() - t0, 1)}, open(W + "/small_pairs_%d_%d.json" % (i, j), "w"))
elif cmd == "report":
    main = json.load(open(W + "/small_pairs_main.json"))
    pairs = [json.load(open(W + "/small_pairs_%d_%d.json" % (i, j))) for i in range(len(five)) for j in range(len(five))]
    rep7 = json.load(open("min_order.json"))
    ok = (main["s2_ok"] and main["s3_ok"] and all(p["no_3_family"] for p in pairs) and len(pairs) == 9
          and rep7["histogram"]["n=7 inv=3"] == 22 and not any(e["n"] == 7 for e in rep7["exceptions"]))
    out = {"statement": "inv(L -> R) = inv(L) + inv(R) for all tournaments with |L| + |R| <= 10", "verified": ok,
           "main": main, "pairs_5_5": pairs}
    json.dump(out, open("small_pairs.json", "w"), indent=1)
    print(json.dumps(out, indent=1)[:1500])
    print("VERIFIED" if ok else "NOT VERIFIED")
    if not ok:
        sys.exit(1)

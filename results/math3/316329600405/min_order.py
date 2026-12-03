"""Is the 12-vertex counterexample of Alon et al. of minimum order?

Published theorems used (not re-proved here):
  (T1) inv(L -> R) = inv(L) + inv(R) whenever inv(L), inv(R) <= 2 or one of them is 0
       (Bang-Jensen-da Silva-Havet for inv(L)+inv(R) <= 3; Alon et al., Theorem 2, for 2+2);
  (T2) a counterexample pair of oriented graphs extends to a counterexample pair of
       tournaments on the same vertex sets (BJdSH Prop. 2.5; Alon et al. Section 3).
Elementary facts: inv is invariant under reversing all arcs, which turns L -> R into
R^rev -> L^rev; inv is monotone under taking induced subdigraphs.

Computation done here (exhaustive, numpy):
  (C1) every tournament on <= 6 vertices has inv <= 2;
  (C2) the list of all tournaments R on 7 and 8 vertices with inv(R) >= 3, with inv(R);
  (C3) for each of them, inv(C3 -> R) >= inv(R) + 1  (no decycling family of size inv(R)).
Consequence: if (L, R) is a counterexample with |L| + |R| <= 11 then by (T1), (T2) and
symmetry we may assume they are tournaments with inv(R) >= 3, so |R| >= 7 by (C1), |L| <= 4,
L is not transitive, so L contains C3 and inv(L) = 1 (inv <= 1 on <= 4 vertices), and
inv(L -> R) >= inv(C3 -> R) >= inv(R) + 1 = inv(L) + inv(R) by (C3): contradiction.

Tournaments are 0/1 adjacency matrices A (A[u,v] = 1 iff u -> v).
A family (X_1..X_k) is encoded by k bitmasks; the arc uv is reversed iff an odd number
of the X_i contain both u and v; a tournament is acyclic iff its out-degrees are distinct.
"""
import sys, json, time, itertools
import numpy as np


# ---------- generation of tournaments up to isomorphism (n <= 7) ----------
def code_of(A):
    n = A.shape[-1]
    iu = np.triu_indices(n, 1)
    bits = A[..., iu[0], iu[1]].astype(np.int64)
    w = (1 << np.arange(len(iu[0]), dtype=np.int64))
    return (bits * w).sum(axis=-1)


def canonical_code(A, perms):
    """min over all relabellings of the upper-triangle code."""
    B = A[perms[:, :, None], perms[:, None, :]]
    return int(code_of(B).min())


def decode(code, n):
    iu = np.triu_indices(n, 1)
    A = np.zeros((n, n), dtype=np.int8)
    bits = (code >> np.arange(len(iu[0]))) & 1
    A[iu[0], iu[1]] = bits
    A[iu[1], iu[0]] = 1 - bits
    return A


def classes_up_to(nmax):
    """dict n -> list of adjacency matrices, one per isomorphism class."""
    cls = {1: [np.zeros((1, 1), dtype=np.int8)]}
    for n in range(2, nmax + 1):
        perms = np.array(list(itertools.permutations(range(n))), dtype=np.int64)
        seen = {}
        for A in cls[n - 1]:
            for nb in range(1 << (n - 1)):
                B = np.zeros((n, n), dtype=np.int8)
                B[:n - 1, :n - 1] = A
                out = (nb >> np.arange(n - 1)) & 1          # new vertex -> old vertex ?
                B[n - 1, :n - 1] = out
                B[:n - 1, n - 1] = 1 - out
                c = canonical_code(B, perms)
                if c not in seen:
                    seen[c] = decode(c, n)
        cls[n] = [seen[c] for c in sorted(seen)]
    return cls


def extensions(A):
    """All one-vertex extensions (labelled) of the tournament A."""
    n = A.shape[0] + 1
    out = []
    for nb in range(1 << (n - 1)):
        B = np.zeros((n, n), dtype=np.int8)
        B[:n - 1, :n - 1] = A
        o = (nb >> np.arange(n - 1)) & 1
        B[n - 1, :n - 1] = o
        B[:n - 1, n - 1] = 1 - o
        out.append(B)
    return out


# ---------- inversion machinery ---------------------------------------------
def gain_table(A):
    """G[X, u] = change of the out-degree of u when the vertex set X is inverted
    (0 if u is not in X)."""
    n = A.shape[0]
    s = (A.T - A).astype(np.int16)            # s[u,v] = +1 if v->u, -1 if u->v, 0 on the diagonal
    X = np.arange(1 << n)
    member = ((X[:, None] >> np.arange(n)[None, :]) & 1).astype(np.int16)     # (2^n, n)
    G = member * (member @ s.T)                # sum over v in X of s[u,v], masked by u in X
    return G


def decycling_families(A, k, limit=None):
    """All ordered k-tuples (k = 1, 2, 3) of vertex subsets whose inversion makes A acyclic.
    Returns an array of shape (m, k) of bitmasks."""
    n = A.shape[0]
    N = 1 << n
    G = gain_table(A)
    out = A.sum(axis=1).astype(np.int16)
    full = (1 << n) - 1
    X = np.arange(N)
    res = []
    if k == 1:
        d = out[None, :] + G
        ok = ((1 << d.astype(np.int64)).sum(axis=1) == full) & (d.min(axis=1) >= 0)
        return X[ok][:, None]
    if k == 2:
        d = out[None, None, :] + G[:, None, :] + G[None, :, :] - 2 * G[X[:, None] & X[None, :]]
        d = d.astype(np.int64)
        ok = ((1 << np.clip(d, 0, 62)).sum(axis=2) == full) & (d.min(axis=2) >= 0)
        i, j = np.nonzero(ok)
        return np.stack([i, j], axis=1)
    if k == 3:
        # unordered families only: x1 <= x2, x1 <= x3 (the remaining symmetry x2 <-> x3 is harmless)
        base2 = G[:, None, :] + G[None, :, :] - 2 * G[X[:, None] & X[None, :]]      # (N,N,n) for (X2,X3)
        and23 = X[:, None] & X[None, :]
        for x1 in range(N):
            Xs = X[x1:]
            d = (out[None, None, :] + G[x1][None, None, :] + base2[x1:, x1:]
                 - 2 * G[x1 & Xs][:, None, :] - 2 * G[x1 & Xs][None, :, :] + 4 * G[x1 & and23[x1:, x1:]])
            d = d.astype(np.int64)
            ok = ((1 << np.clip(d, 0, 62)).sum(axis=2) == full) & (d.min(axis=2) >= 0)
            i, j = np.nonzero(ok)
            if len(i):
                res.append(np.stack([np.full(len(i), x1), i + x1, j + x1], axis=1))
            if limit and sum(len(r) for r in res) >= limit:
                break
        return np.concatenate(res) if res else np.zeros((0, 3), dtype=np.int64)
    raise ValueError


def has_family(A, k):
    """Is inv(A) <= k (k <= 3)?  For k = 3 stops at the first x1 that works."""
    if k == 0:
        return len(set(A.sum(axis=1).tolist())) == A.shape[0]
    if k in (1, 2):
        return len(decycling_families(A, k)) > 0
    return len(decycling_families(A, 3, limit=1)) > 0


def apply_family(A, fam):
    n = A.shape[0]
    B = A.copy()
    for X in fam:
        idx = [u for u in range(n) if X >> u & 1]
        for u in idx:
            for v in idx:
                if u < v:
                    B[u, v], B[v, u] = B[v, u], B[u, v]
    return B


def dijoin_C3(A):
    n = A.shape[0]
    D = np.zeros((n + 3, n + 3), dtype=np.int8)
    D[0, 1] = D[1, 2] = D[2, 0] = 1
    D[:3, 3:] = 1
    D[3:, 3:] = A
    return D


def extends_to_C3_dijoin(A, fams):
    """Given all decycling k-families of R = A (array (m,k) of bitmasks), is there one
    that extends to a decycling k-family of C3 -> R, i.e. vectors xi_a, xi_b, xi_c in
    F_2^k (membership of the three new vertices) such that the result is acyclic?
    Returns a witness (family of R, (xi_a, xi_b, xi_c)) or None."""
    n = A.shape[0]
    k = fams.shape[1]
    K = 1 << k
    par = np.array([bin(x).count("1") & 1 for x in range(K)], dtype=np.int64)
    xi = np.arange(K)
    # all (xi_a, xi_b, xi_c)
    ca, cb, cc = np.meshgrid(xi, xi, xi, indexing="ij")
    ca, cb, cc = ca.ravel(), cb.ravel(), cc.ravel()
    # inside C3: a->b, b->c, c->a ; reversed iff <xi_u, xi_v> = 1
    rab, rbc, rca = par[ca & cb], par[cb & cc], par[cc & ca]
    da = (1 - rab) + rca            # out-degree of a inside C3 after inversion: a->b kept, or c->a reversed
    db = (1 - rbc) + rab
    dc = (1 - rca) + rbc
    full = (1 << (n + 3)) - 1
    for fam in fams:
        B = apply_family(A, fam)
        dR = B.sum(axis=1)                                   # out-degrees inside R after inversion
        xv = np.zeros(n, dtype=np.int64)                     # membership vector of each vertex of R
        for i, X in enumerate(fam):
            xv |= ((int(X) >> np.arange(n)) & 1) << i
        # rev[u-choice, v] = 1 iff arc (new vertex with vector xi) -> v is reversed
        rev = par[xi[:, None] & xv[None, :]]                 # (K, n)
        keep = n - rev.sum(axis=1)                           # arcs new->v kept
        tot_a = da + keep[ca]
        tot_b = db + keep[cb]
        tot_c = dc + keep[cc]
        dv = dR[None, :] + rev[ca] + rev[cb] + rev[cc]       # (K^3, n)
        m = (1 << tot_a) | (1 << tot_b) | (1 << tot_c)
        ok = (np.bitwise_or.reduce(1 << dv, axis=1) | m) == full
        if ok.any():
            t = int(np.flatnonzero(ok)[0])
            return [int(x) for x in fam], (int(ca[t]), int(cb[t]), int(cc[t]))
    return None


if __name__ == "__main__":
    # usage:  python min_order.py prep            -> classes on <= 7 vertices, checks (C1), n = 7 part of (C2), (C3)
    #         python min_order.py A i m           -> slice i of m of the 8-vertex extensions: those with inv >= 3
    #         python min_order.py merge m         -> isomorphism classes among them
    #         python min_order.py B i m           -> slice i of m: (C3) for the 8-vertex classes
    #         python min_order.py report m
    import pickle, os
    cmd = sys.argv[1]
    t0 = time.time()
    W = "min_order_work"
    os.makedirs(W, exist_ok=True)

    def c3_check(A):
        fams = decycling_families(A, 3)
        if len(fams) == 0:
            return {"code": int(code_of(A)), "n": int(A.shape[0]), "inv": ">=4"}
        w = extends_to_C3_dijoin(A, fams)
        return {"code": int(code_of(A)), "n": int(A.shape[0]), "inv": 3, "decycling_3_families_unordered": int(len(fams)),
                "inv_C3_dijoin_le_3": w is not None, "witness": w}

    if cmd == "prep":
        cls = classes_up_to(7)
        counts = {n: len(cls[n]) for n in cls}
        print("isomorphism classes of tournaments:", counts, "(expected 1,1,2,4,12,56,456)", flush=True)
        assert [counts[n] for n in range(1, 8)] == [1, 1, 2, 4, 12, 56, 456]
        maxinv = {}
        for n in range(1, 7):
            maxinv[n] = max(next(k for k in range(0, 4) if has_family(A, k)) for A in cls[n])
        print("(C1) maximum inversion number over all tournaments on n vertices:", maxinv, flush=True)
        assert max(maxinv.values()) <= 2
        hard7 = [A for A in cls[7] if not has_family(A, 2)]
        res7 = [c3_check(A) for A in hard7]
        print("(C2) classes on 7 vertices with inv >= 3: %d of 456; (C3) results:" % len(hard7),
              [(r["inv"], r.get("inv_C3_dijoin_le_3")) for r in res7], flush=True)
        pickle.dump({"cls7": cls[7], "counts": counts, "maxinv": maxinv, "res7": res7}, open(W + "/prep.pkl", "wb"))
    elif cmd == "A":
        i, m = int(sys.argv[2]), int(sys.argv[3])
        cls7 = pickle.load(open(W + "/prep.pkl", "rb"))["cls7"]
        perms8 = np.array(list(itertools.permutations(range(8))), dtype=np.int64)
        seen = {}
        examined = 0
        hard_labelled = 0
        for A in cls7[i::m]:
            for B in extensions(A):
                examined += 1
                if not has_family(B, 2):
                    hard_labelled += 1
                    c = canonical_code(B, perms8)
                    seen.setdefault(c, None)
        pickle.dump({"examined": examined, "hard_labelled": hard_labelled, "codes": sorted(seen)}, open(W + "/A_%d_%d.pkl" % (i, m), "wb"))
        print("A slice %d/%d: examined %d labelled 8-vertex tournaments, %d with inv >= 3, %d canonical codes  %.0fs"
              % (i, m, examined, hard_labelled, len(seen), time.time() - t0), flush=True)
    elif cmd == "merge":
        m = int(sys.argv[2])
        codes = set()
        examined = hard = 0
        for i in range(m):
            d = pickle.load(open(W + "/A_%d_%d.pkl" % (i, m), "rb"))
            codes |= set(d["codes"]); examined += d["examined"]; hard += d["hard_labelled"]
        codes = sorted(codes)
        pickle.dump({"codes": codes, "examined": examined, "hard_labelled": hard}, open(W + "/merged.pkl", "wb"))
        print("(C2) labelled 8-vertex tournaments examined: %d (they cover every isomorphism class); with inv >= 3: %d labelled, %d classes"
              % (examined, hard, len(codes)), flush=True)
    elif cmd == "B":
        i, m = int(sys.argv[2]), int(sys.argv[3])
        codes = pickle.load(open(W + "/merged.pkl", "rb"))["codes"]
        out = []
        for c in codes[i::m]:
            out.append(c3_check(decode(c, 8)))
            if out[-1]["inv"] == 3 and out[-1]["inv_C3_dijoin_le_3"]:
                print("SMALLER COUNTEREXAMPLE:", out[-1], flush=True)
        pickle.dump(out, open(W + "/B_%d_%d.pkl" % (i, m), "wb"))
        print("B slice %d/%d: %d classes done  %.0fs" % (i, m, len(out), time.time() - t0), flush=True)
    elif cmd == "report":
        m = int(sys.argv[2])
        if m <= 0:
            raise SystemExit("Number of B shards must be positive")
        prep = pickle.load(open(W + "/prep.pkl", "rb"))
        merged = pickle.load(open(W + "/merged.pkl", "rb"))
        res8 = []
        for i in range(m):
            with open(W + "/B_%d_%d.pkl" % (i, m), "rb") as f:
                shard = pickle.load(f)
            if sorted(r["code"] for r in shard) != merged["codes"][i::m]:
                raise SystemExit(f"B shard {i}/{m} does not match the merged tournament codes. Rerun B {i} {m}.")
            res8.extend(shard)
        allres = prep["res7"] + res8
        hist = {}
        for r in allres:
            key = "n=%d inv=%s" % (r["n"], r["inv"])
            hist[key] = hist.get(key, 0) + 1
        exceptions = [r for r in allres if r["inv"] != 3 or r["inv_C3_dijoin_le_3"]]
        report = {"class_counts": prep["counts"], "max_inv_by_order_n_le_6": prep["maxinv"],
                  "n7_classes_inv_ge_3": len(prep["res7"]), "n8_labelled_examined": merged["examined"],
                  "n8_labelled_inv_ge_3": merged["hard_labelled"], "n8_classes_inv_ge_3": len(merged["codes"]),
                  "histogram": hist, "exceptions": exceptions,
                  "min_unordered_3_families": min(r["decycling_3_families_unordered"] for r in allres if r["inv"] == 3),
                  "max_unordered_3_families": max(r["decycling_3_families_unordered"] for r in allres if r["inv"] == 3),
                  "codes_n7": [r["code"] for r in prep["res7"]]}
        json.dump(report, open("min_order.json", "w"), indent=1)
        print(json.dumps({k: v for k, v in report.items() if k != "codes_n7"}, indent=1))
        if not exceptions:
            print("RESULT: every tournament R on 7 or 8 vertices with inv(R) >= 3 has inv(R) = 3 and inv(C3 -> R) = 4;")
            print("        hence (with theorems T1, T2) no counterexample to the dijoin conjecture has fewer than 12 vertices.")

"""Exhaustive search: all pseudopalindromic prefixes of length <= LMAX of all
binary generalized pseudostandard sequences u(Delta,Theta), with their minimum
string attractor size.

Completeness argument.  w_{n+1} has w_n delta_{n+1} as a prefix, so
|w_{n+1}| > |w_n| and every w_n is a prefix of u(Delta,Theta).  We walk the
tree of all directive bi-sequence prefixes; a node is the word w_n.  The subtree
below a node depends only on the word w_n (the recurrence uses nothing else),
so nodes are memoised by word.  A node with |w_n| >= LMAX is not extended: every
prefix of u of length <= LMAX is then a prefix of w_n.  Hence the set collected
below is exactly the set of pseudopalindromic prefixes of length <= LMAX of all
generalized pseudostandard sequences.  By the letter-exchange symmetry (it
commutes with R, E and both closures and maps attractors to attractors) only
delta_1 = 0 is explored; the other half is the letter-exchanged copy.
"""
import sys, json, time
from pseudo import *

LMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 60
t0 = time.time()
seen_nodes = set()
stack = [""]
prefixes = {}          # pseudopalindromic prefix -> a directive bi-sequence prefix producing a word containing it
node_path = {"": ("", "")}
nodes = 0
while stack:
    w = stack.pop()
    dpath, tpath = node_path[w]
    for d in ("0",) if w == "" else ("0", "1"):
        for t in ("R", "E"):
            v = closure_by_suffix(w + d, t)
            if v in seen_nodes:
                continue
            seen_nodes.add(v)
            nodes += 1
            node_path[v] = (dpath + d, tpath + t)
            head = v[:LMAX]
            for L in range(1, len(head) + 1):
                p = head[:L]
                if p not in prefixes and (is_pal(p) or is_antipal(p)):
                    prefixes[p] = (dpath + d, tpath + t)
            if len(v) < LMAX:
                stack.append(v)
print("LMAX", LMAX, "tree nodes (distinct words w_n):", nodes, "distinct pseudopalindromic prefixes:", len(prefixes),
      "time %.1fs" % (time.time() - t0), flush=True)

hist = {}
big = []
for p in sorted(prefixes, key=lambda s: (len(s), s)):
    size, wit = min_attractor_bb(p)
    assert is_attractor(p, wit)
    hist[size] = hist.get(size, 0) + 1
    if size >= 5:
        big.append({"length": len(p), "word": p, "min_attractor": size, "witness": list(wit),
                    "kind": "palindrome" if is_pal(p) else "antipalindrome",
                    "delta_prefix": prefixes[p][0], "theta_prefix": prefixes[p][1],
                    "is_w_n_of_this_prefix": words(*prefixes[p])[-1] == p})
print("histogram of minimum attractor sizes:", dict(sorted(hist.items())))
print("prefixes needing >= 5 positions:", len(big))
for b in big[:40]:
    print(b)
json.dump({"LMAX": LMAX, "tree_nodes": nodes, "distinct_pseudopalindromic_prefixes": len(prefixes),
           "histogram": {str(k): v for k, v in sorted(hist.items())}, "size_ge_5": big,
           "seconds": round(time.time() - t0, 1)}, open("search_L%d.json" % LMAX, "w"), indent=1)
print("time %.1fs" % (time.time() - t0))

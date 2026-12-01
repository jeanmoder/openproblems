"""Deeper census: all pseudopalindromic prefixes of length in (LMIN, LMAX] of all binary
generalized pseudostandard sequences (delta_1 = 0); for each, decide whether a string
attractor of size <= CAP exists (branch and bound with that cap; the attractor found is then
re-checked directly from the definition), and compute the exact minimum only when it does not.
usage: python search_big.py LMIN LMAX CAP"""
import sys, json, time
from pseudo import *

LMIN, LMAX, CAP = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
t0 = time.time()
seen_nodes = set()
stack = [""]
prefixes = {}
node_path = {"": ("", "")}
while stack:
    w = stack.pop()
    dpath, tpath = node_path[w]
    for d in ("0",) if w == "" else ("0", "1"):
        for t in ("R", "E"):
            v = closure_by_suffix(w + d, t)
            if v in seen_nodes:
                continue
            seen_nodes.add(v)
            node_path[v] = (dpath + d, tpath + t)
            head = v[:LMAX]
            for L in range(LMIN + 1, len(head) + 1):
                p = head[:L]
                if p not in prefixes and (is_pal(p) or is_antipal(p)):
                    prefixes[p] = (dpath + d, tpath + t)
            if len(v) < LMAX:
                stack.append(v)
print("LMIN", LMIN, "LMAX", LMAX, "distinct pseudopalindromic prefixes in range:", len(prefixes), "%.1fs" % (time.time() - t0), flush=True)
hist = {}
big = []
done = 0
for p in sorted(prefixes, key=lambda s: (len(s), s)):
    size, wit = min_attractor_bb(p, upper=CAP)
    if size <= CAP:
        assert len(wit) == size and is_attractor(p, wit)      # definition-level check of the witness
    if size > CAP:
        size, wit = min_attractor_bb(p)
        big.append({"length": len(p), "word": p, "min_attractor": size, "witness": list(wit),
                    "delta_prefix": prefixes[p][0], "theta_prefix": prefixes[p][1]})
        print("SIZE", size, "length", len(p), p, prefixes[p], flush=True)
    key = size if size > CAP else "<=%d" % CAP
    hist[key] = hist.get(key, 0) + 1
    done += 1
    if done % 5000 == 0:
        print("  done", done, "at length", len(p), "%.0fs" % (time.time() - t0), flush=True)
print("histogram:", hist, "%.1fs" % (time.time() - t0))
json.dump({"LMIN": LMIN, "LMAX": LMAX, "CAP": CAP, "prefixes": len(prefixes), "histogram": {str(k): v for k, v in hist.items()},
           "above_cap": big, "seconds": round(time.time() - t0, 1)}, open("search_big_%d_%d_cap%d.json" % (LMIN, LMAX, CAP), "w"), indent=1)

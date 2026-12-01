"""Integrity check: the 456 * 128 = 58368 labelled one-vertex extensions of the 7-vertex classes fall into how many
isomorphism classes?  (Every 8-vertex tournament is isomorphic to one of them, so this is the number of
tournaments on 8 vertices up to isomorphism.)"""
import pickle, itertools, json, time
import numpy as np
from min_order import extensions, canonical_code
t0 = time.time()
cls7 = pickle.load(open("min_order_work/prep.pkl", "rb"))["cls7"]
perms8 = np.array(list(itertools.permutations(range(8))), dtype=np.int64)
codes = set()
n = 0
for A in cls7:
    for B in extensions(A):
        n += 1
        codes.add(canonical_code(B, perms8))
print("labelled extensions:", n, " isomorphism classes on 8 vertices:", len(codes), " (%.0fs)" % (time.time() - t0))
json.dump({"labelled_extensions": n, "classes_on_8_vertices": len(codes)}, open("count8.json", "w"))

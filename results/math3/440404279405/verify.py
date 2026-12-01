"""verify.py - re-derives the headline claims for problem 440404279405:
  (1) w5 = 010110010101100101101001101010011010 (Delta = 00101.., Theta = EEEER..) is a
      palindromic prefix of a binary generalized pseudostandard sequence and has no string
      attractor of size <= 4 (three independent arguments), while it has one of size 5;
  (2) among ALL pseudopalindromic prefixes of ALL binary generalized pseudostandard
      sequences, none of length < 36 needs more than four positions, and w5 and its
      letter-exchanged copy are the only ones of length 36 that do;
  (3) a prefix of length 49 needs six positions.
Exits non-zero on failure.  Runtime about 20 s.  Standard library only."""
import sys, time
from itertools import combinations
from math import comb

t0 = time.time()
FAIL = []


def check(cond, msg):
    print(("ok   " if cond else "FAIL ") + msg, flush=True)
    if not cond:
        FAIL.append(msg)


# ---------- definitions re-implemented from scratch (independent of pseudo.py) ----------
def rev(w):
    return w[::-1]


def exch(w):
    return "".join("1" if c == "0" else "0" for c in reversed(w))


def closure(w, theta):
    """shortest word v with prefix w and theta(v) = v, by trying every extension length"""
    f = rev if theta == "R" else exch
    for extra in range(len(w) + 1):
        # v = w + s with |s| = extra is fixed by f  iff  v = f(v); s is forced: v must equal f(v),
        # so v = w + f(w)[len(w)-extra:]  (the last `extra` letters of f(w)), then test
        v = w + f(w)[len(w) - extra:] if extra else w
        if f(v) == v:
            return v
    raise AssertionError


def w_sequence(delta, theta):
    w, out = "", []
    for d, t in zip(delta, theta):
        w = closure(w + d, t)
        out.append(w)
    return out


def occurrences(w):
    occ = {}
    n = len(w)
    for i in range(n):
        for j in range(i + 1, n + 1):
            occ.setdefault(w[i:j], []).append(i)
    return occ


def is_attractor_def(w, G):
    """definition: every non-empty factor has an occurrence containing a position of G"""
    for f, starts in occurrences(w).items():
        if not any(any(s <= g < s + len(f) for g in G) for s in starts):
            return False
    return True


# ---------- (1) the word ----------------------------------------------------------------
W5 = "010110010101100101101001101010011010"
ws = w_sequence("00101", "EEEER")
check(ws == ["01", "0101", "0101100101", "010110010101100101", W5], "w1..w5 for Delta=00101, Theta=EEEER; |w5| = %d" % len(ws[-1]))
check(W5 == rev(W5), "w5 is a palindrome, hence a pseudopalindromic prefix of u(Delta,Theta)")
import pseudo
check(pseudo.words("00101", "EEEER", pseudo.closure_by_suffix) == ws and pseudo.words("00101", "EEEER", pseudo.closure_by_definition) == ws,
      "same words from the two closure routines of pseudo.py (longest-suffix formula, shortest-extension search)")
# controls from the source paper (Example 2 and Example 4)
check(closure("000", "E") == "000111" and closure("0001", "R") == "0001000" and closure("01101", "R") == "0110110"
      and closure("01101", "E") == "01101001" and closure("0001", "E") == "000111" and closure("000", "R") == "000",
      "closure reproduces Example 2 of the source paper")
check(w_sequence("01111", "RERER") == ["0", "01", "0110", "01101001", "0110100110010110"], "Thue-Morse prefixes (Example 4 of the source paper)")
check(is_attractor_def("010010", {1, 3}), "{1,3} is an attractor of 010010 (source paper, Section 2)")

# upper bound
check(is_attractor_def(W5, {3, 7, 15, 21, 25}), "{3,7,15,21,25} is an attractor of w5 (definition-level check)")

# lower bound, argument A: exhaustive over all subsets of size <= 4 (bitmask formulation)
occ = occurrences(W5)
cover = []
for f, starts in occ.items():
    m = 0
    for s in starts:
        m |= ((1 << len(f)) - 1) << s
    cover.append(m)
cover = sorted(set(cover), key=lambda m: bin(m).count("1"))
minimal = []
for m in cover:
    if not any(k & m == k for k in minimal):
        minimal.append(m)
tested = 0
found = None
for s in range(1, 5):
    for G in combinations(range(36), s):
        tested += 1
        g = sum(1 << p for p in G)
        if all(g & m for m in minimal):
            found = G
check(found is None and tested == comb(36, 1) + comb(36, 2) + comb(36, 3) + comb(36, 4),
      "argument A: none of the %d position sets of size <= 4 meets every factor's occurrence set" % tested)
# the bitmask reduction is validated on a random sample against the definition-level checker
import random
random.seed(2026)
agree = True
for _ in range(400):
    G = set(random.sample(range(36), random.choice((4, 5, 6))))
    g = sum(1 << p for p in G)
    agree = agree and (all(g & m for m in cover) == is_attractor_def(W5, G))
check(agree, "bitmask test agrees with the definition-level test on 400 random position sets")

# lower bound, argument B: seven factors force five positions (as in the Zenodo note, re-checked here)
C = {}
for f in ("001010", "101011", "1100", "101101", "010100", "110101", "0011"):
    C[f] = set()
    for s in occ[f]:
        C[f] |= set(range(s, s + len(f)))
left = [C["001010"], C["101011"], C["1100"]]
mid = C["101101"]
right = [C["010100"], C["110101"], C["0011"]]
ok = (all(c <= set(range(3, 15)) for c in left) and not (left[0] & left[1] & left[2])
      and mid <= set(range(15, 21))
      and all(c <= set(range(21, 33)) for c in right) and not (right[0] & right[1] & right[2]))
check(ok, "argument B: three factors inside [3,14] with empty common cover, one inside [15,20], three inside [21,32] "
          "with empty common cover  =>  every attractor has >= 2 + 1 + 2 = 5 positions")

# lower bound, argument C: exact branch and bound of pseudo.py
size, wit = pseudo.min_attractor_bb(W5)
check(size == 5 and is_attractor_def(W5, set(wit)), "argument C: branch-and-bound minimum = 5, witness %s" % (wit,))

# ---------- (2) exhaustive search over all generalized pseudostandard sequences -----------
LMAX = 49
seen, stack, prefixes = set(), [""], {}
while stack:
    w = stack.pop()
    for d in ("0",) if w == "" else ("0", "1"):
        for t in ("R", "E"):
            v = closure(w + d, t)
            if v in seen:
                continue
            seen.add(v)
            head = v[:LMAX]
            for L in range(1, len(head) + 1):
                p = head[:L]
                if p not in prefixes and (p == rev(p) or p == exch(p)):
                    prefixes[p] = True
            if len(v) < LMAX:
                stack.append(v)
sizes = {p: pseudo.min_attractor_bb(p)[0] for p in prefixes}
big = sorted((len(p), p, s) for p, s in sizes.items() if s >= 5)
check(all(s <= 4 for p, s in sizes.items() if len(p) < 36), "no pseudopalindromic prefix of length < 36 needs more than 4 positions "
      "(%d distinct prefixes of length <= %d examined, delta_1 = 0)" % (len(prefixes), LMAX))
check([b for b in big if b[0] == 36] == [(36, W5, 5)], "w5 is the only prefix of length 36 (with delta_1 = 0) needing 5 positions")
six = [b for b in big if b[2] >= 6]
W49 = "0010011011001000111011001001101110001001101100100"
check(six and six[0] == (49, W49, 6) and w_sequence("0011001", "RRRERER")[-1] == W49 and is_attractor_def(W49, {4, 11, 16, 21, 28, 33}),
      "(3) the shortest prefix needing 6 positions has length 49: w7 for Delta=0011001, Theta=RRRERER")
# independent exhaustive confirmation that W49 has no attractor of size 5 (C(49,5) = 1,906,884 sets)
occ49 = occurrences(W49)
cov49 = set()
for f, starts in occ49.items():
    m = 0
    for s in starts:
        m |= ((1 << len(f)) - 1) << s
    cov49.add(m)
cov49 = sorted(cov49, key=lambda m: bin(m).count("1"))
min49 = []
for m in cov49:
    if not any(k & m == k for k in min49):
        min49.append(m)
bits = [1 << i for i in range(49)]
none5 = True
for G in combinations(range(49), 5):
    g = bits[G[0]] | bits[G[1]] | bits[G[2]] | bits[G[3]] | bits[G[4]]
    for m in min49:
        if not g & m:
            break
    else:
        none5 = False
        break
check(none5, "all C(49,5) = %d position sets of size 5 fail for the length-49 word" % comb(49, 5))

print("seconds: %.1f" % (time.time() - t0))
if FAIL:
    print("VERIFICATION FAILED:", FAIL)
    sys.exit(1)
print("VERIFIED: the bound four fails (length 36, size 5; length 49, size 6).")

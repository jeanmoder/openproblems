#!/usr/bin/env python3
"""Independent re-check of the headline claims in RESULT.md.

Run from this directory:
    python3 verify.py            # live Entrez checks + offline recomputation
    python3 verify.py --offline  # skip the network, recompute everything else

What it does
------------
A. Re-runs the exact Entrez count queries against NCBI nuccore (no API key,
   <=3 requests/second, generic tool name, no email address) and compares them
   with the counts recorded at harvest time. GenBank only grows, so a LARGER
   count is expected and is reported, not failed; a SMALLER count, or a count
   that has grown by more than 25%, is flagged.
B. Recomputes, from the published tables alone and by a second method (direct
   column comparison of the published haplotype window strings, no alignment),
   every divergence and association number quoted in RESULT.md.
C. Exits non-zero if any claim that should not drift has drifted.

Expected runtime: a few seconds offline, under a minute with the network.
"""
import csv
import json
import os
import sys
import math
import time
import collections
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
OFFLINE = "--offline" in sys.argv
FAIL = []
WARN = []
NOTE = []


def ok(msg):
    print("  PASS  %s" % msg)


def bad(msg):
    print("  FAIL  %s" % msg)
    FAIL.append(msg)


def warn(msg):
    print("  WARN  %s" % msg)
    WARN.append(msg)


def note(msg):
    print("  note  %s" % msg)
    NOTE.append(msg)


# --------------------------------------------------------------------------
# minimal E-utilities client, same settings as the harvest
# --------------------------------------------------------------------------
_last = [0.0]


def esearch_count(term, db="nuccore"):
    dt = time.time() - _last[0]
    if dt < 0.4:
        time.sleep(0.4 - dt)
    _last[0] = time.time()
    url = ("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?"
           + urllib.parse.urlencode({"db": db, "term": term, "retmax": 0,
                                     "tool": "research-script"}))
    req = urllib.request.Request(url, headers={"User-Agent": "research-script/1.0"})
    with urllib.request.urlopen(req, timeout=90) as fh:
        return int(ET.fromstring(fh.read()).findtext("Count"))


def load(name):
    with open(os.path.join(HERE, name)) as fh:
        return json.load(fh)


def rows(name):
    with open(os.path.join(HERE, name)) as fh:
        return list(csv.DictReader(fh))


print(__doc__.split("What it does")[0].strip())
print("\n" + "=" * 74)
claims = load("claims.json")
recs = rows("records_metadata.csv")
core = [r for r in recs if r["dataset"] == "core"]
usable = [r for r in recs if "NOT_AN_ANAPLASMA_SEQUENCE" not in r["flags"]]

# ==========================================================================
print("A. Entrez count queries")
print("=" * 74)
if OFFLINE:
    note("skipped (--offline)")
else:
    for name, q in claims["entrez_queries"].items():
        recorded = claims["entrez_counts_at_harvest"][name]
        try:
            live = esearch_count(q)
        except Exception as exc:
            warn("%s: could not reach NCBI (%s)" % (name, exc))
            continue
        if live == recorded:
            ok("%-24s %6d  (unchanged since %s)" % (name, live, claims["harvest_date"]))
        elif live > recorded:
            grow = 100.0 * (live - recorded) / recorded
            msg = ("%-24s %6d now vs %6d at harvest on %s: +%d records (+%.1f%%) "
                   "added since. Expected; counts in RESULT.md are as of the harvest date."
                   % (name, live, recorded, claims["harvest_date"], live - recorded, grow))
            if grow > 25.0:
                warn(msg + " Growth exceeds 25%: re-run the harvest before quoting the tables.")
            else:
                note(msg)
        else:
            bad("%-24s %6d now < %6d at harvest: records were REMOVED or the query "
                "changed meaning; re-check before quoting." % (name, live, recorded))

    # the zero-human claim is a live claim and must stay zero
    for q, label in claims["must_be_zero_queries"].items():
        try:
            n = esearch_count(q)
        except Exception as exc:
            warn("%s: could not reach NCBI (%s)" % (label, exc))
            continue
        if n == 0:
            ok("%s == 0  [%s]" % (label, q))
        else:
            bad("%s is now %d, was 0: a human-host A. platys record has appeared; "
                "the 'no human sequence' claim in RESULT.md no longer holds." % (label, n))

# ==========================================================================
print("\n" + "=" * 74)
print("B. The published metadata table matches the recorded counts")
print("=" * 74)
checks = [
    ("core records", len(core), claims["n_core_records"]),
    ("core + identity-extended records", len(recs), claims["n_all_records"]),
    ("records excluded as not Anaplasma", len(recs) - len(usable),
     claims["n_non_anaplasma_excluded"]),
    ("records with a human host", sum(1 for r in usable if r["host_group"] == "human"),
     0),
]
for label, got, want in checks:
    (ok if got == want else bad)("%-38s %5d (expected %d)" % (label, got, want))

for mk, want in claims["core_by_marker"].items():
    got = sum(1 for r in core if r["marker_primary"] == mk)
    (ok if got == want else bad)("core %-22s %5d (expected %d)" % (mk, got, want))

for grp, want in claims["core_by_host_group"].items():
    got = sum(1 for r in core if (r["host_group"] or "(unknown)") == grp)
    (ok if got == want else bad)("core host group %-14s %5d (expected %d)" % (grp, got, want))

# ==========================================================================
print("\n" + "=" * 74)
print("C. Divergence between host-dominant haplotypes, recomputed by direct")
print("   column comparison of the published window strings (no alignment)")
print("=" * 74)


def read_fasta(path):
    d, name, buf = {}, None, []
    with open(path) as fh:
        for line in fh:
            line = line.rstrip()
            if line.startswith(">"):
                if name:
                    d[name] = "".join(buf)
                name, buf = line[1:].split()[0], []
            elif line:
                buf.append(line)
    if name:
        d[name] = "".join(buf)
    return d


for tag, exp in claims["dominant_haplotype_divergence"].items():
    fa = read_fasta(os.path.join(HERE, exp["fasta"]))
    key = {k.split("_", 1)[1]: v for k, v in fa.items()}
    a, b = key.get(exp["haplotype_a"]), key.get(exp["haplotype_b"])
    if a is None or b is None:
        bad("%s: haplotype %s or %s missing from %s"
            % (tag, exp["haplotype_a"], exp["haplotype_b"], exp["fasta"]))
        continue
    if len(a) != len(b):
        bad("%s: window strings differ in length (%d vs %d)" % (tag, len(a), len(b)))
        continue
    d = sum(1 for x, y in zip(a, b) if x != y)
    ident = round(100.0 * (1 - d / len(a)), 2)
    good = d == exp["differences"] and abs(ident - exp["percent_identity"]) < 0.02
    (ok if good else bad)(
        "%-6s %s vs %s over %d bp: %d differences, %.2f%% identity (expected %d, %.2f%%)"
        % (tag, exp["haplotype_a"], exp["haplotype_b"], len(a), d, ident,
           exp["differences"], exp["percent_identity"]))

# segregating sites, recomputed from the same files
for tag, exp in claims["segregating_sites"].items():
    fa = read_fasta(os.path.join(HERE, exp["fasta"]))
    counts = {}
    with open(os.path.join(HERE, exp["table"])) as fh:
        for r in csv.DictReader(fh):
            counts[r["haplotype"]] = int(r["n_sequences"])
    seqs = {k.split("_", 1)[1]: v for k, v in fa.items()}
    L = len(next(iter(seqs.values())))
    seg = 0
    for i in range(L):
        alleles = {s[i] for h, s in seqs.items() if counts.get(h, 0) > 0 and s[i] in "ACGT"}
        if len(alleles) > 1:
            seg += 1
    (ok if seg == exp["segregating_sites"] else bad)(
        "%-6s segregating sites in the %d bp window: %d (expected %d)"
        % (tag, L, seg, exp["segregating_sites"]))

# ==========================================================================
print("\n" + "=" * 74)
print("D. Haplotype x host-group association, recomputed from the published")
print("   contingency tables (Cramer's V + permutation test, pure Python)")
print("=" * 74)


def cramers_v(tab):
    nr, nc = len(tab), len(tab[0])
    n = sum(sum(r) for r in tab)
    if n == 0 or min(nr, nc) < 2:
        return 0.0
    rs = [sum(r) for r in tab]
    cs = [sum(tab[i][j] for i in range(nr)) for j in range(nc)]
    chi2 = 0.0
    for i in range(nr):
        for j in range(nc):
            e = rs[i] * cs[j] / n
            if e > 0:
                chi2 += (tab[i][j] - e) ** 2 / e
    return math.sqrt(chi2 / (n * (min(nr, nc) - 1)))


def sharing_difference(labels_h, labels_g):
    n = len(labels_h)
    hc = collections.Counter(labels_h)
    gc = collections.Counter(labels_g)
    jc = collections.Counter(zip(labels_h, labels_g))
    tot = n * (n - 1) // 2
    same_g = sum(v * (v - 1) // 2 for v in gc.values())
    same_h = sum(v * (v - 1) // 2 for v in hc.values())
    same_both = sum(v * (v - 1) // 2 for v in jc.values())
    diff_g = tot - same_g
    if same_g == 0 or diff_g == 0:
        return float("nan")
    return same_both / same_g - (same_h - same_both) / diff_g


import random

for tag, exp in claims["association"].items():
    tb = rows(exp["table"])
    groups = [g for g in exp["host_groups"]]
    H, G = [], []
    for r in tb:
        for g in groups:
            for _ in range(int(r.get(g, 0) or 0)):
                H.append(r["haplotype"])
                G.append(g)
    if not H:
        bad("%s: could not rebuild the contingency table from %s" % (tag, exp["table"]))
        continue
    hs = sorted(set(H))
    tab = [[sum(1 for a, b in zip(H, G) if a == h and b == g) for g in groups] for h in hs]
    v = cramers_v(tab)
    lo, hi = exp["cramers_v_boot95"]
    good = lo - 0.02 <= v <= hi + 0.02
    (ok if good else bad)("%-6s n=%d, Cramer's V = %.4f (reported %.4f, bootstrap 95%% CI "
                          "%.4f-%.4f)" % (tag, len(H), v, exp["cramers_v"], lo, hi))

    obs = sharing_difference(H, G)
    rnd = random.Random(99)
    nperm = exp.get("nperm_verify", 3000)
    ge = 0
    Gp = list(G)
    for _ in range(nperm):
        rnd.shuffle(Gp)
        if sharing_difference(H, Gp) >= obs - 1e-12:
            ge += 1
    p = (ge + 1) / (nperm + 1)
    good = (p < 0.01) == (exp["p_perm_sharing_unconditional"] < 0.01)
    (ok if good else bad)("%-6s sharing difference = %.4f, unconditional permutation "
                          "p = %.2g over %d permutations (reported %.2g)"
                          % (tag, obs, p, nperm, exp["p_perm_sharing_unconditional"]))

# ==========================================================================
print("\n" + "=" * 74)
print("E. Gap-table headline counts, recomputed from gap_table.csv")
print("=" * 74)
gt = rows("gap_table.csv")
for kind, key in (("vertebrate host", "host"), ("vector", "vector")):
    sel = [r for r in gt if r["kind"] == kind]
    nseq = sum(1 for r in sel if r["status"].startswith("NO SEQUENCE"))
    for label, got, want in (
        ("%s combinations in the review" % key, len(sel),
         claims["gap"]["%s_combinations" % key]),
        ("%s combinations with no sequence" % key, nseq,
         claims["gap"]["%s_combinations_no_sequence" % key]),
    ):
        (ok if got == want else bad)("%-44s %4d (expected %d)" % (label, got, want))

no_grp = sum(1 for r in gt if r["kind"] == "vector" and int(r["n_groEL"] or 0) == 0)
(ok if no_grp == claims["gap"]["vector_combinations_no_groEL"] else bad)(
    "%-44s %4d (expected %d)" % ("vector combinations with no groEL", no_grp,
                                 claims["gap"]["vector_combinations_no_groEL"]))

# ==========================================================================
print("\n" + "=" * 74)
if FAIL:
    print("RESULT: %d CHECK(S) FAILED" % len(FAIL))
    for m in FAIL:
        print("   - %s" % m)
    sys.exit(1)
print("RESULT: all checks passed.")
if WARN:
    print("%d warning(s) -- the dataset may need re-harvesting:" % len(WARN))
    for m in WARN:
        print("   - %s" % m)
if NOTE:
    print("%d note(s) about records added to GenBank since the harvest:" % len(NOTE))
    for m in NOTE:
        print("   - %s" % m)
sys.exit(0)

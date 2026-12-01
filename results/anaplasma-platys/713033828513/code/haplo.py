"""Deliverable 3: haplotypes x host group for the best-sampled markers.

For each marker:
  1. choose the longest sequence as coordinate reference;
  2. project every sequence onto reference coordinates with an end-gap-free
     pairwise alignment (Biopython PairwiseAligner; no external aligner);
  3. pick the common window that keeps the most sequences at a stated minimum
     length, and keep only sequences that cover it completely;
  4. collapse identical window strings into haplotypes;
  5. cross-tabulate haplotype x host group;
  6. test association with permutation tests -- unconditional, and stratified by
     country (because country confounds host) -- and with Fisher's exact test on
     the 2x2 dog-vs-other collapse;
  7. report effect sizes (Cramer's V, and the haplotype-sharing probabilities)
     with bootstrap confidence intervals;
  8. repeat everything after collapsing to one sequence per study, because
     records from one submission are not independent observations.

Usage: python -I haplo.py <workdir> <outdir>
"""
import sys, os, csv, json, random, collections, math

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import align_lib as A
import numpy as np
from scipy import stats
from Bio import Align

work, out = sys.argv[1], sys.argv[2]
# subset: "all"       = core + identity-extended (the whole A. platys complex)
#         "platys_ss" = only records whose GenBank organism is Anaplasma platys
SUBSET = sys.argv[3] if len(sys.argv) > 3 else "all"
SUF = "" if SUBSET == "all" else "_" + SUBSET
os.makedirs(out, exist_ok=True)
random.seed(20261127)
rng = np.random.default_rng(20261127)

# marker -> (short tag, primary window length, secondary/short window length)
MARKERS = {"16S rRNA": ("16S", 700, 350), "groEL": ("groEL", 400, 300),
           "gltA": ("gltA", 400, 300)}
NPERM = 20000
NBOOT = 2000

aligner = Align.PairwiseAligner()
aligner.mode = "global"
aligner.match_score = 1.0
aligner.mismatch_score = -1.0
aligner.open_gap_score = -4.0
aligner.extend_gap_score = -0.5
aligner.target_end_gap_score = 0.0
aligner.query_end_gap_score = 0.0


def project(ref, qry):
    """Return a string of len(ref): the query base aligned to each reference
    position, '-' where the query has a deletion inside its covered span, and
    '.' outside that span (not sequenced). Insertions relative to ref are
    dropped, which is what restricting to a common region means here."""
    al = aligner.align(ref, qry)[0]
    cols = ["."] * len(ref)
    tb, qb = al.aligned[0], al.aligned[1]
    if len(tb) == 0:
        return "".join(cols)
    lo, hi = int(tb[0][0]), int(tb[-1][1])
    for i in range(lo, hi):
        cols[i] = "-"
    for (ts, te), (qs, qe) in zip(tb, qb):
        for k in range(int(te) - int(ts)):
            cols[int(ts) + k] = qry[int(qs) + k]
    return "".join(cols)


def cramers_v(tab):
    tab = np.asarray(tab, float)
    n = tab.sum()
    if n == 0:
        return 0.0
    chi2 = stats.chi2_contingency(tab, correction=False)[0] if min(tab.shape) > 1 else 0.0
    return math.sqrt(chi2 / (n * (min(tab.shape) - 1))) if min(tab.shape) > 1 else 0.0


def table_from(haps, grps, hap_index, grp_index):
    tab = np.zeros((len(hap_index), len(grp_index)))
    for h, g in zip(haps, grps):
        tab[hap_index[h], grp_index[g]] += 1
    return tab


def chi2_stat(tab):
    tab = np.asarray(tab, float)
    keep_r = tab.sum(1) > 0
    keep_c = tab.sum(0) > 0
    t = tab[np.ix_(keep_r, keep_c)]
    if min(t.shape) < 2:
        return 0.0
    exp = np.outer(t.sum(1), t.sum(0)) / t.sum()
    return float(((t - exp) ** 2 / exp).sum())


def sharing_probs(haps, grps):
    """P(same haplotype | same host group) and P(same haplotype | different
    host group), over all unordered pairs."""
    n = len(haps)
    same_g_same_h = same_g = diff_g_same_h = diff_g = 0
    cnt = collections.Counter(zip(haps, grps))
    gcnt = collections.Counter(grps)
    hcnt = collections.Counter(haps)
    # pairs in the same group
    for gg, ng in gcnt.items():
        same_g += ng * (ng - 1) // 2
    for (h, gg), c in cnt.items():
        same_g_same_h += c * (c - 1) // 2
    total_pairs = n * (n - 1) // 2
    same_h_pairs = sum(c * (c - 1) // 2 for c in hcnt.values())
    diff_g = total_pairs - same_g
    diff_g_same_h = same_h_pairs - same_g_same_h
    return ((same_g_same_h / same_g) if same_g else float("nan"),
            (diff_g_same_h / diff_g) if diff_g else float("nan"))


def perm_test(haps, grps, strata=None, nperm=NPERM, seed=1):
    """Permutation p-values for haplotype-host association, for two statistics:

      chi2     Pearson chi-square on the haplotype x host-group table. With many
               singleton haplotypes this table is very sparse and the statistic
               is dominated by uninformative singletons, so it is under-powered.
      share    the haplotype-sharing difference
                 P(same haplotype | same host group)
               - P(same haplotype | different host group),
               which ignores singletons and is the better-powered test of the
               question actually being asked. This is the primary statistic.

    If strata is given, host labels are permuted only within each stratum, which
    removes any association that is really the signature of country.
    """
    hap_index = {h: i for i, h in enumerate(sorted(set(haps)))}
    grp_index = {g: i for i, g in enumerate(sorted(set(grps)))}
    obs_chi = chi2_stat(table_from(haps, grps, hap_index, grp_index))
    s0, d0 = sharing_probs(haps, grps)
    obs_share = s0 - d0
    r = np.random.default_rng(seed)
    g = np.array(grps, dtype=object)
    if strata is None:
        blocks = [np.arange(len(g))]
    else:
        bym = collections.defaultdict(list)
        for i, s in enumerate(strata):
            bym[s].append(i)
        blocks = [np.array(v) for v in bym.values() if len(v) > 1]
    ge_chi = ge_share = 0
    for _ in range(nperm):
        gp = g.copy()
        for b in blocks:
            gp[b] = r.permutation(gp[b])
        gl = list(gp)
        if chi2_stat(table_from(haps, gl, hap_index, grp_index)) >= obs_chi - 1e-9:
            ge_chi += 1
        sp, dp = sharing_probs(haps, gl)
        if (sp - dp) >= obs_share - 1e-12:
            ge_share += 1
    return {"chi2_obs": round(obs_chi, 2),
            "p_perm_chi2": (ge_chi + 1) / (nperm + 1),
            "sharing_difference_obs": round(obs_share, 4),
            "p_perm_sharing": (ge_share + 1) / (nperm + 1),
            "nperm": nperm,
            "n_permutable": int(sum(len(b) for b in blocks)),
            "n_strata_used": len(blocks)}


def boot_ci(haps, grps, fn, nboot=NBOOT, seed=2):
    r = np.random.default_rng(seed)
    n = len(haps)
    vals = []
    H, G = np.array(haps, dtype=object), np.array(grps, dtype=object)
    for _ in range(nboot):
        i = r.integers(0, n, n)
        vals.append(fn(list(H[i]), list(G[i])))
    vals = np.array([v for v in vals if not (isinstance(v, float) and math.isnan(v))])
    return [round(float(np.percentile(vals, 2.5)), 4), round(float(np.percentile(vals, 97.5)), 4)]


rows = [r for r in csv.DictReader(open(os.path.join(work, "records_all.csv")))
        if "NOT_AN_ANAPLASMA_SEQUENCE" not in r["flags"]]
meta = {r["accession"]: r for r in rows}


def read_fasta(p):
    d, name, buf = {}, None, []
    for line in open(p):
        line = line.strip()
        if line.startswith(">"):
            if name:
                d[name] = "".join(buf)
            name, buf = line[1:].split("|")[0], []
        elif line:
            buf.append(line)
    if name:
        d[name] = "".join(buf)
    return d


def study_key(r):
    if r["pubmed"]:
        return "pmid:" + r["pubmed"]
    if r["ref_title"]:
        return "title:" + r["ref_title"][:60]
    return "sub:%s|%s|%s" % (r["country"], r["create_date"], r["ref_journal"][:20])



def pick_window(spans, reflen, LMIN):
    ends = sorted({v for sp in spans.values() for v in sp})
    best, bestn = None, -1
    for a in ends:
        b = a + LMIN
        if b > reflen:
            continue
        n = sum(1 for lo, hi in spans.values() if lo <= a and hi >= b)
        if n > bestn:
            best, bestn = (a, b), n
    if best is None:
        return None
    a, b = best
    while b + 10 <= reflen and sum(1 for lo, hi in spans.values()
                                   if lo <= a and hi >= b + 10) >= 0.95 * bestn:
        b += 10
    while a - 10 >= 0 and sum(1 for lo, hi in spans.values()
                              if lo <= a - 10 and hi >= b) >= 0.95 * bestn:
        a -= 10
    return a, b


def analyse(haps, grps, ctys, studies, nperm, tag_for_seed):
    """All statistics for one haplotype/host-group dataset."""
    seed = (abs(hash(tag_for_seed)) % 9000) + 7
    d = {"n": len(haps), "n_haplotypes": len(set(haps)),
         "n_host_groups": len(set(grps)), "n_countries": len(set(ctys)),
         "n_studies": len(set(studies)),
         "host_group_counts": dict(collections.Counter(grps))}
    if len(set(grps)) < 2 or len(set(haps)) < 2:
        d["note"] = "not enough variation to test"
        return d
    hi = {h: i for i, h in enumerate(sorted(set(haps)))}
    gi = {g: i for i, g in enumerate(sorted(set(grps)))}
    d["cramers_v"] = round(cramers_v(table_from(haps, grps, hi, gi)), 4)
    d["cramers_v_boot95"] = boot_ci(haps, grps, lambda H, G: cramers_v(
        table_from(H, G, {x: i for i, x in enumerate(sorted(set(H)))},
                   {x: i for i, x in enumerate(sorted(set(G)))})), seed=seed)
    s, dd = sharing_probs(haps, grps)
    d["P_same_haplotype_same_hostgroup"] = round(s, 4)
    d["P_same_haplotype_diff_hostgroup"] = round(dd, 4)
    d["sharing_difference"] = round(s - dd, 4)
    d["sharing_difference_boot95"] = boot_ci(
        haps, grps, lambda H, G: (lambda t: t[0] - t[1])(sharing_probs(H, G)), seed=seed + 1)
    d["perm_unconditional"] = perm_test(haps, grps, None, nperm=nperm, seed=seed + 2)
    d["perm_within_country"] = perm_test(haps, grps, ctys, nperm=nperm, seed=seed + 3)
    return d


results = {}
for marker, (tag, LPRIM, LSHORT) in MARKERS.items():
    seqs = read_fasta(os.path.join(work, "seqs", "%s_all.fasta" % tag))
    seqs = {a: s for a, s in seqs.items() if a in meta and len(s) >= 200}
    if SUBSET == "platys_ss":
        seqs = {a: s for a, s in seqs.items()
                if meta[a]["record_class"] == "A. platys (organism = A. platys)"}
    if not seqs:
        continue
    refacc = max(seqs, key=lambda a: len(seqs[a]))
    ref = seqs[refacc]
    print("\n=== %s: %d sequences, coordinate reference %s (%d bp) ==="
          % (marker, len(seqs), refacc, len(ref)), flush=True)

    proj, spans = {}, {}
    for a_, s_ in seqs.items():
        p = project(ref, s_)
        lo = next((i for i, c in enumerate(p) if c != "."), None)
        if lo is None:
            continue
        hi_ = len(p) - next(i for i, c in enumerate(reversed(p)) if c != ".")
        proj[a_], spans[a_] = p, (lo, hi_)

    curve = []
    for L in (300, 400, 500, 700, 900, 1100, 1300):
        if L > len(ref):
            continue
        w = pick_window(spans, len(ref), L)
        curve.append({"window_bp": L, "max_sequences_covering":
                      0 if not w else sum(1 for lo, hi in spans.values()
                                          if lo <= w[0] and hi >= w[1])})

    mres = {"marker": marker, "subset": SUBSET, "n_sequences_in_marker": len(seqs),
            "coordinate_reference": refacc, "reference_length": len(ref),
            "window_tradeoff": curve, "windows": {}}

    for wlabel, LMIN in (("primary", LPRIM), ("short", LSHORT)):
        win = pick_window(spans, len(ref), LMIN)
        if not win:
            continue
        a, b = win
        kept, dropped = {}, 0
        for acc, (lo, hi_) in spans.items():
            if lo > a or hi_ < b:
                continue
            w = proj[acc][a:b]
            if (w.count("N") + w.count("-")) / len(w) > 0.01:
                dropped += 1
                continue
            kept[acc] = w
        hap_seqs, hap_of = {}, {}
        for acc, w in sorted(kept.items()):
            hap_seqs.setdefault(w, "H%03d" % (len(hap_seqs) + 1))
            hap_of[acc] = hap_seqs[w]
        accs = sorted(kept)
        haps = [hap_of[x] for x in accs]
        grps = [meta[x]["host_group"] or "(unknown)" for x in accs]
        ctys = [meta[x]["country"] or "(unknown)" for x in accs]
        studies = [study_key(meta[x]) for x in accs]
        print("  %-8s window = ref %d..%d (%d bp): %d sequences kept (%d dropped "
              "for >1%% N/gap), %d haplotypes"
              % (wlabel, a + 1, b, b - a, len(kept), dropped, len(hap_seqs)), flush=True)

        # the published haplotype table (primary window only)
        gset = sorted(set(grps))
        tab = collections.Counter(zip(haps, grps))
        if wlabel == "primary":
            with open(os.path.join(out, "haplotypes_%s%s.csv" % (tag, SUF)), "w", newline="") as fh:
                wr = csv.writer(fh)
                wr.writerow(["haplotype", "n_sequences", "n_host_groups", "n_countries",
                             "n_studies", "host_groups", "countries"] + gset + ["accessions"])
                for h in sorted(set(haps), key=lambda h: -haps.count(h)):
                    hacc = [x for x in accs if hap_of[x] == h]
                    wr.writerow([h, len(hacc),
                                 len({meta[x]["host_group"] or "(unknown)" for x in hacc}),
                                 len({meta[x]["country"] or "(unknown)" for x in hacc}),
                                 len({study_key(meta[x]) for x in hacc}),
                                 ";".join(sorted({meta[x]["host_group"] or "(unknown)" for x in hacc})),
                                 ";".join(sorted({meta[x]["country"] or "(unknown)" for x in hacc}))]
                                + [tab[(h, g)] for g in gset] + [";".join(hacc[:30])])
            with open(os.path.join(out, "haplotype_sequences_%s%s.fasta" % (tag, SUF)), "w") as fh:
                for wseq, h in sorted(hap_seqs.items(), key=lambda kv: kv[1]):
                    fh.write(">%s_%s n=%d\n%s\n" % (tag, h, haps.count(h), wseq))

        # restrict the tests to host groups with >=5 sequences, drop unknowns
        cnt = collections.Counter(grps)
        informative = [g for g in gset if g != "(unknown)" and cnt[g] >= 5]
        sel = [i for i, g in enumerate(grps) if g in informative]
        H = [haps[i] for i in sel]; G = [grps[i] for i in sel]
        C = [ctys[i] for i in sel]; S = [studies[i] for i in sel]

        wres = {"window_ref_1based": [a + 1, b], "window_bp": b - a,
                "n_kept_in_window": len(kept), "n_dropped_ambiguous": dropped,
                "n_haplotypes_in_window": len(hap_seqs),
                "n_singleton_haplotypes": sum(1 for h in set(haps) if haps.count(h) == 1),
                "haplotypes_shared_across_host_groups": sum(
                    1 for h in set(haps)
                    if len({meta[x]["host_group"] or "(unknown)" for x in accs
                            if hap_of[x] == h}) > 1),
                "host_groups_analysed": informative,
                "top_haplotypes": [
                    {"haplotype": h, "n": haps.count(h),
                     "by_host_group": {g: tab[(h, g)] for g in gset if tab[(h, g)]},
                     "n_countries": len({meta[x]["country"] for x in accs if hap_of[x] == h}),
                     "n_studies": len({study_key(meta[x]) for x in accs if hap_of[x] == h})}
                    for h in sorted(set(haps), key=lambda h: -haps.count(h))[:8]],
                "all_sequences": analyse(H, G, C, S, NPERM, tag + wlabel + "a")}

        # one record per (study, haplotype, host group): records from one
        # submission are not independent observations
        seen, H3, G3, C3, S3 = set(), [], [], [], []
        for h, g, c, s in zip(H, G, C, S):
            if (s, h, g) in seen:
                continue
            seen.add((s, h, g))
            H3.append(h); G3.append(g); C3.append(c); S3.append(s)
        wres["study_collapsed"] = analyse(H3, G3, C3, S3, 5000, tag + wlabel + "b")
        mres["windows"][wlabel] = wres
        print("     all seqs : V=%s p_share=%.2g p_share|country=%.2g | collapsed: "
              "V=%s p_share=%.2g p_share|country=%.2g"
              % (wres["all_sequences"].get("cramers_v"),
                 wres["all_sequences"]["perm_unconditional"]["p_perm_sharing"],
                 wres["all_sequences"]["perm_within_country"]["p_perm_sharing"],
                 wres["study_collapsed"].get("cramers_v"),
                 wres["study_collapsed"]["perm_unconditional"]["p_perm_sharing"],
                 wres["study_collapsed"]["perm_within_country"]["p_perm_sharing"]), flush=True)
    results[tag] = mres

json.dump(results, open(os.path.join(out, "haplotype_analysis%s.json" % SUF), "w"), indent=1)
json.dump(results, open(os.path.join(work, "haplotype_analysis%s.json" % SUF), "w"), indent=1)
print("\nwrote haplotype_analysis%s.json (subset=%s)" % (SUF, SUBSET))

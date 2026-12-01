"""How much resolution does each marker have inside the A. platys complex, and
how different are the host-associated haplotypes from one another?

Reads the per-marker haplotype window sequences and the haplotype x host-group
table produced by haplo.py.

Usage: python -I resolution.py <workdir> <outdir>
"""
import sys, os, csv, json, itertools, collections

work, out = sys.argv[1], sys.argv[2]
SUF = ("" if len(sys.argv) < 4 or sys.argv[3] == "all" else "_" + sys.argv[3])
res = {}
for tag in ("16S", "groEL", "gltA"):
    fa = os.path.join(out, "haplotype_sequences_%s%s.fasta" % (tag, SUF))
    tb = os.path.join(out, "haplotypes_%s%s.csv" % (tag, SUF))
    if not (os.path.exists(fa) and os.path.exists(tb)):
        continue
    seqs, name, buf, n_of = {}, None, [], {}
    for line in open(fa):
        line = line.rstrip()
        if line.startswith(">"):
            if name:
                seqs[name] = "".join(buf)
            parts = line[1:].split()
            name = parts[0].split("_", 1)[1]
            n_of[name] = int(parts[1].split("=")[1])
            buf = []
        elif line:
            buf.append(line)
    if name:
        seqs[name] = "".join(buf)

    rows = list(csv.DictReader(open(tb)))
    groups = [c for c in rows[0].keys()
              if c not in ("haplotype", "n_sequences", "n_host_groups", "n_countries",
                           "n_studies", "host_groups", "countries", "accessions")]
    L = len(next(iter(seqs.values())))

    # segregating sites and nucleotide diversity, weighting each haplotype by
    # the number of records that carry it
    cols = [collections.Counter() for _ in range(L)]
    for h, s in seqs.items():
        w = n_of[h]
        for i, c in enumerate(s):
            cols[i][c] += w
    seg = sum(1 for c in cols if len([k for k, v in c.items() if v > 0 and k in "ACGT"]) > 1)
    ntot = sum(n_of.values())
    # mean pairwise difference per site, from per-column allele frequencies
    pi_sites = 0.0
    for c in cols:
        tot = sum(v for k, v in c.items() if k in "ACGT")
        if tot < 2:
            continue
        same = sum(v * (v - 1) for k, v in c.items() if k in "ACGT")
        pi_sites += 1 - same / (tot * (tot - 1))
    res[tag] = {
        "window_bp": L, "n_records": ntot, "n_haplotypes": len(seqs),
        "segregating_sites": seg,
        "segregating_sites_per_100bp": round(100.0 * seg / L, 2),
        "nucleotide_diversity_pi": round(pi_sites / L, 5),
        "haplotypes_per_100_records": round(100.0 * len(seqs) / ntot, 1),
    }

    # dominant haplotype per host group, and how many differences separate them
    dom = {}
    for g in groups:
        best, bn = None, 0
        for r in rows:
            v = int(r[g] or 0)
            if v > bn:
                best, bn = r["haplotype"], v
        if best and bn >= 5:
            dom[g] = (best, bn)
    res[tag]["dominant_haplotype_by_host_group"] = {
        g: {"haplotype": h, "n": n} for g, (h, n) in sorted(dom.items())}
    pw = {}
    for (g1, (h1, _)), (g2, (h2, _)) in itertools.combinations(sorted(dom.items()), 2):
        s1, s2 = seqs[h1], seqs[h2]
        d = sum(1 for a, b in zip(s1, s2) if a != b)
        pw["%s vs %s" % (g1, g2)] = {
            "haplotypes": "%s vs %s" % (h1, h2), "differences": d,
            "percent_identity": round(100.0 * (1 - d / L), 2)}
    res[tag]["dominant_haplotype_pairwise"] = pw

json.dump(res, open(os.path.join(out, "marker_resolution%s.json" % SUF), "w"), indent=1)
json.dump(res, open(os.path.join(work, "marker_resolution%s.json" % SUF), "w"), indent=1)
for tag, d in res.items():
    print("\n=== %s ===" % tag)
    for k in ("window_bp", "n_records", "n_haplotypes", "segregating_sites",
              "segregating_sites_per_100bp", "nucleotide_diversity_pi",
              "haplotypes_per_100_records"):
        print("  %-32s %s" % (k, d[k]))
    print("  dominant haplotype per host group:")
    for g, v in d["dominant_haplotype_by_host_group"].items():
        print("    %-16s %s (n=%d)" % (g, v["haplotype"], v["n"]))
    print("  differences between dominant haplotypes:")
    for k, v in d["dominant_haplotype_pairwise"].items():
        print("    %-34s %-14s %3d diffs  %.2f%% identity"
              % (k, v["haplotypes"], v["differences"], v["percent_identity"]))

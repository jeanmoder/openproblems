"""How much sequence divergence does the GenBank label "Anaplasma platys" span?

For each marker, take the records whose organism is Anaplasma platys, project
them onto the common window used by the haplotype analysis, and measure each
one's identity to the dominant canine haplotype. A species label should not span
double-digit divergence; where it does, the label cannot be taken at face value.

Usage: python -I label_spread.py <workdir> <outdir>
"""
import sys, os, csv, json, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

work, out = sys.argv[1], sys.argv[2]
rows = {r["accession"]: r for r in csv.DictReader(open(os.path.join(work, "records_all.csv")))}
res = {}
detail = []
for tag in ("16S", "groEL", "gltA"):
    fa = os.path.join(out, "haplotypes_%s_platys_ss.csv" % tag)
    seqf = os.path.join(out, "haplotype_sequences_%s_platys_ss.fasta" % tag)
    if not os.path.exists(fa):
        continue
    seqs, name, buf, n_of = {}, None, [], {}
    for line in open(seqf):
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
    tab = list(csv.DictReader(open(fa)))
    L = len(next(iter(seqs.values())))
    # the canine reference haplotype = the one carried by the most dog records
    dogcol = "dog" if "dog" in tab[0] else None
    ref_h = max(tab, key=lambda r: int(r.get(dogcol, 0) or 0))["haplotype"] if dogcol else tab[0]["haplotype"]
    ref = seqs[ref_h]
    hist = collections.Counter()
    nbelow95 = nbelow90 = 0
    worst = None
    for r in tab:
        h = r["haplotype"]
        d = sum(1 for a, b in zip(seqs[h], ref) if a != b)
        ident = 1 - d / L
        n = int(r["n_sequences"])
        hist[round(ident, 2)] += n
        if ident < 0.95:
            nbelow95 += n
        if ident < 0.90:
            nbelow90 += n
        if worst is None or ident < worst[1]:
            worst = (h, ident, r["host_groups"], r["countries"], r["accessions"].split(";")[:6])
        if ident < 0.97:
            detail.append({"marker": tag, "haplotype": h, "n_records": n,
                           "identity_to_canine_haplotype": round(ident, 4),
                           "differences": d, "window_bp": L,
                           "host_groups": r["host_groups"], "countries": r["countries"],
                           "example_accessions": ";".join(r["accessions"].split(";")[:8])})
    tot = sum(n_of.values())
    res[tag] = {
        "window_bp": L, "n_records_organism_is_A_platys": tot,
        "canine_reference_haplotype": ref_h,
        "n_below_95pct_identity_to_canine": nbelow95,
        "pct_below_95": round(100.0 * nbelow95 / tot, 1),
        "n_below_90pct_identity_to_canine": nbelow90,
        "min_identity_to_canine": round(worst[1], 4),
        "most_divergent_haplotype": {
            "haplotype": worst[0], "identity": round(worst[1], 4),
            "host_groups": worst[2], "countries": worst[3],
            "example_accessions": ";".join(worst[4])},
        "identity_histogram_weighted_by_records": dict(sorted(hist.items())),
    }

json.dump({"summary": res, "haplotypes_below_97pct": detail},
          open(os.path.join(out, "genbank_label_spread.json"), "w"), indent=1)
json.dump({"summary": res, "haplotypes_below_97pct": detail},
          open(os.path.join(work, "genbank_label_spread.json"), "w"), indent=1)
print(json.dumps(res, indent=1))
print("\n--- haplotypes labelled 'Anaplasma platys' but <97% identical to the canine haplotype ---")
for d in sorted(detail, key=lambda d: (d["marker"], d["identity_to_canine_haplotype"])):
    print(" %-6s %-5s n=%-3d id=%.3f (%d diffs/%d bp) hosts=%-22s countries=%-26s %s"
          % (d["marker"], d["haplotype"], d["n_records"], d["identity_to_canine_haplotype"],
             d["differences"], d["window_bp"], d["host_groups"][:22],
             d["countries"][:26], d["example_accessions"][:46]))

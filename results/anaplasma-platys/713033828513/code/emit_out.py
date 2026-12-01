"""Write the publishable artefacts into OUT: the accession-level metadata table,
the explicit mapping tables, and claims.json (the machine-checkable claims that
verify.py re-derives).

Usage: python -I emit_out.py <workdir> <outdir>
"""
import sys, os, csv, json, shutil, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mapping as M
import queries as Q
import review_positives as RP

work, out = sys.argv[1], sys.argv[2]

# ---- 1. the accession-level metadata table -------------------------------
src = os.path.join(work, "records_all.csv")
dst = os.path.join(out, "records_metadata.csv")
rows = list(csv.DictReader(open(src)))
DROP = {"gi"}
flds = [f for f in rows[0].keys() if f not in DROP]
with open(dst, "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=flds)
    w.writeheader()
    for r in rows:
        w.writerow({k: r[k] for k in flds})
print("records_metadata.csv: %d rows, %d columns" % (len(rows), len(flds)))

# ---- 2. the host mapping table -------------------------------------------
with open(os.path.join(out, "mapping_hosts.csv"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["rule_type", "genbank_text_or_pattern", "host_species", "host_group", "comment"])
    for k, (sp, grp) in sorted(M.HOST_EXACT.items()):
        w.writerow(["exact /host or /isolation_source text", k, sp, grp, ""])
    for name, pat, sp, grp in M.HOST_PATTERNS:
        w.writerow(["regex fallback (%s)" % name, pat, sp, grp,
                    "applied only when no exact match"])
    for k in sorted(M.HOST_NONINFORMATIVE):
        w.writerow(["non-informative text", k, "", "",
                    "treated as host not stated"])
    for k, v in sorted(M.TICK_CANON.items()):
        w.writerow(["tick species text", k, v, "tick",
                    "sample is a tick; species recorded in tick_species"])
    for a in M.NON_TICK_ARTHROPODS:
        w.writerow(["non-tick arthropod keyword", a, "", "other",
                    "mosquito / fly / flea / louse: counted as 'other', not 'tick'"])
    for p in M.NON_ANAPLASMA_ORG_PATTERNS:
        w.writerow(["organism is not an Anaplasma", p, "", "",
                    "record is the host's or vector's own gene; excluded from all counts"])

# ---- 3. the marker mapping table -----------------------------------------
with open(os.path.join(out, "mapping_markers.csv"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["marker", "matched_on_gene_qualifier", "matched_on_product_qualifier",
                "matched_on_definition", "priority"])
    for i, (label, g, p, d) in enumerate(M.MARKER_RULES, 1):
        w.writerow([label, " | ".join(g), " | ".join(p), " | ".join(d), i])
    w.writerow(["genome/multi-locus", "", "",
                "length >= %d bp and >= %d CDS features" % (M.GENOME_MIN_LEN, M.GENOME_MIN_CDS),
                "overrides all"])
    w.writerow(["unclassified", "", "", "no rule above matched", "last"])

# ---- 4. the review's reported positives, as transcribed ------------------
with open(os.path.join(out, "review_reported_positives.csv"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["kind", "review_label", "normalised", "country", "arthropod_origin",
                "review_table"])
    for label, grp, c in RP.HOSTS:
        w.writerow(["vertebrate host", label, grp, c, "", "Table 1"])
    for label, sp, c, origin in RP.VECTORS:
        w.writerow(["vector", label, sp, c, origin, "Table 2"])

# ---- 5. claims.json ------------------------------------------------------
hc = json.load(open(os.path.join(work, "harvest_counts.json")))
br = json.load(open(os.path.join(work, "build_report.json")))
ms = json.load(open(os.path.join(work, "maps_summary.json")))
hap_ss = json.load(open(os.path.join(work, "haplotype_analysis_platys_ss.json")))
hap_all = json.load(open(os.path.join(work, "haplotype_analysis.json")))
mr_ss = json.load(open(os.path.join(work, "marker_resolution_platys_ss.json")))

core = [r for r in rows if r["dataset"] == "core"]
claims = {
    "harvest_date": hc["harvest_utc"][:10],
    "harvest_utc": hc["harvest_utc"],
    "entrez_queries": {"Q1_platys_organism": Q.Q1,
                       "Q2_platys_like": Q.Q2,
                       "QUNION_harvest": Q.QUNION},
    "entrez_counts_at_harvest": {k: hc["queries"][k]["count"]
                                 for k in ("Q1_platys_organism", "Q2_platys_like",
                                           "QUNION_harvest")},
    "must_be_zero_queries": {
        '"Anaplasma platys"[Organism] AND "Homo sapiens"[Host]':
            "A. platys records with a human host",
        '"Anaplasma"[Organism] AND "Homo sapiens"[Host] AND platys[All Fields]':
            "Anaplasma records from humans mentioning platys",
    },
    "n_core_records": len(core),
    "n_all_records": len(rows),
    "n_non_anaplasma_excluded": sum(
        1 for r in rows if "NOT_AN_ANAPLASMA_SEQUENCE" in r["flags"]),
    "core_by_marker": dict(collections.Counter(r["marker_primary"] for r in core)),
    "core_by_host_group": dict(collections.Counter(
        r["host_group"] or "(unknown)" for r in core)),
    "gap": {
        "host_combinations": ms["gap"]["review_host_country_combinations"],
        "host_combinations_no_sequence": ms["gap"]["host_combinations_with_no_sequence"],
        "vector_combinations": ms["gap"]["review_vector_country_combinations"],
        "vector_combinations_no_sequence": ms["gap"]["vector_combinations_with_no_sequence"],
        "vector_combinations_no_groEL": ms["gap"]["vector_combinations_with_no_groEL"],
    },
}

# divergence + segregating-site claims, taken from the A. platys s.s. subset
DIV = {}
SEG = {}
for tag in ("16S", "groEL", "gltA"):
    d = mr_ss.get(tag)
    if not d:
        continue
    SEG[tag] = {"fasta": "haplotype_sequences_%s_platys_ss.fasta" % tag,
                "table": "haplotypes_%s_platys_ss.csv" % tag,
                "segregating_sites": d["segregating_sites"],
                "window_bp": d["window_bp"]}
    pw = d["dominant_haplotype_pairwise"].get("cattle vs dog")
    if pw:
        ha, hb = pw["haplotypes"].split(" vs ")
        DIV[tag] = {"fasta": "haplotype_sequences_%s_platys_ss.fasta" % tag,
                    "comparison": "cattle vs dog dominant haplotype",
                    "haplotype_a": ha, "haplotype_b": hb,
                    "differences": pw["differences"],
                    "percent_identity": pw["percent_identity"]}
claims["dominant_haplotype_divergence"] = DIV
claims["segregating_sites"] = SEG

# association claims, from the full-complex analysis (the published tables)
ASSOC = {}
for tag in ("16S", "groEL", "gltA"):
    w_ = hap_all.get(tag, {}).get("windows", {}).get("primary")
    if not w_:
        continue
    a = w_["all_sequences"]
    ASSOC[tag] = {
        "table": "haplotypes_%s.csv" % tag,
        "host_groups": a["host_group_counts"] and sorted(a["host_group_counts"].keys()),
        "cramers_v": a["cramers_v"],
        "cramers_v_boot95": a["cramers_v_boot95"],
        "sharing_difference": a["sharing_difference"],
        "p_perm_sharing_unconditional": a["perm_unconditional"]["p_perm_sharing"],
        "p_perm_sharing_within_country": a["perm_within_country"]["p_perm_sharing"],
        "nperm_verify": 3000,
    }
claims["association"] = ASSOC

json.dump(claims, open(os.path.join(out, "claims.json"), "w"), indent=1)
print("claims.json written")

# ---- 6. copy the small analysis JSONs ------------------------------------
for f in ("calibration.json", "screen_wild_summary.json", "16s_power.json",
          "harvest_counts.json", "build_report.json", "maps_summary.json",
          "parse_report.json", "screen_report.json"):
    p = os.path.join(work, f)
    if os.path.exists(p):
        shutil.copy(p, os.path.join(out, f))
print("copied analysis JSONs")

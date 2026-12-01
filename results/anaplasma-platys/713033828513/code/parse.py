"""Parse the harvested GBSeq XML into an accession-level metadata table + FASTA.

Usage: python -I parse.py <workdir>
Writes  <workdir>/records.csv      accession-level metadata (published to OUT)
        <workdir>/seqs/<marker>.fasta   sequences (stay in WORK only)
        <workdir>/parse_report.json
"""
import sys, os, glob, re, csv, json, collections
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mapping as M

work = sys.argv[1]
uids = json.load(open(os.path.join(work, "uids.json")))
set1, set2 = set(uids["Q1"]), set(uids["Q2"])

FIELDS = ["accession", "version", "gi", "organism", "record_class", "definition",
          "length", "mol_type", "marker_primary", "markers_all",
          "host_raw", "host_species", "host_group", "host_rule",
          "sample_type", "tick_species", "tick_host",
          "country", "geo_raw", "collection_date", "strain_isolate",
          "pubmed", "ref_title", "ref_journal", "create_date", "update_date",
          "flags"]


def qual_map(feat):
    d = collections.defaultdict(list)
    for q in feat.findall("./GBFeature_quals/GBQualifier"):
        d[q.findtext("GBQualifier_name")].append(q.findtext("GBQualifier_value") or "")
    return d


def assign_markers(genes, products, definition, length, ncds):
    found, firsts = [], []
    dn = M.norm(definition)
    for label, gpats, ppats, dpats in M.MARKER_RULES:
        hit = False
        for g in genes:
            if any(re.search(p, M.norm(g)) for p in gpats):
                hit = True
        for pr in products:
            if any(re.search(p, M.norm(pr)) for p in ppats):
                hit = True
        if not hit and not genes and not products:
            if any(re.search(p, dn) for p in dpats):
                hit = True
        if not hit and any(re.search(p, dn) for p in dpats):
            hit = True
        if hit:
            found.append(label)
    if length >= M.GENOME_MIN_LEN and ncds >= M.GENOME_MIN_CDS:
        return "genome/multi-locus", sorted(set(found)) or ["genome/multi-locus"]
    if not found:
        return "unclassified", []
    # prefer a real Anaplasma marker over an arthropod barcode
    real = [f for f in found if not f.startswith("COI")]
    primary = (real or found)[0]
    return primary, found


def classify_host(host_raw, isosrc, organism, definition, note):
    """-> (host_species, host_group, rule, sample_type, tick_species, tick_host, flags)"""
    flags = []
    hr, iso = M.norm(host_raw), M.norm(isosrc)

    def is_tick(s):
        return (any(g in s for g in M.TICK_GENERA) or
                any(re.search(r"\b%s\b" % w, s) for w in M.TICK_WORDS))

    def tick_name(s):
        if s in M.TICK_CANON:
            return M.TICK_CANON[s]
        for k, v in M.TICK_CANON.items():
            if k in s and len(k) > 6:
                return v
        m = re.search(r"\b(rhipi[cs]ephalus|rhipcephalus|boophilus|haemaphysalis|hyalomma|"
                      r"ixodes|amblyomma|dermacentor|anocenter)\s+([a-z]+)", s)
        if m:
            gen = {"rhipisephalus": "Rhipicephalus", "rhipcephalus": "Rhipicephalus",
                   "boophilus": "Rhipicephalus"}.get(m.group(1), m.group(1).capitalize())
            return "%s %s" % (gen, m.group(2))
        return "tick, species not stated"

    def vert(s):
        if s in M.HOST_EXACT:
            return M.HOST_EXACT[s] + ("host_exact",)
        if s in M.HOST_NONINFORMATIVE:
            return None
        for name, pat, sp, grp in M.HOST_PATTERNS:
            if re.search(pat, s):
                return (sp, grp, name)
        return None

    # organism names of the form Anaplasma sp. (ex Felis catus 'Name')
    mo = re.search(r"\(ex ([A-Z][a-z]+ [a-z]+)", organism or "")
    org_host = M.norm(mo.group(1)) if mo else ""

    # --- is the sequenced material a tick? --------------------------------
    tick_src = ""
    if is_tick(iso):
        tick_src = iso
    elif is_tick(hr):
        tick_src = hr
    elif re.search(r"\btick\b", M.norm(note)) and not hr and not iso:
        tick_src = M.norm(note)

    if tick_src:
        tsp = tick_name(tick_src)
        if tsp == "Rhipicephalus sanguineus s.l." and "dog tick" in tick_src:
            flags.append("tick_species_inferred_from_common_name")
        # what did the tick feed on?
        th = ""
        m = re.search(r"(?:infesting|from|on|ex)\s+([a-z][a-z .']+)", tick_src)
        if m:
            v = vert(M.norm(m.group(1)))
            if v:
                th = v[1]
        if not th:
            # the other field may name the vertebrate
            other = hr if tick_src == iso else iso
            v = vert(M.norm(other))
            if v and v[1] != "tick":
                th = v[1]
        return ("", "tick", "tick_sample", "tick", tsp, th, flags)

    # --- non-tick arthropod ----------------------------------------------
    for a in M.NON_TICK_ARTHROPODS:
        if a in hr or a in iso:
            v = vert(hr) or vert(iso)
            sp = v[0] if v else (host_raw or isosrc)
            return (sp, "other", "non_tick_arthropod", "arthropod (not tick)", "", "", flags)

    # --- vertebrate host --------------------------------------------------
    for cand, src in ((hr, "host"), (org_host, "organism_ex"), (iso, "isolation_source"),
                      (M.norm(definition), "definition"), (M.norm(note), "note")):
        if not cand:
            continue
        v = vert(cand)
        if v:
            st = "blood" if re.search(r"blood|blod", iso or hr) else (
                 "tissue" if re.search(r"spleen|lesion", iso) else "unspecified")
            rule = v[2] if src == "host" else "%s_via_%s" % (v[2], src)
            if src in ("definition", "note"):
                flags.append("host_inferred_from_free_text")
            return (v[0], v[1], rule, st, "", "", flags)

    flags.append("host_not_stated")
    return ("", "", "none", "unspecified", "", "", flags)


rows, seqs = [], {}
nonana = 0
for p in sorted(glob.glob(os.path.join(work, "raw_gb", "union_*.xml"))):
    for s in ET.parse(p).getroot().findall("GBSeq"):
        acc = s.findtext("GBSeq_primary-accession") or ""
        ver = s.findtext("GBSeq_accession-version") or ""
        org = s.findtext("GBSeq_organism") or ""
        dfn = s.findtext("GBSeq_definition") or ""
        length = int(s.findtext("GBSeq_length") or 0)
        gi = ""
        for o in s.findall("./GBSeq_other-seqids/GBSeqid"):
            if (o.text or "").startswith("gi|"):
                gi = o.text.split("|")[1]
        genes, products, ncds = [], [], 0
        src = {}
        for f in s.findall("./GBSeq_feature-table/GBFeature"):
            key = f.findtext("GBFeature_key")
            q = qual_map(f)
            if key == "source":
                src = q
            if key == "CDS":
                ncds += 1
            genes += q.get("gene", [])
            products += q.get("product", [])
        host_raw = (src.get("host") or [""])[0]
        isosrc = (src.get("isolation_source") or [""])[0]
        note = " ; ".join(src.get("note", []))
        geo_raw = (src.get("geo_loc_name") or src.get("country") or [""])[0]
        country = re.split(r"\s*[:,]\s*", geo_raw)[0].strip() if geo_raw else ""
        coll = (src.get("collection_date") or [""])[0]
        strain = (src.get("strain") or src.get("isolate") or src.get("clone") or [""])[0]
        mol = (src.get("mol_type") or [""])[0]

        pubmed, rtitle, rjournal = "", "", ""
        for r in s.findall("./GBSeq_references/GBReference"):
            pm = r.findtext("GBReference_pubmed")
            if pm and not pubmed:
                pubmed, rtitle, rjournal = pm, r.findtext("GBReference_title") or "", r.findtext("GBReference_journal") or ""
        if not rtitle:
            r0 = s.find("./GBSeq_references/GBReference")
            if r0 is not None:
                rtitle = r0.findtext("GBReference_title") or ""
                rjournal = r0.findtext("GBReference_journal") or ""

        flags = []
        on = M.norm(org)
        is_non_ana = any(pat in on for pat in M.NON_ANAPLASMA_ORG_PATTERNS)
        if is_non_ana:
            flags.append("NOT_AN_ANAPLASMA_SEQUENCE(host_or_vector_own_gene)")
            nonana += 1
        if on == "anaplasma platys":
            rclass = "A. platys (organism = A. platys)"
        elif "cf. platys" in on:
            rclass = "A. cf. platys"
        elif is_non_ana:
            rclass = "non-Anaplasma (excluded)"
        elif gi in set2 or re.search(r"platys[- ]like", M.norm(dfn) + " " + M.norm(strain) + " " + M.norm(note)):
            rclass = "A. platys-like (other organism name)"
        else:
            rclass = "other Anaplasma matched by platys-like query"

        marker, markers = assign_markers(genes, products, dfn, length, ncds)
        hsp, hgrp, hrule, stype, tsp, thost, hflags = classify_host(host_raw, isosrc, org, dfn, note)
        flags += hflags
        if not country:
            flags.append("country_not_stated")

        rows.append(dict(accession=acc, version=ver, gi=gi, organism=org,
                         record_class=rclass, definition=dfn, length=length,
                         mol_type=mol, marker_primary=marker,
                         markers_all=";".join(markers), host_raw=host_raw or isosrc,
                         host_species=hsp, host_group=hgrp, host_rule=hrule,
                         sample_type=stype, tick_species=tsp, tick_host=thost,
                         country=country, geo_raw=geo_raw, collection_date=coll,
                         strain_isolate=strain, pubmed=pubmed, ref_title=rtitle,
                         ref_journal=rjournal,
                         create_date=s.findtext("GBSeq_create-date") or "",
                         update_date=s.findtext("GBSeq_update-date") or "",
                         flags=";".join(flags)))
        sq = (s.findtext("GBSeq_sequence") or "").upper()
        if sq:
            seqs[acc] = sq

rows.sort(key=lambda r: r["accession"])
with open(os.path.join(work, "records.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=FIELDS)
    w.writeheader()
    w.writerows(rows)

sd = os.path.join(work, "seqs")
os.makedirs(sd, exist_ok=True)
bym = collections.defaultdict(list)
for r in rows:
    if r["accession"] in seqs:
        bym[r["marker_primary"]].append(r["accession"])
for mk, accs in bym.items():
    safe = re.sub(r"[^A-Za-z0-9]+", "_", mk)
    with open(os.path.join(sd, safe + ".fasta"), "w") as fh:
        for a in accs:
            fh.write(">%s\n%s\n" % (a, seqs[a]))

rep = {
    "n_records": len(rows),
    "n_with_sequence": len(seqs),
    "n_non_anaplasma_excluded": nonana,
    "by_record_class": dict(collections.Counter(r["record_class"] for r in rows)),
    "by_marker_primary": dict(collections.Counter(r["marker_primary"] for r in rows)),
    "by_host_group": dict(collections.Counter(r["host_group"] or "(unknown)" for r in rows)),
    "n_country_stated": sum(1 for r in rows if r["country"]),
    "n_host_stated": sum(1 for r in rows if r["host_group"]),
    "n_pubmed": sum(1 for r in rows if r["pubmed"]),
    "n_collection_date": sum(1 for r in rows if r["collection_date"]),
}
json.dump(rep, open(os.path.join(work, "parse_report.json"), "w"), indent=1)
print(json.dumps(rep, indent=1))

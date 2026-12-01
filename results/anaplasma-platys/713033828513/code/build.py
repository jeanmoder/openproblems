"""Build the final accession-level table (core + identity-extended) and the
per-marker FASTA files.

core      = Q1 ("Anaplasma platys"[Organism]) U Q2 (described as A. platys-like)
extended  = core + records from the Q5 marker pools whose best identity to the
            A. platys reference panel exceeds the highest identity reached by any
            validly named non-platys Anaplasma species for that marker
            (thresholds in calibration.json), + the Q4 accessions the review
            itself cites.

Usage: python -I build.py <workdir>
"""
import sys, os, glob, csv, json, collections
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parse_lib as P
import align_lib as A

work = sys.argv[1]
uids = json.load(open(os.path.join(work, "uids.json")))
q2_gis = set(uids["Q2"])
cal = json.load(open(os.path.join(work, "calibration.json")))
h2 = json.load(open(os.path.join(work, "harvest2_meta.json")))
review_accs = set(h2["Q4_review_accessions"])

THRESH = {mk: cal[mk]["highest_named_outgroup"]["identity"] for mk in cal}
print("identity thresholds (strictly greater than):", THRESH)

rows, seqs = {}, {}
# ---- core -----------------------------------------------------------------
for p in sorted(glob.glob(os.path.join(work, "raw_gb", "union_*.xml"))):
    for s in ET.parse(p).getroot().findall("GBSeq"):
        r, sq = P.row_from_gbseq(s, q2_gis)
        r["dataset"] = "core"
        r["entry_route"] = "Q1_organism" if r["gi"] not in q2_gis else "Q2_platys_like"
        if r["gi"] in q2_gis and r["record_class"] == "A. platys (organism = A. platys)":
            r["entry_route"] = "Q1+Q2"
        r["identity_to_A_platys"] = ""
        rows[r["accession"]] = r
        if sq:
            seqs[r["accession"]] = sq
ncore = len(rows)

# ---- extended: identity-screened --------------------------------------------
keep = {}
for mk in ("16S", "groEL", "gltA"):
    th = THRESH[mk]
    for x in csv.DictReader(open(os.path.join(work, "screen_%s.csv" % mk))):
        if float(x["identity_to_A_platys"]) > th:
            keep[x["accession"]] = (mk, float(x["identity_to_A_platys"]))
print("identity screen keeps %d records above the named-outgroup ceiling" % len(keep))

added_id, added_rev = 0, 0
for p in sorted(glob.glob(os.path.join(work, "raw_gb2", "*.xml"))):
    for s in ET.parse(p).getroot().findall("GBSeq"):
        acc = s.findtext("GBSeq_primary-accession") or ""
        if acc in rows:
            continue
        reason = None
        if acc in keep:
            reason = "identity_screen"
        elif acc in review_accs:
            reason = "cited_by_review"
        if not reason:
            continue
        r, sq = P.row_from_gbseq(s, q2_gis)
        r["dataset"] = "extended"
        r["entry_route"] = reason
        r["identity_to_A_platys"] = ("%.5f" % keep[acc][1]) if acc in keep else ""
        if r["record_class"] not in ("A. platys (organism = A. platys)", "A. cf. platys"):
            r["record_class"] = ("A. platys-like by identity (organism: %s)" % r["organism"]
                                 if reason == "identity_screen"
                                 else "cited as A. platys/-like by the review (organism: %s)" % r["organism"])
        rows[acc] = r
        if sq:
            seqs[acc] = sq
        added_id += reason == "identity_screen"
        added_rev += reason == "cited_by_review"
print("extended adds %d by identity, %d review-cited only" % (added_id, added_rev))

FIELDS = (["accession", "version", "dataset", "entry_route", "identity_to_A_platys"]
          + [f for f in P.FIELDS if f != "accession" and f != "version"])
out = sorted(rows.values(), key=lambda r: r["accession"])
with open(os.path.join(work, "records_all.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=FIELDS)
    w.writeheader()
    w.writerows(out)

sd = os.path.join(work, "seqs")
os.makedirs(sd, exist_ok=True)
MK = {"16S rRNA": "16S", "groEL": "groEL", "gltA": "gltA"}
for mk, tag in MK.items():
    with open(os.path.join(sd, "%s_all.fasta" % tag), "w") as fh:
        for r in out:
            if r["marker_primary"] == mk and r["accession"] in seqs:
                fh.write(">%s|%s|%s|%s\n%s\n" % (r["accession"], r["dataset"],
                         r["host_group"] or "unknown", r["country"] or "unknown",
                         A.clean(seqs[r["accession"]])))

rep = {"n_core": ncore, "n_extended_total": len(out),
       "n_added_identity": added_id, "n_added_review_cited": added_rev,
       "identity_thresholds": THRESH,
       "by_dataset": dict(collections.Counter(r["dataset"] for r in out)),
       "by_record_class": dict(collections.Counter(r["record_class"][:60] for r in out)),
       "by_marker": dict(collections.Counter(r["marker_primary"] for r in out)),
       "by_host_group": dict(collections.Counter(r["host_group"] or "(unknown)" for r in out)),
       "core_by_marker": dict(collections.Counter(r["marker_primary"] for r in out if r["dataset"] == "core")),
       "core_by_host_group": dict(collections.Counter(r["host_group"] or "(unknown)" for r in out if r["dataset"] == "core")),
       "n_with_sequence": len(seqs)}
json.dump(rep, open(os.path.join(work, "build_report.json"), "w"), indent=1)
print(json.dumps(rep, indent=1))

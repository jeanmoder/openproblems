"""How much 16S discriminating power does a short amplicon have?

(a) Describe the human-derived Anaplasma 16S records that are ~100% identical to
    A. platys over their sequenced length.
(b) Align a full-length A. platys 16S to a full-length A. phagocytophilum 16S
    and show where the diagnostic sites are, so it is clear why a short amplicon
    cannot tell them apart.

Usage: python -I probe_16s_power.py <workdir>
"""
import sys, os, glob, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eutils
import align_lib as A
import xml.etree.ElementTree as ET

work = sys.argv[1]
ACC = ["MW547477", "MW547478", "MW547480", "OR945157", "OR945155", "OR945161"]
ids, _ = eutils.esearch_ids("nuccore", " OR ".join("%s[Accession]" % a for a in ACC))
print("=== human-derived Anaplasma 16S records ~100%% identical to A. platys ===")
for blk in eutils.efetch("nuccore", ids, "gb", "xml", chunk=50):
    for s in ET.fromstring(blk).findall("GBSeq"):
        src = {}
        for f in s.findall("./GBSeq_feature-table/GBFeature"):
            if f.findtext("GBFeature_key") == "source":
                for g in f.findall("./GBFeature_quals/GBQualifier"):
                    src.setdefault(g.findtext("GBQualifier_name"), []).append(g.findtext("GBQualifier_value"))
        ref = s.find("./GBSeq_references/GBReference")
        print("\n %s  len=%s  org=%s" % (s.findtext("GBSeq_primary-accession"),
                                         s.findtext("GBSeq_length"), s.findtext("GBSeq_organism")))
        print("   def: %s" % s.findtext("GBSeq_definition"))
        print("   geo=%s  host=%s  isolation=%s" % (
            (src.get("geo_loc_name") or src.get("country") or ["-"])[0],
            (src.get("host") or ["-"])[0], (src.get("isolation_source") or ["-"])[0]))
        if ref is not None:
            print("   ref: %s | %s | pubmed=%s" % (ref.findtext("GBReference_title"),
                                                   ref.findtext("GBReference_journal"),
                                                   ref.findtext("GBReference_pubmed")))

# (b) full-length A. platys vs A. phagocytophilum 16S
plat = None
for p in sorted(glob.glob(os.path.join(work, "raw_gb", "union_*.xml"))):
    for s in ET.parse(p).getroot().findall("GBSeq"):
        if s.findtext("GBSeq_primary-accession") == "LC269820":
            plat = A.clean(s.findtext("GBSeq_sequence") or "")
ids2, _ = eutils.esearch_ids("nuccore", '"Anaplasma phagocytophilum"[Organism] AND '
                                        '1400:1600[SLEN] AND "16S ribosomal RNA"[Title] '
                                        'AND "complete sequence"[Title]')
if not ids2:
    ids2, _ = eutils.esearch_ids("nuccore", '"Anaplasma phagocytophilum"[Organism] AND '
                                            '1450:1600[SLEN] AND 16S[Title]')
ids2 = ids2[:1]
phago = None
for blk in eutils.efetch("nuccore", ids2, "gb", "xml"):
    for s in ET.fromstring(blk).findall("GBSeq"):
        phago = A.clean(s.findtext("GBSeq_sequence") or "")
        pacc = s.findtext("GBSeq_primary-accession")
print("\n=== A. platys LC269820 (%d bp) vs A. phagocytophilum %s (%d bp) 16S ==="
      % (len(plat), pacc, len(phago)))

from Bio import Align
al = Align.PairwiseAligner()
al.mode = "global"
al.match_score = 1.0
al.mismatch_score = -1.0
al.open_gap_score = -4.0
al.extend_gap_score = -0.5
al.target_end_gap_score = 0.0
al.query_end_gap_score = 0.0
a0 = al.align(plat, phago)[0]
t, q = str(a0[0]), str(a0[1])
diffs = [i for i, (x, y) in enumerate(zip(t, q)) if x != y and x != "-" and y != "-"]
gaps = sum(1 for x, y in zip(t, q) if (x == "-") != (y == "-"))
cols = len(t)
print("alignment columns %d, mismatches %d, indel columns %d, identity %.4f"
      % (cols, len(diffs), gaps, 1 - (len(diffs) + gaps) / cols))

# map alignment columns back to A. platys coordinates
plat_pos, col2plat = 0, {}
for i, x in enumerate(t):
    if x != "-":
        plat_pos += 1
    col2plat[i] = plat_pos
dpos = sorted({col2plat[i] for i in diffs})
print("diagnostic (mismatching) positions in A. platys 16S coordinates:")
print("  n=%d  first=%s last=%s" % (len(dpos), dpos[:1], dpos[-1:]))
print(" ", dpos)

# how many fall in the short-amplicon windows the human records cover?
for (lo, hi), label in [((216, 1055), "this study's 16S primary window"),
                        ((193, 542), "this study's 16S short window")]:
    n = sum(1 for p_ in dpos if lo <= p_ <= hi)
    print("  %-34s ref %d..%d (%d bp): %d of %d diagnostic sites (%.0f%%)"
          % (label, lo, hi, hi - lo, n, len(dpos), 100.0 * n / len(dpos)))

# sliding 400 bp windows: how many contain zero diagnostic sites?
W = 400
zero = [a for a in range(1, len(plat) - W + 2)
        if not any(a <= p_ < a + W for p_ in dpos)]
print("  sliding %d-bp windows over the %d-bp gene: %d of %d contain NO site that "
      "separates A. platys from A. phagocytophilum" % (W, len(plat), len(zero), len(plat) - W + 1))
json.dump({"platys_ref": "LC269820", "phago_ref": pacc,
           "alignment_columns": cols, "mismatches": len(diffs),
           "indel_columns": gaps,
           "identity": round(1 - (len(diffs) + gaps) / cols, 4),
           "diagnostic_positions_platys_coords": dpos,
           "n_diagnostic": len(dpos),
           "windows_400bp_with_no_diagnostic_site": len(zero),
           "windows_400bp_total": len(plat) - W + 1},
          open(os.path.join(work, "16s_power.json"), "w"), indent=1)

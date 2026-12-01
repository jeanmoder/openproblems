import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eutils
import xml.etree.ElementTree as ET

for q in [
    '"Anaplasma platys"[Organism] AND "Homo sapiens"[Host]',
    '"Anaplasma platys"[Organism] AND human[All Fields]',
    '("Anaplasma platys-like"[All Fields]) AND "Homo sapiens"[Host]',
    '"Anaplasma"[Organism] AND "Homo sapiens"[Host]',
    '"Anaplasma"[Organism] AND "Homo sapiens"[Host] AND platys[All Fields]',
    '"Anaplasma platys"[Organism] AND Venezuela[All Fields]',
    '"Anaplasma platys"[Organism] AND "South Africa"[All Fields]',
]:
    c, _, _ = eutils.esearch_count("nuccore", q)
    print("%6d  %s" % (c, q))

ids, _ = eutils.esearch_ids("nuccore", '"Anaplasma platys"[Organism] AND human[All Fields]')
print("\nrecords matching A. platys + human:", ids)
if ids:
    for blk in eutils.efetch("nuccore", ids, "gb", "xml", chunk=50):
        for s in ET.fromstring(blk).findall("GBSeq"):
            src = {}
            for f in s.findall("./GBSeq_feature-table/GBFeature"):
                if f.findtext("GBFeature_key") == "source":
                    for g in f.findall("./GBFeature_quals/GBQualifier"):
                        src.setdefault(g.findtext("GBQualifier_name"), []).append(g.findtext("GBQualifier_value"))
            print(" %-10s %-26s host=%-26s geo=%-16s | %s" % (
                s.findtext("GBSeq_primary-accession"), s.findtext("GBSeq_organism"),
                (src.get("host") or [""])[0], (src.get("geo_loc_name") or src.get("country") or [""])[0],
                (s.findtext("GBSeq_definition") or "")[:60]))

# Which pubmed IDs correspond to the two human case reports?
for pm in ["23587334", "25266348"]:
    c, _, _ = eutils.esearch_count("nuccore", "%s[PMID]" % pm)
    print("nuccore records linked to PMID %s: %d" % (pm, c))

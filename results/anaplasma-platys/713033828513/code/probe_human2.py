import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eutils
import xml.etree.ElementTree as ET

for pm, label in [("23587334", "Maggi 2013 South African veterinarian"),
                  ("25266348", "Arraga-Alvarado 2014 two women, Venezuela")]:
    ids, _ = eutils.esearch_ids("nuccore", "%s[PMID]" % pm)
    print("\n=== PMID %s (%s): %d records ===" % (pm, label, len(ids)))
    for blk in eutils.efetch("nuccore", ids, "gb", "xml", chunk=50):
        for s in ET.fromstring(blk).findall("GBSeq"):
            src = {}
            for f in s.findall("./GBSeq_feature-table/GBFeature"):
                if f.findtext("GBFeature_key") == "source":
                    for g in f.findall("./GBFeature_quals/GBQualifier"):
                        src.setdefault(g.findtext("GBQualifier_name"), []).append(g.findtext("GBQualifier_value"))
            print("  %-10s | org=%-28s | len=%-5s | host=%-18s | geo=%-14s | %s" % (
                s.findtext("GBSeq_primary-accession"), s.findtext("GBSeq_organism"),
                s.findtext("GBSeq_length"),
                (src.get("host") or src.get("isolation_source") or [""])[0],
                (src.get("geo_loc_name") or src.get("country") or [""])[0],
                (s.findtext("GBSeq_definition") or "")[:62]))
            print("       source quals:", {k: v for k, v in src.items() if k not in ("db_xref",)})

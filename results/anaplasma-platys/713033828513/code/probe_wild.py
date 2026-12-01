import sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eutils
import xml.etree.ElementTree as ET

# Hosts the review reports positive but for which my harvest has no sequence.
HOSTS = ["Panthera leo", "Panthera pardus", "Equus quagga", "Phacochoerus africanus",
         "Loxodonta africana", "Crocuta crocuta", "Parahyaena brunnea",
         "Otocyon megalotis", "Tragelaphus strepsiceros", "Syncerus caffer",
         "Nanger granti", "Hippotragus niger", "Aepyceros melampus", "Homo sapiens"]
for h in HOSTS:
    for q in ['"Anaplasma"[Organism] AND "%s"[Host]' % h,
              '"Anaplasma"[Organism] AND "%s"[Host] AND (platys[All Fields] OR "platys-like"[All Fields])' % h]:
        c, _, _ = eutils.esearch_count("nuccore", q)
        print("%6d  %s" % (c, q))
    print()

# The Kruger wildlife study (Makgabo et al. 2023, ref 33) clone names
print("=== ST_KNP clones (Makgabo 2023 Kruger wildlife) ===")
ids, n = eutils.esearch_ids("nuccore", 'ST_KNP[All Fields]')
print("ST_KNP hits:", n)
if ids:
    hosts = collections.Counter()
    for blk in eutils.efetch("nuccore", ids, "gb", "xml", chunk=200):
        for s in ET.fromstring(blk).findall("GBSeq"):
            src = {}
            for f in s.findall("./GBSeq_feature-table/GBFeature"):
                if f.findtext("GBFeature_key") == "source":
                    for g in f.findall("./GBFeature_quals/GBQualifier"):
                        src.setdefault(g.findtext("GBQualifier_name"), []).append(g.findtext("GBQualifier_value"))
            hosts[((src.get("host") or [""])[0], s.findtext("GBSeq_organism"))] += 1
    for k, v in hosts.most_common():
        print("  %4d  host=%-28s org=%s" % (v, k[0], k[1]))

import sys, os, glob, collections
import xml.etree.ElementTree as ET

work = sys.argv[1]
qual = collections.Counter()
hosts = collections.Counter()
isosrc = collections.Counter()
ctry = collections.Counter()
orgs = collections.Counter()
genes = collections.Counter()
products = collections.Counter()
defs_sample = []
n = 0
for p in sorted(glob.glob(os.path.join(work, "raw_gb", "union_*.xml"))):
    root = ET.parse(p).getroot()
    for s in root.findall("GBSeq"):
        n += 1
        orgs[s.findtext("GBSeq_organism")] += 1
        if len(defs_sample) < 40:
            defs_sample.append((s.findtext("GBSeq_primary-accession"), s.findtext("GBSeq_definition")))
        for f in s.findall("./GBSeq_feature-table/GBFeature"):
            key = f.findtext("GBFeature_key")
            for q in f.findall("./GBFeature_quals/GBQualifier"):
                nm, vl = q.findtext("GBQualifier_name"), q.findtext("GBQualifier_value")
                qual[(key, nm)] += 1
                if key == "source":
                    if nm == "host": hosts[vl] += 1
                    elif nm == "isolation_source": isosrc[vl] += 1
                    elif nm in ("country", "geo_loc_name"): ctry[vl] += 1
                if nm == "gene": genes[vl] += 1
                if nm == "product": products[vl] += 1
print("records:", n)
print("\n=== organisms ==="); [print("%5d %s" % (c, k)) for k, c in orgs.most_common(30)]
print("\n=== source qualifiers ==="); [print("%5d %s/%s" % (c, k[0], k[1])) for k, c in qual.most_common(40)]
print("\n=== host (%d distinct) ===" % len(hosts)); [print("%5d %r" % (c, k)) for k, c in hosts.most_common(200)]
print("\n=== isolation_source (%d distinct) ===" % len(isosrc)); [print("%5d %r" % (c, k)) for k, c in isosrc.most_common(120)]
print("\n=== country (%d distinct) ===" % len(ctry)); [print("%5d %r" % (c, k)) for k, c in ctry.most_common(120)]
print("\n=== gene ==="); [print("%5d %r" % (c, k)) for k, c in genes.most_common(40)]
print("\n=== product ==="); [print("%5d %r" % (c, k)) for k, c in products.most_common(40)]
print("\n=== sample definitions ==="); [print(a, "|", d) for a, d in defs_sample[:25]]

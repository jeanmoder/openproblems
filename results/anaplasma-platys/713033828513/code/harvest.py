"""Harvest every GenBank nucleotide record for Anaplasma platys and for records
described as A. platys-like. Writes raw GBSeq XML chunks + a counts file into WORK.

Usage: python -I harvest.py <workdir>
"""
import sys, os, json, time, datetime

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eutils
import queries

work = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))
rawdir = os.path.join(work, "raw_gb")
os.makedirs(rawdir, exist_ok=True)

stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
counts = {"harvest_utc": stamp, "db": queries.DB, "queries": {}}
for name, q in queries.ALL:
    c, _, _ = eutils.esearch_count(queries.DB, q)
    counts["queries"][name] = {"query": q, "count": c}
    print("%-26s %6d" % (name, c), flush=True)

ids1, _ = eutils.esearch_ids(queries.DB, queries.Q1)
ids2, _ = eutils.esearch_ids(queries.DB, queries.Q2)
ids3, _ = eutils.esearch_ids(queries.DB, queries.Q3_CINENSIS)
set1, set2, set3 = set(ids1), set(ids2), set(ids3)
allids = sorted(set1 | set2, key=int)
counts["uids"] = {"Q1": len(set1), "Q2": len(set2), "union": len(allids),
                  "Q1_only": len(set1 - set2), "Q2_only": len(set2 - set1),
                  "both": len(set1 & set2), "Q3_cinensis": len(set3)}
print(json.dumps(counts["uids"], indent=1), flush=True)

json.dump({"Q1": sorted(set1, key=int), "Q2": sorted(set2, key=int),
           "Q3": sorted(set3, key=int)},
          open(os.path.join(work, "uids.json"), "w"))
json.dump(counts, open(os.path.join(work, "harvest_counts.json"), "w"), indent=1)

# Fetch GBSeq XML for the union plus the sensitivity set (kept in separate files).
def fetch(ids, tag):
    n = 0
    for i, blk in enumerate(eutils.efetch(queries.DB, ids, "gb", "xml", chunk=150)):
        p = os.path.join(rawdir, "%s_%03d.xml" % (tag, i))
        open(p, "wb").write(blk)
        n += len(blk)
        print("  wrote %s (%d bytes)" % (os.path.basename(p), len(blk)), flush=True)
    return n

t0 = time.time()
b1 = fetch(allids, "union")
b3 = fetch(sorted(set3, key=int), "cinensis")
print("fetched %.1f MB in %.0f s" % ((b1 + b3) / 1e6, time.time() - t0))

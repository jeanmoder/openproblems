"""Q6: every Anaplasma nucleotide record whose /host is one of the vertebrate
hosts the review reports positive for A. platys / A. platys-like but for which
the A. platys label is absent from GenBank -- the African wildlife hosts and
humans -- so they can be put through the same identity screen.

Usage: python -I harvest3.py <workdir>
"""
import sys, os, json, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eutils

work = sys.argv[1]
rawdir = os.path.join(work, "raw_gb3")
os.makedirs(rawdir, exist_ok=True)

HOSTS = ["Panthera leo", "Panthera pardus", "Equus quagga", "Phacochoerus africanus",
         "Loxodonta africana", "Crocuta crocuta", "Parahyaena brunnea",
         "Otocyon megalotis", "Tragelaphus strepsiceros", "Syncerus caffer",
         "Nanger granti", "Hippotragus niger", "Aepyceros melampus",
         "Homo sapiens", "Vulpes", "Canis mesomelas", "Lycaon pictus"]
MARKERQ = '(16S[Title] OR groEL[Title] OR gltA[Title])'

meta = {"harvest_utc": datetime.datetime.now(datetime.timezone.utc)
        .strftime("%Y-%m-%dT%H:%M:%SZ"), "queries": {}, "counts": {}}
allids = set()
for h in HOSTS:
    q = '"Anaplasma"[Organism] AND "%s"[Host] AND %s AND 350:2000[SLEN]' % (h, MARKERQ)
    ids, n = eutils.esearch_ids("nuccore", q)
    meta["queries"][h] = q
    meta["counts"][h] = n
    allids |= set(ids)
    print("%-26s %5d" % (h, n), flush=True)
ids = sorted(allids, key=int)
meta["counts"]["_union_unique"] = len(ids)
print("union:", len(ids))
tot = 0
for i, blk in enumerate(eutils.efetch("nuccore", ids, "gb", "xml", chunk=200)):
    open(os.path.join(rawdir, "q6_%03d.xml" % i), "wb").write(blk)
    tot += len(blk)
print("%.1f MB" % (tot / 1e6))
json.dump(meta, open(os.path.join(work, "harvest3_meta.json"), "w"), indent=1)

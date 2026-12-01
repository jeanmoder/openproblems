"""Second harvest: (Q4) the accessions the review itself names in its text, and
(Q5) a marker-restricted pool of non-A.-platys Anaplasma records to be screened
by sequence identity against A. platys references.

Rationale: the review selected its sequences by BLAST "at least 99% identity with
A. platys". Many of the records it used are filed in GenBank under
"uncultured Anaplasma sp.", "Anaplasma sp." or Candidatus names, so no
organism-level Entrez query finds them. Q5 mechanises the review's own criterion.

Usage: python -I harvest2.py <workdir>
"""
import sys, os, json, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eutils

work = sys.argv[1]
rawdir = os.path.join(work, "raw_gb2")
os.makedirs(rawdir, exist_ok=True)

# ---- Q4: every accession named in the review's Results/Discussion text -------
# (transcribed from PMC13020140 sections "Phylogenetic relatedness in the 16S
#  rRNA gene" and the Discussion; ranges expanded)
REVIEW_ACCS = """
KX792089 EF139459 OK560286 EU439943 KT982643 MK814420 MK814421 JQ396431 MK814419
MK814416 MK814414 MK814417 MK814418 LC269822 LC269820 LC269821 MN630835 MN630834
KY114935 KY594914 AF303467 AF536828 AY530806 MK138362
KP006397 KP006398 KP006399 KP006400 KP006401 KP006402 KP006404 KP006405
OQ348130 OQ348131 OQ909471 MF289477 OQ909458 OQ909468
KU585997 KU586006 KU586031 KU586051 MH762079 PQ482491
""".split()

Q5_POOL = {
    "16S": '("Anaplasma"[Organism] NOT "Anaplasma platys"[Organism]) '
           'AND 1000:2000[SLEN] AND 16S[Title]',
    "groEL": '("Anaplasma"[Organism] NOT "Anaplasma platys"[Organism]) '
             'AND 400:2000[SLEN] AND groEL[Title]',
    "gltA": '("Anaplasma"[Organism] NOT "Anaplasma platys"[Organism]) '
            'AND 400:2000[SLEN] AND gltA[Title]',
}

meta = {"harvest_utc": datetime.datetime.now(datetime.timezone.utc)
        .strftime("%Y-%m-%dT%H:%M:%SZ"),
        "Q4_review_accessions": REVIEW_ACCS, "Q5_pool_queries": Q5_POOL, "counts": {}}

q4 = " OR ".join("%s[Accession]" % a for a in REVIEW_ACCS)
ids4, _ = eutils.esearch_ids("nuccore", q4)
meta["counts"]["Q4_named"] = len(REVIEW_ACCS)
meta["counts"]["Q4_found"] = len(ids4)
print("Q4: %d accessions named in the review, %d found in nuccore" % (len(REVIEW_ACCS), len(ids4)))
for i, blk in enumerate(eutils.efetch("nuccore", ids4, "gb", "xml", chunk=150)):
    open(os.path.join(rawdir, "q4_%03d.xml" % i), "wb").write(blk)

for tag, q in Q5_POOL.items():
    ids, _ = eutils.esearch_ids("nuccore", q)
    meta["counts"]["Q5_" + tag] = len(ids)
    print("Q5 %s: %d records" % (tag, len(ids)), flush=True)
    tot = 0
    for i, blk in enumerate(eutils.efetch("nuccore", ids, "gb", "xml", chunk=200)):
        open(os.path.join(rawdir, "q5_%s_%03d.xml" % (tag, i)), "wb").write(blk)
        tot += len(blk)
    print("   %.1f MB" % (tot / 1e6), flush=True)

json.dump(meta, open(os.path.join(work, "harvest2_meta.json"), "w"), indent=1)

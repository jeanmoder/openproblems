import sys, os, csv, collections, json
work = sys.argv[1]
rows = list(csv.DictReader(open(os.path.join(work, "records.csv"))))
print("rows", len(rows))

print("\n--- unclassified marker (22) ---")
for r in rows:
    if r["marker_primary"] == "unclassified":
        print(" ", r["accession"], r["length"], "|", r["definition"][:95])

print("\n--- host_rule tallies ---")
for k, c in collections.Counter(r["host_rule"] for r in rows).most_common():
    print("%5d %s" % (c, k))

print("\n--- flags ---")
fl = collections.Counter()
for r in rows:
    for f in r["flags"].split(";"):
        if f: fl[f] += 1
for k, c in fl.most_common(): print("%5d %s" % (c, k))

print("\n--- tick species ---")
for k, c in collections.Counter(r["tick_species"] for r in rows if r["host_group"] == "tick").most_common():
    print("%5d %s" % (c, k))

print("\n--- host species x group ---")
for (g, s), c in sorted(collections.Counter((r["host_group"], r["host_species"]) for r in rows).items()):
    print("%-16s %-42s %4d" % (g, s, c))

print("\n--- review-cited accessions present? ---")
cited = ["KX792089","EF139459","OK560286","EU439943","KT982643","MK814420","MK814421","JQ396431",
         "MK814419","MK814416","MK814414","MK814417","MK814418","LC269822","LC269820","LC269821",
         "MN630835","MN630834","KY114935","KY594914","AF303467","AF536828","AY530806","MK138362",
         "KP006397","KP006405","OQ348130","OQ348131","OQ909471","MF289477","OQ909458","OQ909468",
         "KU585997","KU586006","KU586031","KU586051","MH762079","PQ482491"]
have = {r["accession"]: r for r in rows}
for a in cited:
    r = have.get(a)
    print(" %-10s %s" % (a, "MISSING" if not r else
          "%s | %s | %s | %s | %s" % (r["record_class"][:22], r["marker_primary"], r["host_group"] or "?", r["tick_species"] or r["host_species"], r["country"] or "?")))

print("\n--- any human? ---")
print([r["accession"] for r in rows if r["host_group"] == "human"] or "NONE")
print("\n--- no country, by record_class ---")
print(collections.Counter(r["record_class"] for r in rows if not r["country"]))
print("\n--- unknown host sample ---")
n = 0
for r in rows:
    if not r["host_group"]:
        n += 1
        if n <= 12: print(" ", r["accession"], "|", r["definition"][:70], "| geo", r["geo_raw"], "| raw", r["host_raw"][:30])

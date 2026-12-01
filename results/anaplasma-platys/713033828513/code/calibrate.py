"""Set the A.-platys-complex identity threshold per marker from the data:
the boundary is placed above the highest identity reached by any record of a
*validly named* Anaplasma species other than A. platys, and the size of the gap
to the next record above it is reported.

Usage: python -I calibrate.py <workdir>
"""
import sys, os, csv, json, re, collections
work = sys.argv[1]

# Validly named (non-Candidatus, non-"sp.") Anaplasma species used as outgroups.
NAMED = re.compile(r"^Anaplasma (phagocytophilum|marginale|centrale|ovis|bovis|capra|"
                   r"odocoilei|caudatum|platys-like)\b")

out = {}
for mk in ("16S", "groEL", "gltA"):
    rows = list(csv.DictReader(open(os.path.join(work, "screen_%s.csv" % mk))))
    for r in rows:
        r["id"] = float(r["identity_to_A_platys"])
    named = [r for r in rows if NAMED.match(r["organism"])]
    named.sort(key=lambda r: -r["id"])
    top_named = named[0] if named else None
    above = sorted([r for r in rows if not NAMED.match(r["organism"])
                    and top_named and r["id"] > top_named["id"]], key=lambda r: r["id"])
    gap = (above[0]["id"] - top_named["id"]) if (above and top_named) else None
    out[mk] = {
        "n_pool": len(rows),
        "n_named_outgroup_records": len(named),
        "highest_named_outgroup": None if not top_named else {
            "accession": top_named["accession"], "organism": top_named["organism"],
            "identity": round(top_named["id"], 4)},
        "next_record_above_it": None if not above else {
            "accession": above[0]["accession"], "organism": above[0]["organism"],
            "identity": round(above[0]["id"], 4)},
        "gap": None if gap is None else round(gap, 4),
        "n_above_named_outgroup": len(above),
        "top5_named_outgroup": [{"accession": r["accession"], "organism": r["organism"],
                                 "identity": round(r["id"], 4)} for r in named[:5]],
    }
    # identity deciles, to show whether the distribution is continuous
    ids = sorted(r["id"] for r in rows)
    out[mk]["identity_percentiles"] = {str(p): round(ids[int(p / 100 * (len(ids) - 1))], 4)
                                       for p in (50, 75, 90, 95, 97, 98, 99, 100)}
print(json.dumps(out, indent=1))
json.dump(out, open(os.path.join(work, "calibration.json"), "w"), indent=1)

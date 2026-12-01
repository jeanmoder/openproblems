"""Deliverable 2: the map.

 - marker x host group (world, Africa)
 - marker x host group x country (long form)
 - tick species x country (world, Africa)
 - gap table: host/vector x country combinations the review reports positive in
   Africa that have no sequence at all, or none for a given marker.

Usage: python -I maps.py <workdir> <outdir>
"""
import sys, os, csv, json, collections

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import review_positives as RP

work, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
rows = [r for r in csv.DictReader(open(os.path.join(work, "records_all.csv")))
        if "NOT_AN_ANAPLASMA_SEQUENCE" not in r["flags"]]
core = [r for r in rows if r["dataset"] == "core"]

MAIN_MARKERS = ["16S rRNA", "groEL", "gltA", "23S rRNA", "msp2/p44", "rpoB",
                "genome/multi-locus", "unclassified"]
GROUPS = ["dog", "other carnivore", "cattle", "sheep/goat", "camel",
          "wild ruminant", "human", "tick", "other", "(unknown)"]


def g(r):
    return r["host_group"] or "(unknown)"


def norm_country(c):
    for canon, alts in RP.COUNTRY_ALIASES.items():
        if c in alts:
            return canon
    return c


def is_africa(c):
    return norm_country(c) in RP.AFRICA or c in RP.AFRICA


def write_matrix(path, data, rowkeys, colkeys, rowname):
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow([rowname] + colkeys + ["TOTAL"])
        for rk in rowkeys:
            vals = [data.get((rk, ck), 0) for ck in colkeys]
            if sum(vals) == 0:
                continue
            w.writerow([rk] + vals + [sum(vals)])
        w.writerow(["TOTAL"] + [sum(data.get((rk, ck), 0) for rk in rowkeys) for ck in colkeys]
                   + [sum(data.values())])


summary = {}
for tag, rs in (("core", core), ("extended", rows)):
    for scope, sel in (("world", rs), ("africa", [r for r in rs if is_africa(r["country"])])):
        mh = collections.Counter((r["marker_primary"], g(r)) for r in sel)
        write_matrix(os.path.join(out, "map_marker_x_hostgroup_%s_%s.csv" % (tag, scope)),
                     mh, MAIN_MARKERS, GROUPS, "marker")
        summary["%s_%s_n" % (tag, scope)] = len(sel)

# marker x host group x country, long form (extended, with a dataset column)
with open(os.path.join(out, "map_marker_hostgroup_country.csv"), "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["dataset", "region", "country", "marker", "host_group", "n_records", "accessions"])
    acc = collections.defaultdict(list)
    for r in rows:
        acc[(r["dataset"], "Africa" if is_africa(r["country"]) else "non-Africa",
             norm_country(r["country"]) or "(not stated)", r["marker_primary"], g(r))].append(r["accession"])
    for k in sorted(acc):
        w.writerow(list(k) + [len(acc[k]), ";".join(sorted(acc[k])[:40])])

# tick species x country
for tag, rs in (("core", core), ("extended", rows)):
    tc = collections.Counter((r["tick_species"], norm_country(r["country"]) or "(not stated)")
                             for r in rs if g(r) == "tick")
    ticks = sorted({k[0] for k in tc})
    ctys = sorted({k[1] for k in tc})
    write_matrix(os.path.join(out, "map_tickspecies_x_country_%s_world.csv" % tag),
                 tc, ticks, ctys, "tick_species")
    tca = collections.Counter((r["tick_species"], norm_country(r["country"]) or "(not stated)")
                              for r in rs if g(r) == "tick" and is_africa(r["country"]))
    write_matrix(os.path.join(out, "map_tickspecies_x_country_%s_africa.csv" % tag),
                 tca, sorted({k[0] for k in tca}), sorted({k[1] for k in tca}), "tick_species")

# tick species x marker, plus which tick records have which marker
tm = collections.Counter((r["tick_species"], r["marker_primary"]) for r in rows if g(r) == "tick")
write_matrix(os.path.join(out, "map_tickspecies_x_marker_extended.csv"),
             tm, sorted({k[0] for k in tm}), MAIN_MARKERS, "tick_species")

# ---------------------------------------------------------------------------
# GAP TABLE
# ---------------------------------------------------------------------------
have_any = collections.defaultdict(list)       # (host_group, country) -> accessions
have_marker = collections.defaultdict(list)    # (host_group, country, marker)
for r in rows:
    c = norm_country(r["country"])
    if not c:
        continue
    have_any[(g(r), c)].append(r["accession"])
    have_marker[(g(r), c, r["marker_primary"])].append(r["accession"])

tick_any = collections.defaultdict(list)
tick_marker = collections.defaultdict(list)
for r in rows:
    if g(r) != "tick":
        continue
    c = norm_country(r["country"])
    if not c:
        continue
    tick_any[(r["tick_species"], c)].append(r["accession"])
    tick_marker[(r["tick_species"], c, r["marker_primary"])].append(r["accession"])

KEY3 = ["16S rRNA", "groEL", "gltA"]
gap_rows = []
for label, grp, country in RP.HOSTS:
    accs = have_any.get((grp, country), [])
    row = {"kind": "vertebrate host", "review_label": label, "normalised": grp,
           "country": country,
           "n_sequences_any_marker": len(accs),
           "status": "NO SEQUENCE" if not accs else "has sequence",
           "accessions": ";".join(sorted(accs)[:12])}
    for mk in KEY3:
        n = len(have_marker.get((grp, country, mk), []))
        row["n_" + mk.split()[0]] = n
    row["markers_missing"] = ";".join(mk for mk in KEY3
                                      if not have_marker.get((grp, country, mk)))
    gap_rows.append(row)

for label, sp, country, origin in RP.VECTORS:
    accs = tick_any.get((sp, country), [])
    unspec = tick_any.get(("tick, species not stated", country), [])
    row = {"kind": "vector", "review_label": "%s (from %s)" % (label, origin),
           "normalised": sp, "country": country,
           "n_sequences_any_marker": len(accs),
           "status": ("NO SEQUENCE" if not accs else "has sequence"),
           "accessions": ";".join(sorted(accs)[:12])}
    if not accs and unspec:
        row["status"] = "NO SEQUENCE for this species (country has %d tick records with species not stated)" % len(unspec)
    for mk in KEY3:
        row["n_" + mk.split()[0]] = len(tick_marker.get((sp, country, mk), []))
    row["markers_missing"] = ";".join(mk for mk in KEY3
                                      if not tick_marker.get((sp, country, mk)))
    gap_rows.append(row)

FLD = ["kind", "review_label", "normalised", "country", "status",
       "n_sequences_any_marker", "n_16S", "n_groEL", "n_gltA",
       "markers_missing", "accessions"]
with open(os.path.join(out, "gap_table.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=FLD)
    w.writeheader()
    for r in gap_rows:
        w.writerow({k: r.get(k, "") for k in FLD})

nv = [r for r in gap_rows if r["kind"] == "vertebrate host"]
nk = [r for r in gap_rows if r["kind"] == "vector"]
summary["gap"] = {
    "review_host_country_combinations": len(nv),
    "host_combinations_with_no_sequence": sum(1 for r in nv if r["status"].startswith("NO SEQUENCE")),
    "review_vector_country_combinations": len(nk),
    "vector_combinations_with_no_sequence": sum(1 for r in nk if r["status"].startswith("NO SEQUENCE")),
    "host_combinations_with_no_groEL": sum(1 for r in nv if r["n_groEL"] == 0),
    "host_combinations_with_no_gltA": sum(1 for r in nv if r["n_gltA"] == 0),
    "vector_combinations_with_no_groEL": sum(1 for r in nk if r["n_groEL"] == 0),
    "vector_combinations_with_no_gltA": sum(1 for r in nk if r["n_gltA"] == 0),
}
# how many of the review's 25 countries have any sequence at all?
cset = {norm_country(r["country"]) for r in rows if r["country"]}
summary["gap"]["review_countries_25_with_no_sequence"] = sorted(
    c for c in RP.COUNTRIES_25 if c not in cset)
summary["gap"]["review_countries_25_with_sequence"] = sorted(
    c for c in RP.COUNTRIES_25 if c in cset)
summary["africa_tick_species_with_sequence"] = sorted(
    {r["tick_species"] for r in rows if g(r) == "tick" and is_africa(r["country"])})
summary["world_tick_species_with_sequence"] = sorted(
    {r["tick_species"] for r in rows if g(r) == "tick"})
summary["n_human_records"] = sum(1 for r in rows if g(r) == "human")

json.dump(summary, open(os.path.join(work, "maps_summary.json"), "w"), indent=1)
print(json.dumps(summary, indent=1))

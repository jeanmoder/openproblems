"""Put the Q6 wildlife/human Anaplasma records through the same identity screen
as Q5, and report, per host species and marker, how close the closest record
gets to A. platys. This is what decides whether the review's wildlife and human
positives are inside or outside the A. platys complex.

Usage: python -I screen_wild.py <workdir> <outdir>
"""
import sys, os, glob, csv, json, collections
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import align_lib as A
import parse_lib as P
import mapping as M

work, out = sys.argv[1], sys.argv[2]
cal = json.load(open(os.path.join(work, "calibration.json")))
THRESH = {mk: cal[mk]["highest_named_outgroup"]["identity"] for mk in cal}

# rebuild the same reference panels as screen.py
rows0 = list(csv.DictReader(open(os.path.join(work, "records.csv"))))
cls = {r["accession"]: r for r in rows0}
panel_accs = json.load(open(os.path.join(work, "screen_report.json")))["panels"]


def read_gb(paths):
    for p in sorted(paths):
        for s in ET.parse(p).getroot().findall("GBSeq"):
            yield s


panel_seqs = collections.defaultdict(dict)
want = {mk: {d["accession"] for d in v} for mk, v in panel_accs.items()}
for s in read_gb(glob.glob(os.path.join(work, "raw_gb", "union_*.xml"))):
    acc = s.findtext("GBSeq_primary-accession")
    for mk, ws in want.items():
        if acc in ws:
            panel_seqs[mk][acc] = A.clean(s.findtext("GBSeq_sequence") or "")
for mk in panel_seqs:
    print("panel %s: %d refs" % (mk, len(panel_seqs[mk])))

K = 12
def kmers(s):
    return {s[i:i + K] for i in range(len(s) - K + 1)}
panel_k = {mk: {a: kmers(s) for a, s in d.items()} for mk, d in panel_seqs.items()}

MKMAP = {"16S rRNA": "16S", "groEL": "groEL", "gltA": "gltA"}
res = []
for s in read_gb(glob.glob(os.path.join(work, "raw_gb3", "q6_*.xml"))):
    row, seq = P.row_from_gbseq(s)
    seq = A.clean(seq)
    mk = MKMAP.get(row["marker_primary"])
    if not mk or not seq or mk not in panel_seqs:
        continue
    ks = kmers(seq)
    ranked = sorted(panel_seqs[mk],
                    key=lambda a: -(len(ks & panel_k[mk][a]) / max(1, min(len(ks), len(panel_k[mk][a])))))[:2]
    best = (0.0, 0, "")
    for a in ranked:
        ident, cols, _ = A.local_identity(seq, panel_seqs[mk][a])
        if cols >= 250 and ident > best[0]:
            best = (ident, cols, a)
    res.append({"accession": row["accession"], "organism": row["organism"],
                "marker": row["marker_primary"], "length": row["length"],
                "host_raw": row["host_raw"], "host_species": row["host_species"],
                "host_group": row["host_group"], "country": row["country"],
                "pubmed": row["pubmed"],
                "identity_to_A_platys": round(best[0], 5),
                "aligned_cols": best[1], "best_ref": best[2],
                "in_A_platys_complex": "yes" if best[0] > THRESH[mk] else "no",
                "threshold_used": THRESH[mk],
                "definition": row["definition"][:110]})

res.sort(key=lambda r: (-r["identity_to_A_platys"],))
with open(os.path.join(out, "screen_wildlife_human.csv"), "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=list(res[0].keys()))
    w.writeheader()
    w.writerows(res)

# best hit per (host_raw, marker)
summ = {}
by = collections.defaultdict(list)
for r in res:
    by[(r["host_raw"] or "(none)", r["marker"])].append(r)
print("\n%-28s %-9s %4s  %-8s %-8s %-6s  %s" % ("host", "marker", "n", "best_id",
                                                "thresh", "in?", "best accession / organism"))
for k in sorted(by, key=lambda k: (k[0], k[1])):
    v = sorted(by[k], key=lambda r: -r["identity_to_A_platys"])
    b = v[0]
    print("%-28s %-9s %4d  %-8.4f %-8.4f %-6s  %s / %s"
          % (k[0][:28], k[1], len(v), b["identity_to_A_platys"], b["threshold_used"],
             b["in_A_platys_complex"], b["accession"], b["organism"][:30]))
    summ["%s | %s" % (k[0], k[1])] = {
        "n_records": len(v), "best_identity": b["identity_to_A_platys"],
        "threshold": b["threshold_used"], "in_complex": b["in_A_platys_complex"],
        "best_accession": b["accession"], "best_organism": b["organism"],
        "n_in_complex": sum(1 for x in v if x["in_A_platys_complex"] == "yes")}

json.dump({"thresholds": THRESH, "n_screened": len(res), "by_host_marker": summ},
          open(os.path.join(work, "screen_wild_summary.json"), "w"), indent=1)
print("\nscreened %d records" % len(res))

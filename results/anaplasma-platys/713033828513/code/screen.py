"""Identity screen: which non-A.-platys Anaplasma records are "A. platys-like"?

Mechanises the review's own selection rule ("BLAST ... at least 99% identity with
A. platys"). For each marker a small reference panel of A. platys (Q1) sequences
is built by farthest-point selection on 12-mer distance; every candidate in the
Q5 pool is then aligned (Biopython PairwiseAligner, local, no external aligner)
against its two nearest panel members and scored by best identity.

Usage: python -I screen.py <workdir>
Writes <workdir>/screen_<marker>.csv and <workdir>/screen_report.json
"""
import sys, os, glob, re, csv, json, time, collections
import xml.etree.ElementTree as ET

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import align_lib as A
import mapping as M

work = sys.argv[1]
K = 12


def kmers(s, k=K):
    return {s[i:i + k] for i in range(len(s) - k + 1)}


def containment(a, b):
    """|A n B| / min(|A|,|B|) on k-mer sets."""
    if not a or not b:
        return 0.0
    return len(a & b) / min(len(a), len(b))


def read_gb(paths):
    for p in sorted(paths):
        for s in ET.parse(p).getroot().findall("GBSeq"):
            src = {}
            for f in s.findall("./GBSeq_feature-table/GBFeature"):
                if f.findtext("GBFeature_key") == "source":
                    for q in f.findall("./GBFeature_quals/GBQualifier"):
                        src.setdefault(q.findtext("GBQualifier_name"), []).append(
                            q.findtext("GBQualifier_value") or "")
            yield {
                "acc": s.findtext("GBSeq_primary-accession") or "",
                "org": s.findtext("GBSeq_organism") or "",
                "defn": s.findtext("GBSeq_definition") or "",
                "len": int(s.findtext("GBSeq_length") or 0),
                "seq": A.clean(s.findtext("GBSeq_sequence") or ""),
                "host": (src.get("host") or src.get("isolation_source") or [""])[0],
                "geo": (src.get("geo_loc_name") or src.get("country") or [""])[0],
                "src": src,
            }


# --- reference panels from Q1 (organism = A. platys) -------------------------
rows = list(csv.DictReader(open(os.path.join(work, "records.csv"))))
cls = {r["accession"]: r for r in rows}
seqs_by_marker = collections.defaultdict(dict)
for rec in read_gb(glob.glob(os.path.join(work, "raw_gb", "union_*.xml"))):
    r = cls.get(rec["acc"])
    if not r or r["record_class"] != "A. platys (organism = A. platys)":
        continue
    mk = r["marker_primary"]
    if mk in ("16S rRNA", "groEL", "gltA") and rec["seq"]:
        seqs_by_marker[{"16S rRNA": "16S", "groEL": "groEL", "gltA": "gltA"}[mk]][rec["acc"]] = rec["seq"]

MINLEN = {"16S": 1100, "groEL": 400, "gltA": 400}
panels = {}
for mk, d in seqs_by_marker.items():
    cands = sorted([(len(s), a, s) for a, s in d.items() if len(s) >= MINLEN[mk]], reverse=True)
    if not cands:
        cands = sorted([(len(s), a, s) for a, s in d.items()], reverse=True)
    uniq, seen = [], set()
    for L, a, s in cands:
        if s not in seen:
            seen.add(s)
            uniq.append((a, s, kmers(s)))
    panel = [uniq[0]]
    while len(panel) < 8 and len(panel) < len(uniq):
        best, bestd = None, -1
        for a, s, ks in uniq:
            if any(a == p[0] for p in panel):
                continue
            d2 = 1 - max(containment(ks, p[2]) for p in panel)
            if d2 > bestd:
                best, bestd = (a, s, ks), d2
        if best is None:
            break
        panel.append(best)
    panels[mk] = panel
    print("panel %-6s %d refs from %d unique A. platys seqs (>=%d bp): %s"
          % (mk, len(panel), len(uniq), MINLEN[mk], ", ".join("%s(%d)" % (a, len(s)) for a, s, _ in panel)))

report = {"panels": {mk: [{"accession": a, "length": len(s)} for a, s, _ in p]
                     for mk, p in panels.items()}, "markers": {}}

# --- score every Q5 candidate (and the Q4 review accessions) -----------------
for mk in ("16S", "groEL", "gltA"):
    panel = panels[mk]
    t0 = time.time()
    out = []
    paths = glob.glob(os.path.join(work, "raw_gb2", "q5_%s_*.xml" % mk))
    for rec in read_gb(paths):
        if not rec["seq"]:
            continue
        ks = kmers(rec["seq"])
        ranked = sorted(panel, key=lambda p: -containment(ks, p[2]))[:2]
        best = (0.0, 0, "")
        for a, s, _ in ranked:
            ident, cols, _m = A.local_identity(rec["seq"], s)
            if cols >= 250 and ident > best[0]:
                best = (ident, cols, a)
        out.append({"accession": rec["acc"], "organism": rec["org"],
                    "definition": rec["defn"][:120], "length": rec["len"],
                    "host_raw": rec["host"], "geo_raw": rec["geo"],
                    "best_ref": best[2], "aligned_cols": best[1],
                    "identity_to_A_platys": round(best[0], 5)})
    out.sort(key=lambda r: -r["identity_to_A_platys"])
    with open(os.path.join(work, "screen_%s.csv" % mk), "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0].keys()))
        w.writeheader()
        w.writerows(out)
    # identity distribution by organism, to calibrate the threshold
    byorg = collections.defaultdict(list)
    for r in out:
        byorg[r["organism"]].append(r["identity_to_A_platys"])
    report["markers"][mk] = {
        "n_candidates": len(out),
        "seconds": round(time.time() - t0, 1),
        "n_ge_0995": sum(1 for r in out if r["identity_to_A_platys"] >= 0.995),
        "n_ge_099": sum(1 for r in out if r["identity_to_A_platys"] >= 0.99),
        "n_ge_098": sum(1 for r in out if r["identity_to_A_platys"] >= 0.98),
        "top_organisms_ge_099": dict(collections.Counter(
            r["organism"] for r in out if r["identity_to_A_platys"] >= 0.99).most_common(15)),
        "median_identity_by_organism": {
            o: round(sorted(v)[len(v) // 2], 4)
            for o, v in sorted(byorg.items(), key=lambda kv: -len(kv[1]))[:15]},
    }
    print("%s: %d candidates in %.0f s | >=99%%: %d | >=99.5%%: %d"
          % (mk, len(out), time.time() - t0, report["markers"][mk]["n_ge_099"],
             report["markers"][mk]["n_ge_0995"]), flush=True)

json.dump(report, open(os.path.join(work, "screen_report.json"), "w"), indent=1)
print(json.dumps(report["markers"], indent=1)[:4000])
